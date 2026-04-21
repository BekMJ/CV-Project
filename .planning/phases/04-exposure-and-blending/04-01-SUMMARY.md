# Plan 04-01 Summary

## Completed

- Added overlap-based scalar exposure compensation with normalized per-frame gains
- Recorded exposure settings and gains in `run.json`
- Added test coverage using a brightness-shifted synthetic sequence

## Verification

- `source .venv/bin/activate && pytest -q`
- `source .venv/bin/activate && python -m cvproject.cli stitch --help`

## Notes

Gain estimation is intentionally clipped and overlap-thresholded so the photometric correction stays stable when overlap is weak.

