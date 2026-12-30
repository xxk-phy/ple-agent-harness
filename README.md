# PLE Agent Harness — `xxk-engineer-opus`

Submission for **Google – Agent Harness on Physical-Engineering's Last Exam** (Kaggle competition 178013).

This repository contains the harness source adapted from the official `pi-opus` sample, the `artifacts/` exported on the public dev set, and the writeup materials (architecture diagram, score-vs-cost plot, and baseline failure analysis).

## Harness

- **Base:** official `google-research/ple` `sample_submissions/pi-opus` (headless Pi coding agent, `taskbridge` relay tools, MCP proxy, serve protocol).
- **Entry point:** `serve.py` → `taskbridge.run(harness.solve)`.
- **Model interface:** `google-cloud/claude-opus-5-5` through the evaluator-configured protocol (`submission.yaml`).
- **`harness.py` changes:**
  1. `THINKING = "medium"` and an appended system prompt that requires a complete first version of the graded deliverable within the first eight tool calls, then in-place iteration. The prompt spells out that the shell starts in `/filesystem` while the task project is `/filesystem/<project>/`, so the agent creates the exact absolute path named in the instruction.
  2. `finalize_archive(session)` runs after Pi exits: it scans every `output` directory under the working directory (skipping `node_modules`, `.git`, and `__pycache__`), merges non-empty loose files into any existing `submission.zip` while preserving its entries, and atomically replaces the archive. A missing or empty archive was the dominant zero-score failure in the baseline.
- The local WSL2 development gateway and rate-limit workarounds are not part of this repository/submission.

## Dev runs

- **Baseline `full1`:** 15 of 29 dev tasks attempted; 12 graded, all reward 0.0; 14 tasks failed environment builds (12 missing `tools/uv.lock`, 2 LibreOffice apt failures); 4.78M total model tokens. Artifacts exported from `full1`.
- **Repaired dev snapshot:** In `/root/ple_tasks_fixed`, `git lfs pull` replaced 1,426 Git-LFS pointer files (drawings, PDFs, CSV inputs, templates) with real content, 16 missing `tools/uv.lock` files were generated and 107 reused from sibling packages. This unlocked the world-model tasks without touching the original dataset.
- **v6 recovery batch (3 tasks):** `cooling-water-flush-plan` **0.033333** (ok, 515 s, 324,909 in / 5,524 out); `heat-rejection-life-cycle-cost` 0.092857 (superseded below); `data-hall-mep-routing` 0.0 `ERR_VALIDATE`.
- **v7 batch (10 tasks with the current harness and repaired snapshot):**
  - `frame-extension-method` — **0.1424** (ok, 669 s, 464,837 in / 11,145 out)
  - `heat-rejection-life-cycle-cost` — **0.128571** (ok, 1,726 s, 605,393 in / 13,585 out)
  - Eight tasks scored 0.0: `data-center-site-model` (2,676 s, stalled after 14 tool calls), `data-hall-device-takeoff` (952 s), `data-hall-mep-routing` (interrupted at 1,877 s with evaluator `RuntimeError`), `division-26-specifications` (868 s, wrote DOCX files but no archive), `mv-conveyance-study` (73 s, early stop), `roof-deck-design` (297 s, early stop), `seismic-diaphragm-shear` (1,414 s, no saved deliverable), `wind-diaphragm-shear` (666 s, five files written but verifier checks failed).
- **Exported `artifacts/`:** baseline records remain in `manifest.json`; folders exist for `cooling-water-flush-plan` (v6), `heat-rejection-life-cycle-cost` (v7), and `frame-extension-method` (v7), with `output/submission.zip` snapshots, trajectories, and final messages.

## Repository layout

- `submission.yaml`, `serve.py`, `harness.py`, `task-tools.ts`, `pi_settings.json`, `requirements.txt`, `package.json`, `package-lock.json`, `LICENSE` — harness files.
- `artifacts/` — official `kit artifacts` export (`manifest.json` records harness digests and per-task blob IDs; `files/` holds deliverable snapshots).
- `writeup/writeup.md` — report text (also submitted on Kaggle).
- `writeup/fig1_architecture.png`, `writeup/fig2_score_cost.png`, `writeup/fig3_failure_analysis.png` — report figures.

## Reproduce

```bash
cd /root/ple
export PATH=/usr/local/bin:/root/.local/bin:$PATH
uv run python -m kit check /root/ple-entry --env-file /root/ple.env
uv run python -m kit artifacts /root/ple-entry --from /root/ple-runs/full1
uv run python -m kit artifacts /root/ple-entry --from /root/ple-runs/v6-cool
uv run python -m kit artifacts /root/ple-entry --from /root/ple-runs/v7-heat-rejection-life-cycle-cost
uv run python -m kit artifacts /root/ple-entry --from /root/ple-runs/v7-frame-extension-method
```

`kit check` was run against the working tree; the artifacts stage is a warning because only a subset of the 29 dev tasks produced task folders. No API keys or tokens are stored in this repository.
