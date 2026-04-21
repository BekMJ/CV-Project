from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np


@dataclass
class PreparedFrame:
    image: np.ndarray
    mask: np.ndarray


def planar_frame(image: np.ndarray) -> PreparedFrame:
    mask = np.full(image.shape[:2], 255, dtype=np.uint8)
    return PreparedFrame(image=image, mask=mask)


def default_cylindrical_focal_length(width: int) -> float:
    return float(width * 1.2)


def cylindrical_project(image: np.ndarray, focal_length: float) -> PreparedFrame:
    height, width = image.shape[:2]
    center_x = (width - 1) / 2.0
    center_y = (height - 1) / 2.0

    grid_y, grid_x = np.indices((height, width), dtype=np.float32)
    theta = (grid_x - center_x) / focal_length
    offset_y = (grid_y - center_y) / focal_length

    tan_theta = np.tan(theta)
    source_x = focal_length * tan_theta + center_x
    source_y = focal_length * offset_y * np.sqrt(tan_theta * tan_theta + 1.0) + center_y

    projected = cv2.remap(
        image,
        source_x.astype(np.float32),
        source_y.astype(np.float32),
        interpolation=cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_CONSTANT,
    )
    source_mask = np.full((height, width), 255, dtype=np.uint8)
    mask = cv2.remap(
        source_mask,
        source_x.astype(np.float32),
        source_y.astype(np.float32),
        interpolation=cv2.INTER_NEAREST,
        borderMode=cv2.BORDER_CONSTANT,
    )
    return PreparedFrame(image=projected, mask=mask)
