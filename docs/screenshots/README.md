# Provenance screenshots

Provenance record for the study. Each file is named `NN_<phase>_<date>.png` so
the sequence is readable without opening them. Numbering is capture order.

Everything captured so far is Phase 0. **No run has executed at any point shown
in these images**, and there is no screenshot of an executing run in this
directory yet. Read the numbering as a record of what has happened, not as a
plan that has been carried out.

| File | Phase | What it shows |
| --- | --- | --- |
| 01_preregistration_start_2026-08-09.png | Phase 0 | Claude Code v2.1.226, Opus 5 (1M context), reading CLAUDE.md and RUNBOOK.md before any run is created |
| 02_preregistration_drafted_2026-08-09.png | Phase 0 | The no effect thresholds and the analysis decisions being written into `paper/preregistration.md`, before any run exists |
| 03_preregistration_committed_2026-08-09.png | Phase 0 | The preregistration committed as `3fbaf07`, with the model, access route, sampling settings and per task tolerances summarised |
| 04_amendment_requested_2026-08-09.png | Phase 0 | The request for the two amendments arriving: adaptive thinking as a compute confound, and a bootstrap interval on the arm level WRS difference |
| 05_bootstrap_section_added_2026-08-09.png | Phase 0 | The bootstrap procedure being written in: five tasks as the resampling unit, 10000 resamples, seed 20260809, and the reading rule fixed in advance |
| 06_amendment_log_written_2026-08-09.png | Phase 0 | Both amendments entered in the amendment log, with the note that they were made before any run executed |

Add later, in this order:

- 07 dry run of T1, both arms
- 08 `init --runs 10` output
- 09 one batch executing with isolated subagents
- 10 `status` at the halfway point
- 11 `validate` passing on all 100 results
- 12 `score` output with arm level numbers
- 13 the three figures
- 14 the tagged release and Zenodo DOI

These screenshots are evidence of the execution conditions, which reviewers
will ask about. They are not a substitute for the preregistration or the
committed run directories.
