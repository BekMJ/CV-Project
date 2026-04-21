from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from time import perf_counter

import cv2
import numpy as np

from .features import detect_and_describe, match_descriptors
from .homography import estimate_homography, validate_homography
from .io import ensure_dir, load_image_sequence, relative_names, write_image, write_json
from .projection import (
    PreparedFrame,
    cylindrical_project,
    default_cylindrical_focal_length,
    planar_frame,
)


@dataclass(frozen=True)
class StitchConfig:
    detector_name: str
    use_ransac: bool
    ratio_test: float
    max_features: int
    projection: str
    cylindrical_focal_length: float | None
    exposure_compensation: bool
    blend_mode: str


@dataclass
class PairMatchReport:
    pair_index: int
    image_a: str
    image_b: str
    match_count: int
    inlier_count: int
    inlier_ratio: float
    reprojection_error: float
    homography: list[list[float]]
    debug_image: str
    status: str = "ok"
    status_reason: str = ""


@dataclass
class StitchResult:
    config: StitchConfig
    image_names: list[str]
    reference_frame_index: int
    global_transforms: list[np.ndarray]
    exposure_gains: list[float]
    panorama: np.ndarray
    pair_reports: list[PairMatchReport]
    duration_seconds: float
    canvas_size: tuple[int, int]

    def aggregate_metrics(self) -> dict:
        total_matches = sum(report.match_count for report in self.pair_reports)
        total_inliers = sum(report.inlier_count for report in self.pair_reports)
        pair_count = len(self.pair_reports)
        mean_inlier_ratio = (
            sum(report.inlier_ratio for report in self.pair_reports) / pair_count
            if pair_count
            else 0.0
        )
        mean_reprojection_error = (
            sum(report.reprojection_error for report in self.pair_reports) / pair_count
            if pair_count
            else 0.0
        )
        pair_failure_count = sum(
            1 for report in self.pair_reports if report.status != "ok"
        )
        return {
            "pair_count": pair_count,
            "total_matches": total_matches,
            "total_inliers": total_inliers,
            "mean_inlier_ratio": mean_inlier_ratio,
            "mean_reprojection_error": mean_reprojection_error,
            "pair_failure_count": pair_failure_count,
        }

    def to_metadata(self) -> dict:
        return {
            "config": asdict(self.config),
            "input_images": self.image_names,
            "duration_seconds": self.duration_seconds,
            "canvas_size": {"width": self.canvas_size[0], "height": self.canvas_size[1]},
            "aggregate_metrics": self.aggregate_metrics(),
            "alignment": {
                "reference_frame_index": self.reference_frame_index,
                "reference_image": self.image_names[self.reference_frame_index],
                "global_transforms": [transform.tolist() for transform in self.global_transforms],
            },
            "photometric": {
                "exposure_gains": self.exposure_gains,
            },
            "pairs": [asdict(report) for report in self.pair_reports],
        }


