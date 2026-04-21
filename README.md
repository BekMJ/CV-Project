# CV Project

Working directory for the ECE-5973 computer vision project.

## Project Focus

The project aims to build `iPanorama`, a lightweight panorama-stitching workflow with two layers:

- a Python/OpenCV research pipeline for local experiments on Mac
- a lightweight iPhone prototype for capture/import, preview, and export

The proposal lives in [docs/proposal.tex](/Users/npl-weng/Documents/CVProject/docs/proposal.tex), and the active GSD planning artifacts live under [`.planning/`](/Users/npl-weng/Documents/CVProject/.planning).

## Repo Layout

- `docs/` for proposal, notes, and report drafts
- `data/` for input image sequences
- `ios/` for the SwiftUI iPhone prototype
- `src/` for Python source code
- `results/` for stitched outputs, plots, and evaluation artifacts
- `.planning/` for GSD project, roadmap, phase, and execution state

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Single Run

Run one stitching experiment against an ordered image sequence:

```bash
python -m cvproject.cli stitch \
  --input-dir data/your-sequence \
  --output-dir results/your-run \
  --feature orb \
  --projection planar
```

Optional comparison controls:

- `--feature orb|sift`
- `--no-ransac`
- `--projection planar|cylindrical`
- `--cylindrical-focal-length 240.0`
- `--exposure-compensation`
- `--blend-mode average|feather`
- `--ratio-test 0.75`
- `--max-features 4000`

Artifacts written to the output directory:

- `panorama.jpg` - stitched panorama image
- `run.json` - run metadata, configuration, and aggregate metrics
- `debug/` - adjacent-pair match visualizations

`run.json` also records alignment metadata and photometric settings, including the shared reference frame, global transforms, and any exposure gains applied during composition.

## Batch Comparison

Run multiple experiment configurations over one or more sequences:

```bash
python -m cvproject.cli batch-eval \
  --input-dir data/synthetic_smoke \
  --output-dir results/phase2-batch \
  --feature orb \
  --feature sift \
  --ransac-mode on \
  --ransac-mode off \
  --projection planar \
  --projection cylindrical \
  --exposure-mode off \
  --exposure-mode on \
  --blend-mode average \
  --blend-mode feather
```

Batch output layout:

- `comparison.json` - summary of all runs and aggregate metrics
- `summary.csv` - flat table for spreadsheet/report workflows
- `report.md` - readable grouped report by sequence and experiment
- `runs/<sequence>/<experiment>/` - per-run panorama, metadata, and debug artifacts

Reference panorama support:

- Place a reference/native panorama in the sequence directory as `reference_panorama.png`, `reference_panorama.jpg`, `iphone_native.png`, or `iphone_native.jpg`
- Batch evaluation will attach `reference_comparison.jpg` beside each run when a reference panorama is present
- `comparison.json`, `summary.csv`, and `report.md` will record whether a reference comparison was available and the simple normalized error metrics that were computed

## iPhone Prototype

The mobile prototype lives in `ios/iPanoramaPrototype`. It is a real SwiftUI/Xcode app that supports:

- ordered frame import from the photo library
- single-frame capture through the camera on device
- in-app panorama preview generation
- panorama export/share through the system share sheet

Build it locally with:

```bash
xcodebuild -project ios/iPanoramaPrototype/iPanoramaPrototype.xcodeproj \
  -target iPanoramaPrototype \
  -sdk iphonesimulator \
  CODE_SIGNING_ALLOWED=NO build
```

The prototype uses a lightweight in-app composer for demo purposes. The full stitching, experiment, and reporting pipeline remains in `src/cvproject/`.

## Verify

```bash
source .venv/bin/activate
pytest -q
```

```bash
xcodebuild -project ios/iPanoramaPrototype/iPanoramaPrototype.xcodeproj \
  -target iPanoramaPrototype \
  -sdk iphonesimulator \
  CODE_SIGNING_ALLOWED=NO build
```
