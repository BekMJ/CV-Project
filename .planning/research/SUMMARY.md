# Project Research Summary

**Project:** iPanorama
**Domain:** panorama stitching system with a lightweight iPhone prototype
**Researched:** 2026-03-29
**Confidence:** HIGH

## Executive Summary

This project is best approached as an experiment-first computer vision pipeline with a thin mobile integration layer. The Python/OpenCV baseline should come first so matching, geometry, projection, exposure handling, and blending can be measured and improved before any mobile effort absorbs time.

The main roadmap implication is straightforward: first make the baseline executable and debuggable, then add experimental controls, then upgrade geometry, then improve appearance, then build evaluation assets, and only after that wire up the iPhone prototype. That ordering protects the project from the two biggest risks in the proposal: unstable stitching quality and overspending effort on mobile integration before the core algorithm is reliable.

## Key Findings

### Recommended Stack

Use Python 3.11+, OpenCV 4.x, and NumPy for the research pipeline, with pytest for synthetic smoke checks and Matplotlib later for plots. Keep SwiftUI as a thin shell for the eventual prototype rather than the primary development environment.

### Expected Features

**Must have (table stakes):**
- Baseline panorama generation from ordered image folders
- Saved outputs and debug artifacts
- Experimental hooks for feature, geometry, and blending upgrades

**Should have (competitive):**
- Cylindrical projection
- Exposure compensation and stronger blending
- Variant comparison workflow

**Defer (v2+):**
- Real-time or production-grade on-device stitching

### Architecture Approach

The project should be structured as a stage-oriented pipeline: input loading, feature/matching, geometry, warping/composition, then evaluation artifacts. The app layer should remain thin and depend on a stable core workflow rather than owning the algorithm.

### Critical Pitfalls

1. **Weak overlap and fragile matches** — prevent with deterministic input handling, ratio-test filtering, and saved match diagnostics.
2. **Distortion and drift** — address with cylindrical projection and shared-frame alignment before chasing cosmetic polish.
3. **Visible seams** — treat exposure compensation and blending as explicit roadmap work, not a cleanup task.

## Implications for Roadmap

### Phase 1: Baseline Python Stitcher
**Rationale:** Gives the project a runnable artifact immediately.
**Delivers:** CLI-based stitching, output artifacts, and debug matches.
**Avoids:** Early ambiguity around whether the data path and baseline work at all.

### Phase 2: Experiment Harness
**Rationale:** Makes feature and geometry choices measurable instead of anecdotal.
**Delivers:** ORB/SIFT and RANSAC ablations with metrics.

### Phase 3: Projection and Alignment
**Rationale:** Geometry quality should improve before seam cosmetics.
**Delivers:** Cylindrical projection and stronger multi-image alignment.

### Phase 4: Photometric Composition
**Rationale:** Once geometry is acceptable, visible seams become the main weakness.
**Delivers:** Exposure compensation and improved blending.

### Phase 5: Evaluation and Reporting
**Rationale:** The course project needs clear evidence, not just code.
**Delivers:** Batch runs, comparisons, and report-ready artifacts.

### Phase 6: iPhone Prototype
**Rationale:** Comes last so the app demonstrates a workflow backed by real algorithmic progress.
**Delivers:** Capture/import, preview, and export flow.

## Confidence Assessment

| Area | Confidence | Notes |
|------|------------|-------|
| Stack | HIGH | The proposal already constrains the main implementation split |
| Features | HIGH | Directly grounded in the proposal objectives |
| Architecture | HIGH | Standard fit for experiment-heavy CV projects |
| Pitfalls | HIGH | Common panorama-specific failure modes are well understood |

**Overall confidence:** HIGH

## Sources

### Primary (HIGH confidence)
- `docs/proposal.tex` — scope, objectives, timeline, and risks

---
*Research completed: 2026-03-29*
*Ready for roadmap: yes*

