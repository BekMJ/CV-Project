from __future__ import annotations

import csv
from dataclasses import dataclass
from itertools import product
from pathlib import Path

import cv2
import numpy as np

from .io import ensure_dir, write_json
from .stitching import StitchConfig, execute_stitch

REFERENCE_PANORAMA_CANDIDATES = (
    "reference_panorama.png",
    "reference_panorama.jpg",
    "iphone_native.png",
    "iphone_native.jpg",
    "native_panorama.png",
    "native_panorama.jpg",
    "references/reference_panorama.png",
    "references/reference_panorama.jpg",
    "references/iphone_native.png",
    "references/iphone_native.jpg",
)


@dataclass(frozen=True)
class ExperimentSpec:
    name: str
    config: StitchConfig


def build_experiment_specs(
    features: list[str],
    ransac_modes: list[str],
    projections: list[str],
    exposure_modes: list[str],
    blend_modes: list[str],
    ratio_test: float,
    max_features: int,
    cylindrical_focal_length: float | None,
) -> list[ExperimentSpec]:
    specs: list[ExperimentSpec] = []
    include_projection = len(projections) > 1 or projections[0] != "planar"
    include_exposure = len(exposure_modes) > 1 or exposure_modes[0] != "off"
    include_blend = len(blend_modes) > 1 or blend_modes[0] != "average"

    for feature, ransac_mode, projection, exposure_mode, blend_mode in product(
        features,
        ransac_modes,
        projections,
        exposure_modes,
        blend_modes,
    ):
        use_ransac = ransac_mode == "on"
        exposure_compensation = exposure_mode == "on"
        name_parts = [feature, "ransac" if use_ransac else "no-ransac"]
        if include_projection:
            name_parts.append(projection)
        if include_exposure:
            name_parts.append("expcomp" if exposure_compensation else "no-expcomp")
        if include_blend:
            name_parts.append(blend_mode)

        specs.append(
            ExperimentSpec(
                name="-".join(name_parts),
                config=StitchConfig(
                    detector_name=feature,
                    use_ransac=use_ransac,
                    ratio_test=ratio_test,
                    max_features=max_features,
                    projection=projection,
                    cylindrical_focal_length=cylindrical_focal_length,
                    exposure_compensation=exposure_compensation,
                    blend_mode=blend_mode,
                ),
            )
        )
    return specs


def run_batch_evaluation(
    input_dirs: list[str | Path],
    output_dir: str | Path,
    features: list[str],
    ransac_modes: list[str],
    projections: list[str],
    exposure_modes: list[str],
    blend_modes: list[str],
    ratio_test: float,
    max_features: int,
    cylindrical_focal_length: float | None,
) -> dict:
    output_root = ensure_dir(output_dir)
    specs = build_experiment_specs(
        features,
        ransac_modes,
        projections,
        exposure_modes,
        blend_modes,
        ratio_test,
        max_features,
        cylindrical_focal_length,
    )

    runs = []
    for input_dir in [Path(path) for path in input_dirs]:
        sequence_name = input_dir.name
        reference_panorama = find_reference_panorama(input_dir)
        for spec in specs:
            run_dir = output_root / "runs" / sequence_name / spec.name
            result, artifacts = execute_stitch(
                input_dir=input_dir,
                output_dir=run_dir,
                detector_name=spec.config.detector_name,
                use_ransac=spec.config.use_ransac,
                ratio_test=spec.config.ratio_test,
                max_features=spec.config.max_features,
                projection=spec.config.projection,
                cylindrical_focal_length=spec.config.cylindrical_focal_length,
                exposure_compensation=spec.config.exposure_compensation,
                blend_mode=spec.config.blend_mode,
            )
            metadata = result.to_metadata()
            run_record = {
                "sequence": sequence_name,
                "input_dir": str(input_dir),
                "experiment": spec.name,
                "config": metadata["config"],
                "aggregate_metrics": result.aggregate_metrics(),
                "duration_seconds": result.duration_seconds,
                "alignment": metadata["alignment"],
                "photometric": metadata["photometric"],
                "reference_comparison": build_reference_comparison(
                    panorama_path=Path(artifacts["panorama"]),
                    run_dir=run_dir,
                    reference_panorama=reference_panorama,
                ),
                "artifacts": artifacts,
            }
            runs.append(run_record)

    report_artifacts = write_report_artifacts(output_root, runs)
    summary = {
        "sequences": sorted({run["sequence"] for run in runs}),
        "experiments": [spec.name for spec in specs],
        "run_count": len(runs),
        "report_artifacts": report_artifacts,
        "runs": runs,
    }
    write_json(output_root / "comparison.json", summary)
    return summary


def find_reference_panorama(sequence_dir: Path) -> Path | None:
    for candidate in REFERENCE_PANORAMA_CANDIDATES:
        path = sequence_dir / candidate
        if path.exists():
            return path
    return None


