# Budgeted Pi Harness on Physical-Engineering's Last Exam: Architecture, Cost Curve, and a Zero-Score Autopsy

**Subtitle:** What happens when a 10-tool-call budget, free-tier fallback models, and a partial Docker build meet 29 real engineering tasks.

**Repository:** https://github.com/xxk-phy/ple-agent-harness

This report documents a complete, honest run of an agent harness on the public dev set of *Physical-Engineering's Last Exam* (PLE). The submitted entry is an adaptation of the official Pi coding-agent sample. On the 15 tasks that could be built and attempted, **all 12 graded trials scored reward 0.0**. I describe the architecture, the measured score-vs-cost behavior, and the failure taxonomy rather than presenting a score that did not happen. The commit referenced by the Kaggle Writeup contains the harness, the exported `artifacts/`, and the three figures in this report.

![Figure 1. Harness architecture](fig1_architecture.png)

*Figure 1. Architecture of the submitted Pi harness and the local evaluation setup. Pi runs in the serve container; the relay tools in `task-tools.ts` operate on the isolated task container; the evaluator injects model configuration through the `google-cloud/claude-opus-5-5` protocol.*

## 1. Architecture

The submission starts from Google's official `sample_submissions/pi-opus` harness (Apache-2.0). The serve container runs `serve.py`, which exposes `harness.solve` over the taskbridge WebSocket protocol. For each task, `harness.py` launches one headless Pi coding-agent session.

Pi is not given direct access to the task container. Instead, `task-tools.ts` replaces its built-in `read`, `write`, `edit`, and `bash` tools with relay-backed implementations that operate on the task container through `taskbridge.Relay`; the task's MCP servers are proxied through the same relay. A per-task `models.json` is generated from environment variables and points Pi at the provider protocol expected by the evaluator. Pi handles the agent loop, tool execution, retries, and conversation compaction, and returns its final response as the task's `final_message.md`.

The only change to the upstream harness is in `harness.py` (commit `e0ca432`): the appended system prompt tells the agent to time-box exploration and write the requested deliverable early instead of reading all input files first. Everything else in the harness is the official sample.

For local development I could not use the Google-sponsored model endpoint directly. Windows-side FreeLLMAPI exposed an OpenAI-style fallback pool, and a local WSL2 Anthropic-compatible gateway translated each `/v1/messages` request to that pool. The gateway added: (a) a text-tool shim for models without native function calling, asking them to emit JSON or loose pseudo-syntax tool calls and parsing the reply; (b) a sliding-window context trimmer to avoid 32k-context 413 errors; (c) retry and model-fallback loops; and (d) a cumulative per-session tool-call budget that forced `end_turn` once a session had used ten model calls. This gateway is **external infrastructure and is not part of the submitted entry**; the committed harness speaks the official model protocol and can call the sponsor endpoint directly.

Docker on WSL2 was given a local apt proxy and a thin `docker` wrapper that injected proxy build arguments. The official `kit check` later passed the build, model, listen, smoke, and MCP stages on the committed harness.

## 2. Experimental setup and coverage

The official kit and `eval/run.py` were run against all 29 public dev tasks with three concurrent trials, using `--tasks-dir /root/ple_dataset/tasks` (ModelScope snapshot of the PLE dataset) and `/root/ple.env`. The run directory was `/root/ple-runs/full1`.

Coverage was limited by environment builds: 14 of 29 dev tasks never ran. Twelve Dockerfiles failed because the snapshot's `tools/uv.lock` file is absent (`COPY tools/uv.lock /app/tools/` fails in BuildKit); two more (`fire-test-validation-memo`, `landscape-sheet-revision`) failed during `apt-get install libreoffice-*` with exit code 100. Of the remaining 15 tasks, one (`frame-extension-method`) hit a Docker Compose build exception because `apt-get install git` stalled before the apt-proxy Host-header fix; one (`data-center-site-model`) stalled for 20 minutes and was stopped, and its grader additionally failed to install dependencies; one (`lv-cable-sizing`) was cancelled after its image build exceeded seven minutes. The final exported `artifacts/` therefore contains 2 usable task folders, 10 empty task folders, and 17 missing task folders.

## 3. Results: score vs. cost

![Figure 2. Score vs cost](fig2_score_cost.png)

*Figure 2. Score-versus-cost view. Left: every graded trial has reward 0.0 regardless of wall-clock time. Right: cumulative model tokens climb to 4.78M while the running mean reward stays at zero.*

Across the trials with recorded usage, the harness consumed **4,719,381 input tokens and 62,810 output tokens** (4.78M total). Per-trial wall-clock durations ranged from 121 s (`cooling-water-flush-plan`) to 1,548 s (`eor-review-corrections`); the cumulative run spanned about 64 minutes before it was interrupted to export results. All 12 graded trials returned **reward 0.0**:

