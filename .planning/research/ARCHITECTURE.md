# Architecture Research

**Domain:** panorama stitching pipeline with prototype mobile client
**Researched:** 2026-03-29
**Confidence:** HIGH

## Standard Architecture

### System Overview

```text
┌─────────────────────────────────────────────────────────────┐
│                    Capture / Input Layer                    │
├─────────────────────────────────────────────────────────────┤
│  Local image folders          iPhone prototype import/cap  │
├─────────────────────────────────────────────────────────────┤
│                  Panorama Pipeline Layer                    │
├─────────────────────────────────────────────────────────────┤
│  Feature detection → Matching → Geometry → Warping         │
│  Projection         → Compensation → Blending              │
├─────────────────────────────────────────────────────────────┤
│                  Evaluation / Artifact Layer                │
├─────────────────────────────────────────────────────────────┤
│  Output panoramas   Debug matches   Metrics   Reports       │
└─────────────────────────────────────────────────────────────┘
```

### Component Responsibilities

| Component | Responsibility | Typical Implementation |
|-----------|----------------|------------------------|
| Input loader | Discover and read ordered image sequences | Python I/O utilities with deterministic sorting |
| Stitching pipeline | Produce transforms and panorama outputs | OpenCV + NumPy modules with stage-oriented helpers |
| Evaluation layer | Save diagnostics and metrics | JSON, plots, and result-image outputs under `results/` |
| iPhone prototype | Capture/import, preview, export | SwiftUI UI shell around the project workflow |

## Recommended Project Structure

```text
src/
├── cvproject/
│   ├── cli.py          # command entrypoint
│   ├── io.py           # dataset and artifact helpers
│   ├── features.py     # feature extraction and matching
│   ├── homography.py   # transform estimation
│   └── stitching.py    # panorama assembly pipeline
docs/
├── proposal.tex
results/
└── ...                 # generated panoramas and diagnostics
data/
└── ...                 # captured image sequences
```

## Architectural Patterns

### Pattern 1: Stage-Oriented Pipeline

**What:** Keep each CV stage in its own small module with explicit inputs/outputs.
**When to use:** Always for experiment-heavy work where swaps and ablations are expected.
**Trade-offs:** Slightly more boilerplate, but much easier to debug and evaluate.

### Pattern 2: Artifact-First Execution

**What:** Every run writes panorama output plus enough metadata to compare runs later.
**When to use:** From the first executable baseline onward.
**Trade-offs:** More files on disk, but dramatically better reproducibility.

### Pattern 3: Thin App Integration

**What:** Keep the mobile layer thin and avoid burying CV logic in UI code.
**When to use:** When the app’s job is demonstration rather than productization.
**Trade-offs:** Less “native” sophistication, but much lower integration risk.

## Anti-Patterns

### Anti-Pattern 1: One giant notebook or script

**What people do:** Put loading, matching, warping, plotting, and evaluation in one file.
**Why it's wrong:** Makes later upgrades like cylindrical projection or blending changes painful.
**Do this instead:** Preserve stage boundaries from the first baseline.

### Anti-Pattern 2: Building the app before the algorithm is stable

**What people do:** Spend time on UI and device plumbing before validating the stitcher.
**Why it's wrong:** Hides algorithm failures behind product work and burns the timeline.
**Do this instead:** Finish and evaluate the Python baseline first.

## Sources

- Project proposal in `docs/proposal.tex`

---
*Architecture research for: panorama stitching project*
*Researched: 2026-03-29*