def stitch_sequence(
    images: list[np.ndarray],
    image_names: list[str],
    output_dir: str | Path,
    detector_name: str = "orb",
    use_ransac: bool = True,
    ratio_test: float = 0.75,
    max_features: int = 4000,
    projection: str = "planar",
    cylindrical_focal_length: float | None = None,
    exposure_compensation: bool = False,
    blend_mode: str = "average",
) -> StitchResult:
    if len(images) != len(image_names):
        raise ValueError("Image count and image name count must match.")
    if len(images) < 2:
        raise ValueError("Need at least two images to stitch.")

    frames, resolved_focal_length = prepare_frames(
        images,
        projection=projection,
        cylindrical_focal_length=cylindrical_focal_length,
    )
    config = StitchConfig(
        detector_name=detector_name,
        use_ransac=use_ransac,
        ratio_test=ratio_test,
        max_features=max_features,
        projection=projection,
        cylindrical_focal_length=resolved_focal_length,
        exposure_compensation=exposure_compensation,
        blend_mode=blend_mode,
    )
    started = perf_counter()
    debug_dir = ensure_dir(Path(output_dir) / "debug")

    transforms_to_first = [np.eye(3, dtype=np.float64)]
    pairwise_homographies: list[np.ndarray] = []
    pair_reports: list[PairMatchReport] = []

    for pair_index in range(1, len(frames)):
        frame_a = frames[pair_index - 1]
        frame_b = frames[pair_index]
        debug_image_path = debug_dir / f"pair-{pair_index:02d}-matches.jpg"

        status = "ok"
        status_reason = ""
        match_count = 0
        inlier_count = 0
        reprojection_error = 0.0
        pair_homography = np.eye(3, dtype=np.float64)
        keypoints_a: list = []
        keypoints_b: list = []
        inlier_matches: list = []

        try:
            keypoints_a, descriptors_a = detect_and_describe(
                frame_a.image,
                detector_name=detector_name,
                max_features=max_features,
                mask=frame_a.mask,
            )
            keypoints_b, descriptors_b = detect_and_describe(
                frame_b.image,
                detector_name=detector_name,
                max_features=max_features,
                mask=frame_b.mask,
            )
            matches = match_descriptors(
                descriptors_a,
                descriptors_b,
                detector_name=detector_name,
                ratio_test=ratio_test,
            )
            estimated, inlier_mask, estimated_error = estimate_homography(
                keypoints_a,
                keypoints_b,
                matches,
                use_ransac=use_ransac,
            )
            match_count = len(matches)
            inlier_count = int(inlier_mask.sum())
            reprojection_error = float(estimated_error)

            ok, reason = validate_homography(estimated, frame_b.image.shape)
            if ok:
                pair_homography = estimated
                inlier_matches = [
                    match
                    for match, is_inlier in zip(matches, inlier_mask, strict=True)
                    if is_inlier
                ]
            else:
                status = "rejected"
                status_reason = reason
        except (ValueError, cv2.error) as exc:
            status = "failed"
            status_reason = str(exc)

        draw_match_debug(
            frame_a.image,
            keypoints_a,
            frame_b.image,
            keypoints_b,
            inlier_matches[:60],
            debug_image_path,
        )

        transforms_to_first.append(transforms_to_first[-1] @ pair_homography)
        pairwise_homographies.append(pair_homography)
        pair_reports.append(
            PairMatchReport(
                pair_index=pair_index,
                image_a=image_names[pair_index - 1],
                image_b=image_names[pair_index],
                match_count=match_count,
                inlier_count=inlier_count,
                inlier_ratio=float(inlier_count / max(match_count, 1)),
                reprojection_error=reprojection_error,
                homography=pair_homography.tolist(),
                debug_image=str(debug_image_path),
                status=status,
                status_reason=status_reason,
            )
        )

    reference_frame_index = len(frames) // 2
    global_transforms = reanchor_transforms(transforms_to_first, reference_frame_index)
    exposure_gains = estimate_exposure_gains(
        frames,
        pairwise_homographies,
        reference_frame_index,
        enabled=exposure_compensation,
    )
    compensated_frames = apply_exposure_gains(frames, exposure_gains)
    panorama, canvas_size = compose_panorama(
        compensated_frames,
        global_transforms,
        blend_mode=blend_mode,
    )
    duration_seconds = perf_counter() - started
    return StitchResult(
        config=config,
        image_names=image_names,
        reference_frame_index=reference_frame_index,
        global_transforms=global_transforms,
        exposure_gains=exposure_gains,
        panorama=panorama,
        pair_reports=pair_reports,
        duration_seconds=duration_seconds,
        canvas_size=canvas_size,
    )


def prepare_frames(
    images: list[np.ndarray],
    projection: str,
    cylindrical_focal_length: float | None,
) -> tuple[list[PreparedFrame], float | None]:
    if projection == "planar":
        return [planar_frame(image) for image in images], None
    if projection != "cylindrical":
        raise ValueError(f"Unsupported projection: {projection}")

    width = max(image.shape[1] for image in images)
    focal_length = cylindrical_focal_length or default_cylindrical_focal_length(width)
    frames = [cylindrical_project(image, focal_length=focal_length) for image in images]
    return frames, float(focal_length)


def reanchor_transforms(
    transforms_to_first: list[np.ndarray],
    reference_frame_index: int,
) -> list[np.ndarray]:
    reference_transform = transforms_to_first[reference_frame_index]
    reference_inverse = np.linalg.inv(reference_transform)
    return [reference_inverse @ transform for transform in transforms_to_first]


def estimate_exposure_gains(
    frames: list[PreparedFrame],
    pairwise_homographies: list[np.ndarray],
    reference_frame_index: int,
    enabled: bool,
) -> list[float]:
    if not enabled:
        return [1.0 for _ in frames]

    cumulative = [1.0]
    for index, homography in enumerate(pairwise_homographies, start=1):
        gain = estimate_pair_gain(frames[index - 1], frames[index], homography)
        cumulative.append(cumulative[-1] * gain)

    reference_gain = cumulative[reference_frame_index]
    normalized = [float(np.clip(gain / reference_gain, 0.5, 2.0)) for gain in cumulative]
    return normalized


def estimate_pair_gain(frame_a: PreparedFrame, frame_b: PreparedFrame, homography: np.ndarray) -> float:
    height, width = frame_a.image.shape[:2]
    gray_a = cv2.cvtColor(frame_a.image, cv2.COLOR_BGR2GRAY).astype(np.float32)
    gray_b = cv2.cvtColor(frame_b.image, cv2.COLOR_BGR2GRAY).astype(np.float32)

    warped_b = cv2.warpPerspective(gray_b, homography, (width, height))
    warped_mask_b = cv2.warpPerspective(
        frame_b.mask,
        homography,
        (width, height),
        flags=cv2.INTER_NEAREST,
    )
    overlap = (frame_a.mask > 0) & (warped_mask_b > 0)
    if int(overlap.sum()) < 128:
        return 1.0

    mean_a = float(gray_a[overlap].mean())
    mean_b = float(warped_b[overlap].mean())
    if mean_a < 1.0 or mean_b < 1.0:
        return 1.0
    return float(np.clip(mean_a / mean_b, 0.67, 1.5))


