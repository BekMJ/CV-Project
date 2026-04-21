from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable

import cv2

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff"}
IGNORED_IMAGE_NAMES = {
    "reference_panorama.png",
    "reference_panorama.jpg",
    "iphone_native.png",
    "iphone_native.jpg",
    "native_panorama.png",
    "native_panorama.jpg",
}


def list_image_paths(input_dir: str | Path) -> list[Path]:
    directory = Path(input_dir)
    if not directory.exists():
        raise FileNotFoundError(f"Input directory does not exist: {directory}")
    if not directory.is_dir():
        raise NotADirectoryError(f"Input path is not a directory: {directory}")

    image_paths = sorted(
        path
        for path in directory.iterdir()
        if path.suffix.lower() in IMAGE_EXTENSIONS
        and path.name not in IGNORED_IMAGE_NAMES
    )
    if len(image_paths) < 2:
        raise ValueError(
            f"Expected at least 2 images in {directory}, found {len(image_paths)}"
        )
    return image_paths


def load_image_sequence(input_dir: str | Path) -> tuple[list[Path], list]:
    image_paths = list_image_paths(input_dir)
    images = []
    for image_path in image_paths:
        image = cv2.imread(str(image_path), cv2.IMREAD_COLOR)
        if image is None:
            raise ValueError(f"Failed to read image: {image_path}")
        images.append(image)
    return image_paths, images


def ensure_dir(path: str | Path) -> Path:
    directory = Path(path)
    directory.mkdir(parents=True, exist_ok=True)
    return directory


def write_image(path: str | Path, image) -> Path:
    output_path = Path(path)
    ensure_dir(output_path.parent)
    if not cv2.imwrite(str(output_path), image):
        raise ValueError(f"Failed to write image: {output_path}")
    return output_path


def write_json(path: str | Path, payload: dict) -> Path:
    output_path = Path(path)
    ensure_dir(output_path.parent)
    output_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return output_path


def relative_names(paths: Iterable[Path]) -> list[str]:
    return [path.name for path in paths]
