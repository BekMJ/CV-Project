"""Generate figures for the APAP presentation.

Writes PNGs under docs/figures/. Run from the project root:

    source .venv/bin/activate
    python scripts/make_figures.py
"""

from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np


REPO_ROOT = Path(__file__).resolve().parents[1]
FIGURES_DIR = REPO_ROOT / "docs" / "figures"
SOURCE_FRAME = REPO_ROOT / "data" / "synthetic_smoke" / "frame_02.png"


def _save(name: str, image: np.ndarray) -> Path:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    out = FIGURES_DIR / name
    assert cv2.imwrite(str(out), image), f"failed to write {out}"
    print(f"wrote {out.relative_to(REPO_ROOT)}")
    return out


def figure_ghosting() -> None:
    """Slide 2: synthesize a ghosted panorama by overlapping two frames with
    a deliberately wrong homography, then alpha-blending the overlap."""
    left = cv2.imread(str(REPO_ROOT / "data" / "synthetic_smoke" / "frame_01.png"))
    right = cv2.imread(str(REPO_ROOT / "data" / "synthetic_smoke" / "frame_02.png"))
    h, w = left.shape[:2]

    # A slightly wrong homography: the correct transform is a pure translation,
    # but we add a small skew + rotation to force visible misalignment.
    theta = np.deg2rad(4.0)
    cos_t, sin_t = np.cos(theta), np.sin(theta)
    wrong_H = np.array([
        [cos_t, -sin_t + 0.05, 90.0],  # translate by 90 (correct) + skew
        [sin_t,  cos_t,         3.0],  # small vertical nudge
        [0.0,    0.0,           1.0],
    ], dtype=np.float64)

    canvas_w = w + 90
    canvas = np.zeros((h, canvas_w, 3), dtype=np.float32)
    weight = np.zeros((h, canvas_w), dtype=np.float32)

    # Place left frame at x=0.
    canvas[:, :w] += left.astype(np.float32)
    weight[:, :w] += 1.0

    # Warp right frame with the wrong H onto the same canvas.
    warped = cv2.warpPerspective(right, wrong_H, (canvas_w, h))
    warped_mask = cv2.warpPerspective(
        np.full((h, w), 1.0, dtype=np.float32),
        wrong_H,
        (canvas_w, h),
        flags=cv2.INTER_LINEAR,
    )
    canvas += warped.astype(np.float32) * warped_mask[:, :, None]
    weight += warped_mask

    blended = canvas / np.maximum(weight[:, :, None], 1e-6)
    blended = np.clip(blended, 0, 255).astype(np.uint8)

    # Annotate the ghosted region with an arrow + label.
    cv2.rectangle(blended, (95, 10), (175, 130), (0, 0, 255), 2)
    cv2.putText(
        blended, "ghosting",
        (100, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1, cv2.LINE_AA,
    )
    _save("fig_ghosting.png", blended)


def figure_moving_dlt_weights() -> None:
    """Slide 7: visualize the Moving-DLT Gaussian weight field around a query
    point, with scattered correspondences and the gamma floor."""
    size = 400
    rng = np.random.default_rng(0)
    correspondences = rng.uniform(20, size - 20, size=(25, 2)).astype(np.float32)
    query = np.array([size / 2, size / 2], dtype=np.float32)
    sigma = 70.0
    gamma = 0.08

    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    dist_sq = (xx - query[0]) ** 2 + (yy - query[1]) ** 2
    weights = np.maximum(np.exp(-dist_sq / (sigma ** 2)), gamma)

    normed = (weights / weights.max() * 255).astype(np.uint8)
    heat = cv2.applyColorMap(normed, cv2.COLORMAP_INFERNO)

    for cx, cy in correspondences:
        cv2.circle(heat, (int(cx), int(cy)), 4, (255, 255, 255), -1)
        cv2.circle(heat, (int(cx), int(cy)), 5, (0, 0, 0), 1)

    cv2.circle(heat, tuple(query.astype(int)), 10, (0, 255, 255), 2)
    cv2.putText(
        heat, "query x*",
        (int(query[0]) + 14, int(query[1]) + 5),
        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2, cv2.LINE_AA,
    )
    cv2.putText(
        heat, f"sigma={sigma:.0f}, gamma={gamma:.2f}",
        (10, size - 12),
        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA,
    )
    _save("fig_moving_dlt_weights.png", heat)


def figure_cell_grid() -> None:
    """Slide 8: source image with a grid overlay and small per-cell arrows
    suggesting spatially-varying warp direction."""
    image = cv2.imread(str(SOURCE_FRAME))
    image = cv2.resize(image, (360, 280), interpolation=cv2.INTER_LINEAR)
    h, w = image.shape[:2]
    overlay = image.copy()

    cells_x, cells_y = 10, 8
    cell_w = w / cells_x
    cell_h = h / cells_y

    for i in range(1, cells_x):
        x = int(i * cell_w)
        cv2.line(overlay, (x, 0), (x, h), (255, 255, 255), 1, cv2.LINE_AA)
    for j in range(1, cells_y):
        y = int(j * cell_h)
        cv2.line(overlay, (0, y), (w, y), (255, 255, 255), 1, cv2.LINE_AA)

    rng = np.random.default_rng(3)
    for i in range(cells_x):
        for j in range(cells_y):
            cx = int((i + 0.5) * cell_w)
            cy = int((j + 0.5) * cell_h)
            # Simulate a smoothly varying warp direction across the image.
            base_dx = 8 * np.cos((i + j) * 0.4)
            base_dy = 5 * np.sin(i * 0.5 - j * 0.3)
            jitter = rng.normal(0, 1.5, size=2)
            dx = int(base_dx + jitter[0])
            dy = int(base_dy + jitter[1])
            cv2.arrowedLine(
                overlay,
                (cx, cy), (cx + dx, cy + dy),
                (0, 255, 0), 1, cv2.LINE_AA, tipLength=0.35,
            )
            cv2.circle(overlay, (cx, cy), 1, (0, 255, 0), -1)

    blended = cv2.addWeighted(overlay, 0.85, image, 0.15, 0)
    cv2.putText(
        blended, "per-cell H(x*)",
        (10, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 2, cv2.LINE_AA,
    )
    _save("fig_cell_grid.png", blended)


def figure_single_vs_cellwise() -> None:
    """Slide 14: schematic contrasting single-H vs cell-wise H."""
    image = cv2.imread(str(SOURCE_FRAME))
    image = cv2.resize(image, (320, 240), interpolation=cv2.INTER_LINEAR)
    h, w = image.shape[:2]

    def annotate_single(img: np.ndarray) -> np.ndarray:
        out = img.copy()
        cv2.arrowedLine(
            out, (w // 4, h // 2), (3 * w // 4, h // 2),
            (0, 200, 255), 3, cv2.LINE_AA, tipLength=0.2,
        )
        cv2.putText(
            out, "single H",
            (w // 2 - 40, h - 15),
            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 200, 255), 2, cv2.LINE_AA,
        )
        cv2.putText(
            out, "(baseline)",
            (10, 25),
            cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 2, cv2.LINE_AA,
        )
        return out

    def annotate_cellwise(img: np.ndarray) -> np.ndarray:
        out = img.copy()
        cells_x, cells_y = 8, 6
        cell_w = w / cells_x
        cell_h = h / cells_y
        for i in range(1, cells_x):
            cv2.line(out, (int(i * cell_w), 0), (int(i * cell_w), h), (255, 255, 255), 1, cv2.LINE_AA)
        for j in range(1, cells_y):
            cv2.line(out, (0, int(j * cell_h)), (w, int(j * cell_h)), (255, 255, 255), 1, cv2.LINE_AA)
        rng = np.random.default_rng(11)
        for i in range(cells_x):
            for j in range(cells_y):
                cx = int((i + 0.5) * cell_w)
                cy = int((j + 0.5) * cell_h)
                dx = int(10 * np.cos((i + j) * 0.5) + rng.normal(0, 1))
                dy = int(6 * np.sin(i * 0.6 - j * 0.4) + rng.normal(0, 1))
                cv2.arrowedLine(out, (cx, cy), (cx + dx, cy + dy),
                                (0, 255, 0), 1, cv2.LINE_AA, tipLength=0.35)
        cv2.putText(
            out, "cell-wise H",
            (w // 2 - 55, h - 15),
            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2, cv2.LINE_AA,
        )
        cv2.putText(
            out, "(APAP)",
            (10, 25),
            cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 2, cv2.LINE_AA,
        )
        return out

    left = annotate_single(image)
    right = annotate_cellwise(image)
    divider = np.full((h, 6, 3), 40, dtype=np.uint8)
    combined = np.hstack([left, divider, right])
    _save("fig_single_vs_cellwise.png", combined)


def figure_parallax_demo() -> None:
    """Slide 10: synthetic two-depth scene stitched with a single homography,
    producing characteristic parallax ghost on the near object while the far
    background is correctly aligned."""
    h, w = 220, 340
    wide = w * 2
    rng = np.random.default_rng(42)

    # Far background: textured sky + horizon + distant buildings.
    background = rng.integers(180, 220, size=(h, wide, 3), dtype=np.uint8)
    background = cv2.GaussianBlur(background, (7, 7), 0)
    cv2.rectangle(background, (0, int(h * 0.58)), (wide, h), (90, 115, 80), -1)
    for x in range(30, wide - 30, 55):
        bh = rng.integers(int(h * 0.30), int(h * 0.50))
        cv2.rectangle(background, (x, bh), (x + 32, int(h * 0.58)), (70, 70, 70), -1)
        cv2.rectangle(background, (x + 8, bh + 5), (x + 24, bh + 12), (200, 210, 120), -1)

    # Near foreground: a red tree-ish object + green sign on a transparent layer.
    fg_layer = np.zeros((h, wide, 4), dtype=np.uint8)
    cv2.circle(fg_layer, (wide // 2 + 40, int(h * 0.55)), 42, (40, 40, 210, 255), -1)
    cv2.rectangle(fg_layer, (wide // 2 + 32, int(h * 0.55)), (wide // 2 + 48, h - 10),
                  (30, 30, 30, 255), -1)
    cv2.rectangle(fg_layer, (wide // 2 - 120, int(h * 0.42)),
                  (wide // 2 - 60, int(h * 0.60)), (40, 180, 60, 255), -1)
    cv2.rectangle(fg_layer, (wide // 2 - 110, int(h * 0.44)),
                  (wide // 2 - 70, int(h * 0.58)), (230, 230, 230, 255), -1)

    def compose(bg_offset: int, fg_offset: int) -> np.ndarray:
        bg_crop = background[:, bg_offset:bg_offset + w].copy()
        fg_crop = fg_layer[:, fg_offset:fg_offset + w]
        alpha = fg_crop[:, :, 3:4].astype(np.float32) / 255.0
        fg_rgb = fg_crop[:, :, :3].astype(np.float32)
        out = bg_crop.astype(np.float32) * (1.0 - alpha) + fg_rgb * alpha
        return np.clip(out, 0, 255).astype(np.uint8)

    # Two views. Foreground (near) shifts more in image space than background (far).
    view_a = compose(bg_offset=wide // 2 - w // 2, fg_offset=wide // 2 - w // 2)
    view_b = compose(bg_offset=wide // 2 - w // 2 + 25, fg_offset=wide // 2 - w // 2 + 55)

    # Single-H stitch: the best pure-translation H aligns the background
    # (offset 25), so apply that to view_b and blend.
    stitched = np.zeros((h, w + 25, 3), dtype=np.float32)
    weight = np.zeros((h, w + 25), dtype=np.float32)
    stitched[:, :w] += view_a.astype(np.float32)
    weight[:, :w] += 1.0
    stitched[:, 25:25 + w] += view_b.astype(np.float32)
    weight[:, 25:25 + w] += 1.0
    single_h = (stitched / np.maximum(weight[:, :, None], 1e-6)).astype(np.uint8)

    # Annotate the ghost area (foreground mismatch).
    ghost_box = (int(w * 0.55), int(h * 0.38), int(w * 0.78), int(h * 0.85))
    cv2.rectangle(single_h, (ghost_box[0], ghost_box[1]),
                  (ghost_box[2], ghost_box[3]), (0, 0, 255), 2)
    cv2.putText(single_h, "parallax ghost",
                (ghost_box[0] - 5, ghost_box[1] - 6),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1, cv2.LINE_AA)

    # Stack the two input views above the stitch for context.
    label_bar = np.full((22, 2 * w + 8, 3), 240, dtype=np.uint8)
    cv2.putText(label_bar, "View A",
                (w // 2 - 30, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 0), 1, cv2.LINE_AA)
    cv2.putText(label_bar, "View B",
                (w + 8 + w // 2 - 30, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 0), 1, cv2.LINE_AA)
    separator = np.full((h, 8, 3), 240, dtype=np.uint8)
    input_row = np.hstack([view_a, separator, view_b])

    caption = np.full((22, single_h.shape[1], 3), 240, dtype=np.uint8)
    cv2.putText(caption, "Single-H stitch (background aligned, foreground ghosts)",
                (6, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 1, cv2.LINE_AA)

    # Center the single-H stitch under the two views (they are wider).
    pad = (input_row.shape[1] - single_h.shape[1]) // 2
    padded_stitch = np.full((single_h.shape[0], input_row.shape[1], 3), 240, dtype=np.uint8)
    padded_stitch[:, pad:pad + single_h.shape[1]] = single_h
    padded_caption = np.full((22, input_row.shape[1], 3), 240, dtype=np.uint8)
    padded_caption[:, pad:pad + caption.shape[1]] = caption

    combined = np.vstack([label_bar, input_row, padded_caption, padded_stitch])
    _save("fig_parallax_demo.png", combined)


def figure_pipeline_output() -> None:
    """Slide 14 companion: the project's actual baseline panorama, for an
    honest 'here is where I am today' visual."""
    candidate = REPO_ROOT / "results" / "smoke-robust" / "panorama.jpg"
    if not candidate.exists():
        print(f"skipping fig_pipeline_output.png (missing {candidate})")
        return
    panorama = cv2.imread(str(candidate))
    cv2.putText(
        panorama, "iPanorama baseline (single-H per pair)",
        (8, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 2, cv2.LINE_AA,
    )
    cv2.putText(
        panorama, "iPanorama baseline (single-H per pair)",
        (8, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1, cv2.LINE_AA,
    )
    _save("fig_ipanorama_baseline.png", panorama)


def main() -> None:
    figure_ghosting()
    figure_moving_dlt_weights()
    figure_cell_grid()
    figure_single_vs_cellwise()
    figure_parallax_demo()
    figure_pipeline_output()


if __name__ == "__main__":
    main()
