# PLE Agent Harness — `xxk-engineer-opus`

Submission for **Google – Agent Harness on Physical-Engineering's Last Exam** (Kaggle competition 178013).

This repository contains the harness source from the official `pi-opus` sample, the `artifacts/` produced on the public dev set, and the writeup materials (architecture diagram, score-vs-cost plot, and failure analysis).

## Harness

- **Base:** official `google-research/ple` `sample_submissions/pi-opus` (headless Pi coding agent, `taskbridge` relay tools, MCP proxy, serve protocol).
- **Entry point:** `serve.py` → `taskbridge.run(harness.solve)`.
- **Model interface:** `google-cloud/claude-opus-5-5` through the judge/model proxy protocol configured by the evaluator (`submission.yaml`).
- **Local change:** `harness.py` adds an explicit time-boxing instruction to the system prompt (commit `e0ca432`, "Time-box exploration and write deliverables early in harness prompt").

During local development on WSL2, model requests were served by a local Anthropic-compatible gateway that mapped `claude-opus-5-5` onto a fallback pool of free/low-cost models behind FreeLLMAPI, with a text-tool shim for providers without native function calling, sliding-window context trimming, and a hard cumulative tool-call budget. That gateway is external local infrastructure and is **not** part of the submitted entry; the committed harness speaks the official protocol and calls the configured model endpoint directly.

## Dev run

- Run directory: `/root/ple-runs/full1` (WSL2, Docker, official `kit` and `eval/run.py`).
- 15 of 29 public dev tasks were attempted; 12 reached a grader and all returned reward 0.0.
- 14 tasks never ran because their environment image builds failed (12 missing `tools/uv.lock`, 2 LibreOffice apt failures); see the writeup for the exact split.
- Exported `artifacts/`: 2 usable tasks (`data-hall-mep-routing`, `eor-review-corrections`), 10 empty, 17 missing.

## Repository layout

- `submission.yaml`, `serve.py`, `harness.py`, `task-tools.ts`, `pi_settings.json`, `requirements.txt`, `package.json`, `package-lock.json`, `LICENSE` — harness files.
- `artifacts/` — official `kit artifacts` export from the `full1` run (manifest.json records harness digests and per-task blob IDs).
- `writeup/writeup.md` — report text (also submitted on Kaggle).
- `writeup/fig1_architecture.png`, `writeup/fig2_score_cost.png`, `writeup/fig3_failure_analysis.png` — report figures.

## Reproduce

```bash
cd /root/ple
export PATH=/usr/local/bin:/root/.local/bin:$PATH
uv run python -m kit check /root/ple-entry --env-file /root/ple.env
uv run python -m kit artifacts /root/ple-entry --from /root/ple-runs/full1
```

`kit check` on the working tree passed build, model, listen, smoke, and mcp stages; the artifacts stage is a warning because only 15/29 tasks produced usable or empty task folders. No API keys or tokens are stored in this repository.