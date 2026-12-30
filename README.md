# PLE Agent Harness — `xxk-engineer-opus`

Submission for **Google – Agent Harness on Physical-Engineering's Last Exam** (Kaggle competition 178013).

This repository contains the harness source adapted from the official `pi-opus` sample, the `artifacts/` exported on the public dev set, and the writeup materials (architecture diagram, score-vs-cost plot, and baseline failure analysis).

## Harness

- **Base:** official `google-research/ple` `sample_submissions/pi-opus` (headless Pi coding agent, `taskbridge` relay tools, MCP proxy, serve protocol).
- **Entry point:** `serve.py` → `taskbridge.run(harness.solve)`.
- **Model interface:** `google-cloud/claude-opus-5-5` through the evaluator-configured protocol (`submission.yaml`).
- **`harness.py` changes:**
  1. `THINKING = "medium"` and a stricter appended system prompt requiring a complete first deliverable within the first eight tool calls, then in-place iteration.
  2. `finalize_archive(session)` runs after Pi exits: when the instruction asks for `output/submission.zip`, it merges non-empty loose files under `output/` into `submission.zip` (preserving existing zip entries) so partial deliverables are gradeable.
- The local WSL2 development gateway and rate-limit workarounds are not part of this repository/submission.

## Dev runs

- **Baseline `full1`:** 15 of 29 dev tasks attempted; 12 graded, all reward 0.0; 14 tasks failed environment builds (12 missing `tools/uv.lock`, 2 LibreOffice apt failures); 4.78M total model tokens. Artifacts exported from `full1`.
- **Recovery `v6` (3 tasks, with repaired task snapshot `/root/ple_tasks_fixed`):**
  - `cooling-water-flush-plan` — **0.033333** (`ok`, 515 s, 324,909 in / 5,524 out tokens)
  - `heat-rejection-life-cycle-cost` — **0.092857** (`ok`, 1,647 s, 1,034,919 in / 39,809 out tokens)
  - `data-hall-mep-routing` — **0.0** (`ok`, `ERR_VALIDATE`: 12 EXPRESS schema violations, 1,628 s, 1,394,795 in / 52,929 out tokens)
- Exported `artifacts/`: baseline records remain in `manifest.json`; `cooling-water-flush-plan/files/` and `heat-rejection-life-cycle-cost/files/` contain the new deliverables.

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
uv run python -m kit artifacts /root/ple-entry --from /root/ple-runs/v6-heat
```

`kit check` on the working tree passed build, model, listen, smoke, and mcp stages; the artifacts stage is a warning because only a subset of the 29 dev tasks produced task folders. No API keys or tokens are stored in this repository.