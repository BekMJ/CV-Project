# Pitfalls Research

**Domain:** panorama stitching pipeline
**Researched:** 2026-03-29
**Confidence:** HIGH

## Critical Pitfalls

### Pitfall 1: Weak overlap or too few reliable matches

**What goes wrong:**
Homography estimation fails or produces unstable warps, leading to torn or collapsed panoramas.

**Why it happens:**
Low-texture scenes, large viewpoint changes, or unfiltered descriptor matches leave too little geometric signal.

**How to avoid:**
Start with adjacent-image matching, ratio-test filtering, minimum match thresholds, and saved debug match images.

**Warning signs:**
Very low match counts, low inlier ratios, or wildly oversized output canvases.

**Phase to address:**
Phase 1 and Phase 2

---

### Pitfall 2: Distortion and drift in wide panoramas

**What goes wrong:**
Even with successful pairwise homographies, the panorama bends or stretches unpleasantly across the field of view.

**Why it happens:**
Plain planar warping is a weak model for wider camera sweeps.

**How to avoid:**
Introduce cylindrical projection and explicit shared-frame alignment before focusing on cosmetic blending.

**Warning signs:**
Straight vertical structures curve or the panorama width expands unrealistically.

**Phase to address:**
Phase 3

---

### Pitfall 3: Seams remain obvious after geometry works

**What goes wrong:**
Brightness shifts and edge transitions make the result look amateur even if alignment is decent.

**Why it happens:**
Consumer phone captures vary in exposure and overlap composition.

**How to avoid:**
Plan exposure compensation and stronger blending as dedicated follow-up phases, not afterthoughts.

**Warning signs:**
Visible vertical seams, repeated ghost edges, and harsh overlap bands.

**Phase to address:**
Phase 4

## Technical Debt Patterns

| Shortcut | Immediate Benefit | Long-term Cost | When Acceptable |
|----------|-------------------|----------------|-----------------|
| Hard-coding one dataset path | Faster first demo | Breaks evaluation repeatability | Never, once a CLI exists |
| Skipping artifact metadata | Slightly less code | Makes comparisons and debugging much harder | Only for throwaway experiments, not repo code |

## "Looks Done But Isn't" Checklist

- [ ] **Baseline stitcher:** Often missing saved diagnostics — verify pairwise match visualizations exist.
- [ ] **Panorama output:** Often missing deterministic ordering — verify input file sorting is explicit.
- [ ] **Evaluation-ready pipeline:** Often missing machine-readable metadata — verify JSON summaries are emitted.
- [ ] **Prototype app:** Often missing export path clarity — verify saved result handling is part of the UI flow.

## Pitfall-to-Phase Mapping

| Pitfall | Prevention Phase | Verification |
|---------|------------------|--------------|
| Weak overlap and fragile matches | Phase 1 and 2 | Pair reports show enough matches and inliers |
| Distortion and drift | Phase 3 | Wide scenes show reduced bending compared with planar baseline |
| Visible seams | Phase 4 | Overlaps are smoother in side-by-side comparisons |

## Sources

- Project proposal in `docs/proposal.tex`
- Standard panorama stitching failure modes from coursework and common CV practice

---
*Pitfalls research for: panorama stitching project*
*Researched: 2026-03-29*

