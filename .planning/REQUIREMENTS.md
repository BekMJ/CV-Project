# Requirements: iPanorama

**Defined:** 2026-03-29
**Core Value:** Produce visibly better and more robust panoramas than a basic homework-style stitcher while staying lightweight enough to demonstrate on an iPhone workflow.

## v1 Requirements

### Data and Artifacts

- [x] **DATA-01**: User can point the pipeline at a local folder containing an ordered overlapping image sequence.
- [x] **DATA-02**: Pipeline saves panorama outputs and debugging artifacts for each run.

### Baseline Stitching

- [x] **BASE-01**: User can run a baseline panorama stitch from the command line over two or more overlapping images.
- [x] **BASE-02**: Pipeline saves pairwise feature-match visualizations for baseline debugging.

### Experiment Controls

- [x] **EXP-01**: User can compare ORB and SIFT feature pipelines through configuration.
- [x] **EXP-02**: User can compare homography estimation with and without RANSAC.
- [x] **EXP-03**: Pipeline reports per-run runtime, match count, inlier ratio, and reprojection error.

### Geometry and Projection

- [x] **GEO-01**: Pipeline can project images onto a cylindrical surface before stitching.
- [x] **GEO-02**: Pipeline aligns all images into a shared panorama coordinate frame for multi-image sequences.

### Composition Quality

- [x] **COMP-01**: Pipeline compensates for exposure differences across overlaps.
- [x] **COMP-02**: Pipeline supports both a simple feather baseline and an improved blending strategy.

### Evaluation

- [x] **EVAL-01**: User can run batch ablations across captured sequences and collect result artifacts.
- [x] **EVAL-02**: Project produces comparison-ready outputs against iPhone native panorama captures.

### Mobile Prototype

- [x] **APP-01**: Lightweight iPhone prototype can capture or import an ordered image sequence.
- [x] **APP-02**: Lightweight iPhone prototype can preview and export a stitched panorama result.

## v2 Requirements

### Advanced Stitching

- **ADV-01**: Pipeline handles stronger parallax and dynamic-scene failures with dedicated robustness techniques.
- **ADV-02**: Prototype performs more of the stitching workflow directly on device.

## Out of Scope

| Feature | Reason |
|---------|--------|
| Production-quality real-time panorama mode | Too large for the course scope and not required by the proposal |
| Cloud syncing or multi-user workflows | Not related to the core CV research objective |

## Traceability

| Requirement | Phase | Status |
|-------------|-------|--------|
| DATA-01 | Phase 1 | Complete |
| DATA-02 | Phase 1 | Complete |
| BASE-01 | Phase 1 | Complete |
| BASE-02 | Phase 1 | Complete |
| EXP-01 | Phase 2 | Complete |
| EXP-02 | Phase 2 | Complete |
| EXP-03 | Phase 2 | Complete |
| GEO-01 | Phase 3 | Complete |
| GEO-02 | Phase 3 | Complete |
| COMP-01 | Phase 4 | Complete |
| COMP-02 | Phase 4 | Complete |
| EVAL-01 | Phase 5 | Complete |
| EVAL-02 | Phase 5 | Complete |
| APP-01 | Phase 6 | Complete |
| APP-02 | Phase 6 | Complete |

**Coverage:**
- v1 requirements: 15 total
- Mapped to phases: 15
- Unmapped: 0 ✓
- Completed v1 requirements: 15/15

---
*Requirements defined: 2026-03-29*
*Last updated: 2026-03-30 after Phase 6 completion*
