from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np


def make_base_canvas() -> np.ndarray:
    rng = np.random.default_rng(7)
    canvas = rng.integers(180, 256, size=(140, 360, 3), dtype=np.uint8)
    canvas = cv2.GaussianBlur(canvas, (5, 5), 0)
    cv2.putText(canvas, "PANORAMA", (20, 45), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 0), 2)
    cv2.circle(canvas, (90, 90), 22, (255, 0, 0), -1)
    cv2.rectangle(canvas, (150, 55), (210, 120), (0, 180, 0), -1)
    cv2.line(canvas, (240, 25), (340, 120), (0, 0, 255), 4)
    cv2.putText(canvas, "CV", (250, 80), cv2.FONT_HERSHEY_SIMPLEX, 1.1, (0, 0, 0), 2)
    for x, y in rng.integers(low=[10, 10], high=[350, 130], size=(30, 2)):
        color = tuple(int(value) for value in rng.integers(0, 220, size=3))
        cv2.circle(canvas, (int(x), int(y)), 2, color, -1)
    return canvas


def write_sequence(input_dir: Path, gains: list[float] | None = None) -> None:
    canvas = make_base_canvas()
    windows = [(0, 180), (90, 270), (180, 360)]
    gains = gains or [1.0, 1.0, 1.0]
    for index, (start, end) in enumerate(windows, start=1):
        crop = canvas[:, start:end].copy()
        gain = gains[index - 1]
        crop = np.clip(crop.astype(np.float32) * gain, 0, 255).astype(np.uint8)
        assert cv2.imwrite(str(input_dir / f"frame_{index:02d}.png"), crop)


def write_reference_panorama(input_dir: Path, gain: float = 1.0) -> None:
    canvas = make_base_canvas()
    canvas = np.clip(canvas.astype(np.float32) * gain, 0, 255).astype(np.uint8)
    assert cv2.imwrite(str(input_dir / "reference_panorama.png"), canvas)
