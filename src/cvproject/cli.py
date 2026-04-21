from __future__ import annotations

import argparse
import sys

from .evaluation import run_batch_evaluation
from .stitching import execute_stitch


def add_common_stitch_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--input-dir",
        required=True,
        help="Directory containing an ordered overlapping image sequence.",
    )
    parser.add_argument(
        "--output-dir",
        required=True,
        help="Directory where the panorama and debug artifacts will be written.",
    )
    parser.add_argument(
        "--feature",
        default="orb",
        choices=("orb", "sift"),
        help="Feature detector to use for the run.",
    )
    parser.add_argument(
        "--no-ransac",
        action="store_true",
        help="Disable RANSAC during homography estimation.",
    )
    parser.add_argument(
        "--ratio-test",
        type=float,
        default=0.75,
        help="Lowe ratio-test threshold for descriptor filtering.",
    )
    parser.add_argument(
        "--max-features",
        type=int,
        default=4000,
        help="Maximum number of detector features to request per image.",
    )
    parser.add_argument(
        "--projection",
        default="planar",
        choices=("planar", "cylindrical"),
        help="Projection model to use during stitching.",
    )
    parser.add_argument(
        "--cylindrical-focal-length",
        type=float,
        help="Optional focal length to use for cylindrical projection.",
    )
    parser.add_argument(
        "--exposure-compensation",
        action="store_true",
        help="Estimate and apply scalar exposure gains across overlapping images.",
    )
    parser.add_argument(
        "--blend-mode",
        default="average",
        choices=("average", "feather"),
        help="Overlap blending mode to use during composition.",
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run the iPanorama experiment harness."
    )
    subparsers = parser.add_subparsers(dest="command")

    stitch_parser = subparsers.add_parser(
        "stitch",
        help="Run one stitching experiment on an ordered image sequence.",
    )
    add_common_stitch_args(stitch_parser)

    batch_parser = subparsers.add_parser(
        "batch-eval",
        help="Run a batch of named experiment configurations over one or more sequences.",
    )
    batch_parser.add_argument(
        "--input-dir",
        dest="input_dirs",
        action="append",
        required=True,
        help="Input sequence directory. Repeat for multiple sequences.",
    )
    batch_parser.add_argument(
        "--output-dir",
        required=True,
        help="Directory where comparison outputs will be written.",
    )
    batch_parser.add_argument(
        "--feature",
        dest="features",
        action="append",
        choices=("orb", "sift"),
        help="Feature detector to include. Repeat to expand the matrix. Defaults to ORB and SIFT.",
    )
    batch_parser.add_argument(
        "--ransac-mode",
        dest="ransac_modes",
        action="append",
        choices=("on", "off"),
        help="RANSAC modes to include. Repeat to expand the matrix. Defaults to both.",
    )
    batch_parser.add_argument(
        "--projection",
        dest="projections",
        action="append",
        choices=("planar", "cylindrical"),
        help="Projection modes to include. Repeat to expand the matrix. Defaults to planar only.",
    )
    batch_parser.add_argument(
        "--exposure-mode",
        dest="exposure_modes",
        action="append",
        choices=("on", "off"),
        help="Exposure compensation modes to include. Repeat to expand the matrix. Defaults to off.",
    )
    batch_parser.add_argument(
        "--blend-mode",
        dest="blend_modes",
        action="append",
        choices=("average", "feather"),
        help="Blend modes to include. Repeat to expand the matrix. Defaults to average.",
    )
    batch_parser.add_argument(
        "--ratio-test",
        type=float,
        default=0.75,
        help="Lowe ratio-test threshold for descriptor filtering.",
    )
    batch_parser.add_argument(
        "--max-features",
        type=int,
        default=4000,
        help="Maximum number of detector features to request per image.",
    )
    batch_parser.add_argument(
        "--cylindrical-focal-length",
        type=float,
        help="Optional focal length to use for cylindrical runs.",
    )
    return parser


def normalize_argv(argv: list[str] | None) -> list[str]:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args:
        return args
    if args[0] not in {"stitch", "batch-eval", "-h", "--help"}:
        return ["stitch", *args]
    return args


def run_stitch_command(args: argparse.Namespace) -> int:
    result, artifacts = execute_stitch(
        input_dir=args.input_dir,
        output_dir=args.output_dir,
        detector_name=args.feature,
        use_ransac=not args.no_ransac,
        ratio_test=args.ratio_test,
        max_features=args.max_features,
        projection=args.projection,
        cylindrical_focal_length=args.cylindrical_focal_length,
        exposure_compensation=args.exposure_compensation,
        blend_mode=args.blend_mode,
    )

    print("Stitch experiment complete")
    print(f"Images: {len(result.image_names)}")
    print(f"Canvas: {result.canvas_size[0]}x{result.canvas_size[1]}")
    print(f"Detector: {result.config.detector_name}")
    print(f"RANSAC: {'on' if result.config.use_ransac else 'off'}")
    print(f"Projection: {result.config.projection}")
    print(f"Exposure compensation: {'on' if result.config.exposure_compensation else 'off'}")
    print(f"Blend mode: {result.config.blend_mode}")
    print(f"Reference frame: {result.reference_frame_index}")
    print(f"Panorama: {artifacts['panorama']}")
    print(f"Metadata: {artifacts['run']}")
    for report in result.pair_reports:
        print(
            "Pair "
            f"{report.pair_index}: matches={report.match_count}, "
            f"inliers={report.inlier_count}, "
            f"ratio={report.inlier_ratio:.3f}, "
            f"reproj={report.reprojection_error:.3f}"
        )
    return 0


def run_batch_command(args: argparse.Namespace) -> int:
    features = args.features or ["orb", "sift"]
    ransac_modes = args.ransac_modes or ["on", "off"]
    projections = args.projections or ["planar"]
    exposure_modes = args.exposure_modes or ["off"]
    blend_modes = args.blend_modes or ["average"]
    summary = run_batch_evaluation(
        input_dirs=args.input_dirs,
        output_dir=args.output_dir,
        features=features,
        ransac_modes=ransac_modes,
        projections=projections,
        exposure_modes=exposure_modes,
        blend_modes=blend_modes,
        ratio_test=args.ratio_test,
        max_features=args.max_features,
        cylindrical_focal_length=args.cylindrical_focal_length,
    )
    print("Batch evaluation complete")
    print(f"Sequences: {len(summary['sequences'])}")
    print(f"Experiments: {len(summary['experiments'])}")
    print(f"Runs: {summary['run_count']}")
    print(f"Comparison: {args.output_dir}/comparison.json")
    print(f"Summary CSV: {summary['report_artifacts']['summary_csv']}")
    print(f"Report: {summary['report_artifacts']['report_markdown']}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    normalized = normalize_argv(argv)
    args = parser.parse_args(normalized)

    if args.command == "stitch":
        return run_stitch_command(args)
    if args.command == "batch-eval":
        return run_batch_command(args)

    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
