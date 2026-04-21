from __future__ import annotations

import numpy as np
import cv2


def estimate_homography(
    keypoints_a,
    keypoints_b,
    matches,
    use_ransac: bool = True,
    ransac_threshold: float = 4.0,
):
    if len(matches) < 4:
        raise ValueError("Need at least 4 matches to estimate a homography.")

    src_points = np.float32(
        [keypoints_b[match.trainIdx].pt for match in matches]
    ).reshape(-1, 1, 2)
    dst_points = np.float32(
        [keypoints_a[match.queryIdx].pt for match in matches]
    ).reshape(-1, 1, 2)

    method = cv2.USAC_MAGSAC if use_ransac else 0
    homography, mask = cv2.findHomography(
        src_points,
        dst_points,
        method=method,
        ransacReprojThreshold=ransac_threshold,
    )
    if homography is None and use_ransac:
        # A direct solve is a pragmatic fallback when the robust estimator rejects a
        # very small but otherwise usable match set, which can happen in narrow-overlap baselines.
        homography, mask = cv2.findHomography(src_points, dst_points, method=0)
    if homography is None:
        raise ValueError("Homography estimation failed.")

    inlier_mask = np.ones((len(matches),), dtype=bool)
    if mask is not None:
        inlier_mask = mask.ravel().astype(bool)

    errors = reprojection_errors(homography, src_points, dst_points)
    inlier_errors = errors[inlier_mask]
    mean_error = float(inlier_errors.mean()) if len(inlier_errors) else float(errors.mean())

    return homography, inlier_mask, mean_error


def reprojection_errors(homography, src_points, dst_points):
    projected = cv2.perspectiveTransform(src_points, homography)
    deltas = projected - dst_points
    return np.linalg.norm(deltas.reshape(-1, 2), axis=1)


def validate_homography(
    homography: np.ndarray,
    source_shape: tuple[int, int],
    min_area_ratio: float = 0.1,
    max_area_ratio: float = 10.0,
) -> tuple[bool, str]:
    height, width = source_shape[:2]
    corners = np.float32(
        [[0, 0], [width, 0], [width, height], [0, height]]
    ).reshape(-1, 1, 2)
    warped = cv2.perspectiveTransform(corners, homography).reshape(-1, 2)

    if not np.all(np.isfinite(warped)):
        return False, "non_finite_corners"

    cross_signs = []
    for i in range(4):
        a = warped[i]
        b = warped[(i + 1) % 4]
        c = warped[(i + 2) % 4]
        cross = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
        cross_signs.append(cross)
    cross_signs = np.asarray(cross_signs)
    if not (np.all(cross_signs > 0) or np.all(cross_signs < 0)):
        return False, "non_convex_quad"

    x = warped[:, 0]
    y = warped[:, 1]
    area = 0.5 * abs(float(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))))
    source_area = float(width * height)
    if source_area <= 0:
        return False, "degenerate_source_shape"
    ratio = area / source_area
    if ratio < min_area_ratio:
        return False, f"area_ratio_below_min ({ratio:.3f})"
    if ratio > max_area_ratio:
        return False, f"area_ratio_above_max ({ratio:.3f})"

    return True, "ok"