def apply_exposure_gains(frames: list[PreparedFrame], gains: list[float]) -> list[PreparedFrame]:
    adjusted_frames: list[PreparedFrame] = []
    for frame, gain in zip(frames, gains, strict=True):
        adjusted = np.clip(frame.image.astype(np.float32) * gain, 0, 255).astype(np.uint8)
        adjusted_frames.append(PreparedFrame(image=adjusted, mask=frame.mask.copy()))
    return adjusted_frames


def compose_panorama(
    frames: list[PreparedFrame],
    transforms: list[np.ndarray],
    blend_mode: str,
):
    corners = []
    for frame, transform in zip(frames, transforms, strict=True):
        height, width = frame.image.shape[:2]
        frame_corners = np.float32(
            [[0, 0], [width, 0], [width, height], [0, height]]
        ).reshape(-1, 1, 2)
        corners.append(cv2.perspectiveTransform(frame_corners, transform))

    all_corners = np.concatenate(corners, axis=0)
    min_x, min_y = np.floor(all_corners.min(axis=0).ravel()).astype(int)
    max_x, max_y = np.ceil(all_corners.max(axis=0).ravel()).astype(int)

    translate = np.array(
        [[1.0, 0.0, -float(min_x)], [0.0, 1.0, -float(min_y)], [0.0, 0.0, 1.0]]
    )
    width = int(max_x - min_x)
    height = int(max_y - min_y)

    accumulator = np.zeros((height, width, 3), dtype=np.float32)
    weight = np.zeros((height, width), dtype=np.float32)

    for frame, transform in zip(frames, transforms, strict=True):
        warped = cv2.warpPerspective(frame.image, translate @ transform, (width, height))
        blend_weights = build_blend_weights(frame.mask, blend_mode=blend_mode)
        warped_weights = cv2.warpPerspective(
            blend_weights,
            translate @ transform,
            (width, height),
            flags=cv2.INTER_LINEAR,
        )
        accumulator += warped.astype(np.float32) * warped_weights[:, :, None]
        weight += warped_weights

    valid = np.maximum(weight, 1e-6)
    panorama = accumulator / valid[:, :, None]
    panorama = np.clip(panorama, 0, 255).astype(np.uint8)

    nonzero = np.argwhere(weight > 0)
    if nonzero.size:
        top, left = nonzero.min(axis=0)
        bottom, right = nonzero.max(axis=0)
        panorama = panorama[top : bottom + 1, left : right + 1]

    return panorama, (panorama.shape[1], panorama.shape[0])


def build_blend_weights(mask: np.ndarray, blend_mode: str) -> np.ndarray:
    binary = (mask > 0).astype(np.uint8)
    if blend_mode == "average":
        return binary.astype(np.float32)
    if blend_mode == "feather":
        distance = cv2.distanceTransform(binary, cv2.DIST_L2, 5)
        return (distance + 1.0) * binary.astype(np.float32)
    raise ValueError(f"Unsupported blend mode: {blend_mode}")


def draw_match_debug(image_a, keypoints_a, image_b, keypoints_b, matches, output_path: Path):
    if not matches:
        debug = np.hstack([image_a, image_b])
    else:
        debug = cv2.drawMatches(
            image_a,
            keypoints_a,
            image_b,
            keypoints_b,
            matches,
            None,
            flags=cv2.DrawMatchesFlags_NOT_DRAW_SINGLE_POINTS,
        )
    write_image(output_path, debug)


def save_run_artifacts(result: StitchResult, output_dir: str | Path) -> dict[str, str]:
    output_dir = ensure_dir(output_dir)
    panorama_path = write_image(output_dir / "panorama.jpg", result.panorama)
    run_path = write_json(output_dir / "run.json", result.to_metadata())
    return {"panorama": str(panorama_path), "run": str(run_path)}


def execute_stitch(
    input_dir: str | Path,
    output_dir: str | Path,
    detector_name: str = "orb",
    use_ransac: bool = True,
    ratio_test: float = 0.75,
    max_features: int = 4000,
    projection: str = "planar",
    cylindrical_focal_length: float | None = None,
    exposure_compensation: bool = False,
    blend_mode: str = "average",
) -> tuple[StitchResult, dict[str, str]]:
    image_paths, images = load_image_sequence(input_dir)
    result = stitch_sequence(
        images=images,
        image_names=relative_names(image_paths),
        output_dir=output_dir,
        detector_name=detector_name,
        use_ransac=use_ransac,
        ratio_test=ratio_test,
        max_features=max_features,
        projection=projection,
        cylindrical_focal_length=cylindrical_focal_length,
        exposure_compensation=exposure_compensation,
        blend_mode=blend_mode,
    )
    artifacts = save_run_artifacts(result, output_dir)
    return result, artifacts
