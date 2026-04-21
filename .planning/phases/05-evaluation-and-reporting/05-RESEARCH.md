# Phase 5 Research

## Objective

Make the evaluation workflow useful for the course report without overbuilding a full analytics subsystem.

## Key Findings

- The harness already produces stable per-run JSON, so Phase 5 should aggregate and reformat existing metadata rather than invent another execution path.
- Markdown and CSV are the right low-friction report outputs because they can feed both quick inspection and paper/report workflows.
- Native panorama comparison should be optional and convention-based: if a reference panorama is present in a known location, the evaluation workflow should attach side-by-side artifacts and simple numeric diffs.

## Risks to Watch

- Reference panoramas may not match the stitched panorama dimensions exactly, so comparison metrics need a documented normalization step.
- Dataset-level summaries should separate “no reference provided” from “reference provided but poor match,” or the output becomes misleading.

