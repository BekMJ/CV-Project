from __future__ import annotations

from pathlib import Path

import cv2

from cvproject.cli import main
from fixtures import write_sequence


def test_baseline_cli_smoke(tmp_path: Path):
    input_dir = tmp_path / "sequence"
    output_dir = tmp_path / "output"
    input_dir.mkdir()
    write_sequence(input_dir)

    exit_code = main(
        [
            "stitch",
            "--input-dir",
            str(input_dir),
            "--output-dir",
            str(output_dir),
        ]
    )

    assert exit_code == 0
    panorama_path = output_dir / "panorama.jpg"
    run_path = output_dir / "run.json"
    debug_dir = output_dir / "debug"

    assert panorama_path.exists()
    assert run_path.exists()
    assert debug_dir.exists()

    panorama = cv2.imread(str(panorama_path))
    assert panorama is not None
    assert panorama.shape[1] >= 260

    metadata = run_path.read_text(encoding="utf-8")
    assert '"detector_name": "orb"' in metadata
    assert '"use_ransac": true' in metadata