| Outcome | Count | Representative detail |
|---|---:|---|
| `ERR_NO_SUBMISSION` | 10 | No deliverable file was written or modified under the grader's paths |
| `ERR_EXEC` | 1 | `data-hall-mep-routing` produced a 2,161-byte `solution.py`, but `ifcopenshell.createIfcSIUnit` was called with wrong arguments and the grader could not execute it |
| Unreadable/empty archive | 1 | `eor-review-corrections` collected a 3-byte `submission.zip` containing only `PK\n`; the judge ran and scored it 0 |
| Stalled agent / no reward | 1 | `data-center-site-model` ran 20+ minutes without a deliverable and was terminated; grader dependency install also failed (`No reward file found`) |
| Environment build exception | 1 | `frame-extension-method` failed in `docker compose` during `apt-get install git` |
| Cancelled mid-build | 1 | `lv-cable-sizing` was stopped after 7+ minutes of image build |

The exported artifacts confirm this: only `data-hall-mep-routing` (the 2,161-byte but crashing `solution.py`) and `eor-review-corrections` (the 3-byte invalid zip) are "usable" in the exporter's sense of having at least one file under the grader's deliverable path. Ten task folders contain only `final_message.md` and `trajectory.json`; their `final_message.md` is the forced stop string "Tool budget reached. Stopping now with the files written so far."

## 4. Failure analysis

![Figure 3. Dev failure analysis](fig3_failure_analysis.png)

*Figure 3. Left: taxonomy of the 15 attempted trials. Right: coverage of the 29-task public dev set.*

**1. The tool-call budget cut off packaging (10/15).** The dominant failure is not a wrong engineering calculation; it is a missing file. On multi-step tasks the agent spent its first calls unzipping an archive, reading contract text, or listing a directory, and hit the proxy's ten-call cumulative budget before writing `output/submission.zip`. Because the budget forced an `end_turn` with a canned sentence, the final message also carried no answer content. The budget was originally counted from the raw `tool_result` blocks in each request, but Pi compacts its conversation history; after compaction the raw count dropped, so I changed the proxy to a cumulative per-session counter. That stabilized the stop behavior at the cost of making it more aggressive on long tasks. The harness prompt already asked the agent to time-box exploration, but it did not reserve the final turns for writing and validating the deliverable.

**2. Free-tier model degradation and the text-tool shim.** The fallback pool mixed `free-ai`, Nemotron, StepFun, OpenRouter/Kilo free routes, and Sage. Many routes lacked native tool calling, so the shim serialized tool schemas into the system prompt and hoped the model would answer with JSON. It often did not: the parser had to rescue loose forms such as `write path=... content='...'`, and one such rescue wrote the literal three bytes `PK\n` as a zip file. Providers also returned rate-limit and timeout errors frequently; requests were retried across eight models. The pool is text-only in practice, so diagram- and image-reading tasks had no viable input path. This is a local development constraint, but it explains much of the trajectory quality.

**3. Environment and grader gaps (16 tasks).** Fourteen tasks never started because of upstream build-context problems in the downloaded snapshot (12 missing `tools/uv.lock`, two LibreOffice apt failures). One attempted task (`frame-extension-method`) failed on a transient apt stall that was later fixed in the proxy. One (`data-center-site-model`) stalled for 20 minutes and also had a grader whose dependencies could not install. These are infrastructure failures, not evidence about the harness's ceiling on those tasks.

**4. Positive signals.** `data-hall-mep-routing` did produce a structurally plausible IFC4 MEP-routing script in only a few model calls, showing that the relayed write tool can deliver real code. The error was a concrete API misuse (`createIfcSIUnit` signature), which is exactly the kind of mistake a native-tool model with a few verification turns could catch. The `eor-review-corrections` judge path also ran end-to-end through the evaluator, confirming the artifact pipeline worked even though the submitted archive was corrupt.

## 5. Lessons and next steps

1. **Use a native tool-calling, vision-capable model endpoint** rather than a text-tool shim; most observed loops and malformed writes disappear when tool calls and images are first-class.
2. **Budget by wall-clock time with a reserved write/verify phase**, not by a raw call cap. Keep at least the last 20% of the budget for writing the deliverable and checking its format (zip integrity, expected path, non-trivial size).
3. **Pre-build every task environment before launching trials and fail fast.** The 14 missing images should have blocked the run before any agent time was spent, and missing `uv.lock` files should be fixed or reported upstream.
4. **Add a deliverable lint step inside the harness** (assert archive opens, files exist, size > 0) so the 3-byte zip and ten `ERR_NO_SUBMISSION` outcomes become visible to the agent before it stops.
5. **Export and inspect artifacts incrementally**, as the official `kit artifacts` command supports; the 2-of-29 usable result is more informative than a single scalar score.

## 6. Reproducibility and limitations

The repository at https://github.com/xxk-phy/ple-agent-harness contains the harness source, `submission.yaml`, the exported `artifacts/` directory, `artifacts/manifest.json`, and the three figures. The final 40-character commit SHA is recorded in the Kaggle Writeup submission and points to the commit containing these files. `uv run python -m kit check` on the working tree passed every functional stage and emitted only the expected warning about partial dev coverage. No API keys or credentials are included in the repository.

This is a zero-score dev entry, and I have not presented it as anything else. Its value is a measured, reproducible account of how a budgeted Pi harness behaves under constrained local model serving and an incomplete task snapshot, and a concrete list of the failures that must be fixed before a serious Stage 2 submission.