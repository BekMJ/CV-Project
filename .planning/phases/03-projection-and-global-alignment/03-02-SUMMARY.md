# Plan 03-02 Summary

## Completed

- Re-anchored global transforms to the center frame and recorded them in run metadata
- Extended batch evaluation to compare planar and cylindrical geometry runs
- Generated comparison artifacts under `results/phase3-geometry`

## Verification

- `source .venv/bin/activate && python -m cvproject.cli batch-eval --help`
- `source .venv/bin/activate && pytest -q`
- `source .venv/bin/activate && python -m cvproject.cli batch-eval --input-dir data/synthetic_smoke --output-dir results/phase3-geometry --feature orb --ransac-mode on --projection planar --projection cylindrical`

## Notes

The shared-frame anchoring is still built on pairwise homographies, but it removes the worst “compose everything relative to frame 0” bias and exposes the geometry state cleanly in metadata for later comparison.