def build_reference_comparison(
    panorama_path: Path,
    run_dir: Path,
    reference_panorama: Path | None,
) -> dict:
    if reference_panorama is None:
        return {
            "status": "missing",
            "reference_path": None,
            "artifact": None,
            "metrics": None,
        }

    panorama = cv2.imread(str(panorama_path), cv2.IMREAD_COLOR)
    reference = cv2.imread(str(reference_panorama), cv2.IMREAD_COLOR)
    if panorama is None or reference is None:
        return {
            "status": "unreadable",
            "reference_path": str(reference_panorama),
            "artifact": None,
            "metrics": None,
        }

    resized_panorama = cv2.resize(
        panorama,
        (reference.shape[1], reference.shape[0]),
        interpolation=cv2.INTER_LINEAR,
    )
    difference = cv2.absdiff(resized_panorama, reference)
    mae_rgb = float(difference.mean())
    mae_gray = float(
        cv2.absdiff(
            cv2.cvtColor(resized_panorama, cv2.COLOR_BGR2GRAY),
            cv2.cvtColor(reference, cv2.COLOR_BGR2GRAY),
        ).mean()
    )

    side_by_side = np.hstack([reference, resized_panorama, difference])
    artifact_path = run_dir / "reference_comparison.jpg"
    ensure_dir(run_dir)
    cv2.imwrite(str(artifact_path), side_by_side)
    return {
        "status": "available",
        "reference_path": str(reference_panorama),
        "artifact": str(artifact_path),
        "metrics": {
            "mae_rgb": mae_rgb,
            "mae_gray": mae_gray,
        },
    }


def write_report_artifacts(output_root: Path, runs: list[dict]) -> dict[str, str]:
    csv_path = output_root / "summary.csv"
    markdown_path = output_root / "report.md"
    write_summary_csv(csv_path, runs)
    write_markdown_report(markdown_path, runs)
    return {
        "summary_csv": str(csv_path),
        "report_markdown": str(markdown_path),
    }


def write_summary_csv(csv_path: Path, runs: list[dict]) -> None:
    ensure_dir(csv_path.parent)
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "sequence",
                "experiment",
                "detector",
                "ransac",
                "projection",
                "exposure_compensation",
                "blend_mode",
                "pair_count",
                "total_matches",
                "total_inliers",
                "mean_inlier_ratio",
                "mean_reprojection_error",
                "duration_seconds",
                "reference_status",
                "reference_mae_gray",
            ],
        )
        writer.writeheader()
        for run in runs:
            metrics = run["aggregate_metrics"]
            reference = run["reference_comparison"]
            writer.writerow(
                {
                    "sequence": run["sequence"],
                    "experiment": run["experiment"],
                    "detector": run["config"]["detector_name"],
                    "ransac": run["config"]["use_ransac"],
                    "projection": run["config"]["projection"],
                    "exposure_compensation": run["config"]["exposure_compensation"],
                    "blend_mode": run["config"]["blend_mode"],
                    "pair_count": metrics["pair_count"],
                    "total_matches": metrics["total_matches"],
                    "total_inliers": metrics["total_inliers"],
                    "mean_inlier_ratio": metrics["mean_inlier_ratio"],
                    "mean_reprojection_error": metrics["mean_reprojection_error"],
                    "duration_seconds": run["duration_seconds"],
                    "reference_status": reference["status"],
                    "reference_mae_gray": (
                        ""
                        if reference["metrics"] is None
                        else reference["metrics"]["mae_gray"]
                    ),
                }
            )


def write_markdown_report(markdown_path: Path, runs: list[dict]) -> None:
    ensure_dir(markdown_path.parent)
    grouped: dict[str, list[dict]] = {}
    for run in runs:
        grouped.setdefault(run["sequence"], []).append(run)

    lines = [
        "# Evaluation Report",
        "",
        f"Sequences: {len(grouped)}",
        f"Runs: {len(runs)}",
        "",
    ]
    for sequence in sorted(grouped):
        lines.append(f"## {sequence}")
        lines.append("")
        lines.append(
            "| Experiment | Detector | Projection | Exposure | Blend | Inlier Ratio | Reproj Error | Reference |"
        )
        lines.append("|---|---|---|---|---|---:|---:|---|")
        for run in grouped[sequence]:
            metrics = run["aggregate_metrics"]
            reference = run["reference_comparison"]
            reference_text = reference["status"]
            if reference["metrics"] is not None:
                reference_text = (
                    f"{reference['status']} "
                    f"(mae_gray={reference['metrics']['mae_gray']:.2f})"
                )
            lines.append(
                "| "
                f"{run['experiment']} | "
                f"{run['config']['detector_name']} | "
                f"{run['config']['projection']} | "
                f"{'on' if run['config']['exposure_compensation'] else 'off'} | "
                f"{run['config']['blend_mode']} | "
                f"{metrics['mean_inlier_ratio']:.3f} | "
                f"{metrics['mean_reprojection_error']:.3f} | "
                f"{reference_text} |"
            )
        lines.append("")

    markdown_path.write_text("\n".join(lines), encoding="utf-8")
