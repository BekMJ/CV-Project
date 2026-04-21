from __future__ import annotations

import json
from pathlib import Path

from cvproject.cli import main
from fixtures import write_reference_panorama, write_sequence


def test_stitch_records_configurable_metrics(tmp_path: Path):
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
            "--feature",
            "orb",
            "--no-ransac",
        ]
    )

    assert exit_code == 0
    payload = json.loads((output_dir / "run.json").read_text(encoding="utf-8"))
    assert payload["config"]["detector_name"] == "orb"
    assert payload["config"]["use_ransac"] is False
    assert payload["config"]["projection"] == "planar"
    assert payload["config"]["exposure_compensation"] is False
    assert payload["config"]["blend_mode"] == "average"
    assert payload["aggregate_metrics"]["pair_count"] == 2
    assert payload["aggregate_metrics"]["total_matches"] >= payload["aggregate_metrics"]["total_inliers"]
    assert payload["aggregate_metrics"]["mean_inlier_ratio"] >= 0.0
    assert payload["alignment"]["reference_frame_index"] == 1
    assert payload["photometric"]["exposure_gains"] == [1.0, 1.0, 1.0]


def test_stitch_cylindrical_projection_records_alignment(tmp_path: Path):
    input_dir = tmp_path / "sequence"
    output_dir = tmp_path / "cylindrical"
    input_dir.mkdir()
    write_sequence(input_dir)

    exit_code = main(
        [
            "stitch",
            "--input-dir",
            str(input_dir),
            "--output-dir",
            str(output_dir),
            "--feature",
            "sift",
            "--projection",
            "cylindrical",
        ]
    )

    assert exit_code == 0
    payload = json.loads((output_dir / "run.json").read_text(encoding="utf-8"))
    assert payload["config"]["projection"] == "cylindrical"
    assert payload["config"]["cylindrical_focal_length"] is not None
    assert payload["alignment"]["reference_frame_index"] == 1
    assert len(payload["alignment"]["global_transforms"]) == 3


def test_exposure_compensation_records_nontrivial_gains(tmp_path: Path):
    input_dir = tmp_path / "shifted-sequence"
    output_dir = tmp_path / "shifted-output"
    input_dir.mkdir()
    write_sequence(input_dir, gains=[0.7, 1.0, 1.3])

    exit_code = main(
        [
            "stitch",
            "--input-dir",
            str(input_dir),
            "--output-dir",
            str(output_dir),
            "--feature",
            "sift",
            "--exposure-compensation",
            "--blend-mode",
            "feather",
        ]
    )

    assert exit_code == 0
    payload = json.loads((output_dir / "run.json").read_text(encoding="utf-8"))
    assert payload["config"]["exposure_compensation"] is True
    assert payload["config"]["blend_mode"] == "feather"
    gains = payload["photometric"]["exposure_gains"]
    assert len(gains) == 3
    assert any(abs(gain - 1.0) > 0.05 for gain in gains)


def test_batch_eval_writes_comparison_summary(tmp_path: Path):
    input_dir = tmp_path / "sequence"
    output_dir = tmp_path / "batch"
    input_dir.mkdir()
    write_sequence(input_dir, gains=[0.7, 1.0, 1.3])

    exit_code = main(
        [
            "batch-eval",
            "--input-dir",
            str(input_dir),
            "--output-dir",
            str(output_dir),
            "--feature",
            "sift",
            "--ransac-mode",
            "on",
            "--projection",
            "planar",
            "--exposure-mode",
            "off",
            "--exposure-mode",
            "on",
            "--blend-mode",
            "average",
            "--blend-mode",
            "feather",
        ]
    )

    assert exit_code == 0
    comparison_path = output_dir / "comparison.json"
    summary_csv_path = output_dir / "summary.csv"
    report_path = output_dir / "report.md"
    assert comparison_path.exists()
    assert summary_csv_path.exists()
    assert report_path.exists()

    payload = json.loads(comparison_path.read_text(encoding="utf-8"))
    assert payload["sequences"] == ["sequence"]
    assert payload["experiments"] == [
        "sift-ransac-no-expcomp-average",
        "sift-ransac-no-expcomp-feather",
        "sift-ransac-expcomp-average",
        "sift-ransac-expcomp-feather",
    ]
    assert payload["run_count"] == 4
    assert len(payload["runs"]) == 4
    assert payload["report_artifacts"]["summary_csv"].endswith("summary.csv")
    assert payload["report_artifacts"]["report_markdown"].endswith("report.md")
    for run in payload["runs"]:
        assert run["aggregate_metrics"]["pair_count"] == 2
        assert run["config"]["projection"] == "planar"
        assert run["config"]["blend_mode"] in {"average", "feather"}
        assert run["config"]["exposure_compensation"] in {True, False}
        assert run["alignment"]["reference_frame_index"] == 1
        assert len(run["photometric"]["exposure_gains"]) == 3
        assert run["reference_comparison"]["status"] == "missing"
        assert Path(run["artifacts"]["run"]).exists()

    report_text = report_path.read_text(encoding="utf-8")
    assert "# Evaluation Report" in report_text
    assert "## sequence" in report_text
    assert "missing" in report_text


def test_batch_eval_generates_reference_comparison_artifacts(tmp_path: Path):
    input_dir = tmp_path / "sequence"
    output_dir = tmp_path / "reference-batch"
    input_dir.mkdir()
    write_sequence(input_dir, gains=[0.8, 1.0, 1.2])
    write_reference_panorama(input_dir, gain=1.0)

    exit_code = main(
        [
            "batch-eval",
            "--input-dir",
            str(input_dir),
            "--output-dir",
            str(output_dir),
            "--feature",
            "sift",
            "--ransac-mode",
            "on",
            "--blend-mode",
            "feather",
            "--exposure-mode",
            "on",
        ]
    )

    assert exit_code == 0
    payload = json.loads((output_dir / "comparison.json").read_text(encoding="utf-8"))
    assert payload["run_count"] == 1
    run = payload["runs"][0]
    assert run["aggregate_metrics"]["pair_count"] == 2
    assert run["reference_comparison"]["status"] == "available"
    assert run["reference_comparison"]["metrics"]["mae_gray"] >= 0.0
    assert Path(run["reference_comparison"]["artifact"]).exists()
