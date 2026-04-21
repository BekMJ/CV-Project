# iPanorama

## What This Is

iPanorama is an ECE-5973 computer vision project for building a panorama stitching pipeline and a lightweight iPhone prototype around it. The project starts with a Python/OpenCV implementation for experimentation on Mac, then layers on a small SwiftUI app that supports capture, stitching, preview, and export.

## Core Value

Produce visibly better and more robust panoramas than a basic homework-style stitcher while staying lightweight enough to demonstrate on an iPhone workflow.

## Requirements

### Validated

- ✓ Ordered local image-folder input with deterministic artifact output — Phase 1
- ✓ Baseline CLI panorama stitching with saved debug match visualizations — Phase 1
- ✓ Experiment harness compares detector and RANSAC configurations with structured metrics — Phase 2
- ✓ Geometry pipeline supports cylindrical projection and shared-frame alignment metadata — Phase 3
- ✓ Seam-quality controls now include exposure compensation and configurable blend modes — Phase 4
- ✓ Evaluation workflow now emits report-ready summaries and optional reference-panorama comparisons — Phase 5
- ✓ Lightweight iPhone prototype supports import/capture, ordered sequence management, preview stitching, and export — Phase 6

### Active

- [ ] Gather real-world iPhone capture sequences and run them through both the Python evaluator and the prototype demo flow.
- [ ] Decide whether any of the Python stitching stack should migrate on-device for a stronger final presentation.
- [ ] Tighten robustness on difficult scenes with more parallax, exposure variation, and low-texture regions.

### Out of Scope

- Production-grade real-time on-device stitching — too large for the course timeline; prototype quality is sufficient.
- Full cloud sync or backend services — not needed for the project’s evaluation goals.
- Video panorama reconstruction from dense frame streams — image sequences are the primary data format for this milestone.

## Context

The project proposal already defines the intended direction: begin from the HW3 panorama baseline, then extend it with cylindrical projection, exposure compensation, and improved seam handling. The repo started as a simple scaffold with `docs/`, `data/`, `src/`, and `results/`, and no implementation yet.

Primary implementation work will happen in Python with OpenCV and NumPy so algorithmic experiments are easy to run and compare. The iPhone portion is a lightweight prototype rather than a production app, which means the roadmap should prioritize reliable algorithm development and evaluation before mobile integration.

## Constraints

- **Timeline**: Course project cadence with a 7-week proposal timeline — milestones need to be incremental and demoable.
- **Tech stack**: Python/OpenCV for core algorithm work and Swift/SwiftUI for the prototype — this split is already committed in the proposal.
- **Data**: Self-collected iPhone capture sequences across multiple scene types — the pipeline must operate on ordered local image folders.
- **Evaluation**: Must compare against both a homework-style baseline and iPhone native panorama output — experimentation and artifact capture are first-class needs.

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Start with a Python CLI pipeline before mobile work | Fastest way to iterate on matching, warping, and blending | ✓ Good |
| Use GSD planning artifacts in-repo | Keeps roadmap, phase plans, and execution state persistent | ✓ Good |
| Execute phases sequentially | Matches the request to auto-run phases one by one and reduces merge/conflict risk | ✓ Good |
| Use explicit `stitch` and `batch-eval` CLI modes | Keeps single-run and comparison workflows on the same execution path | ✓ Good |
| Re-anchor panoramas to the center frame | Reduces left-edge bias from always composing in the first frame | ✓ Good |
| Keep photometric and blend settings as metadata-backed experiment controls | Makes seam-quality comparisons reproducible instead of visual-only | ✓ Good |
| Exclude reference panorama files from sequence input discovery | Prevents evaluation assets from corrupting stitching runs | ✓ Good |
| Keep the iPhone prototype as a real Xcode target in-repo | Makes the final demo buildable and inspectable without extra setup tooling | ✓ Good |
| Use a lightweight in-app composer for preview/export | Delivers a working mobile workflow without blocking on a full on-device port of the Python stitcher | ✓ Good |

---
*Last updated: 2026-03-30 after Phase 6*
