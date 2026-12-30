# Budgeted Pi Harness on Physical-Engineering's Last Exam: From Zero-Score Autopsy to Partial Credit

**Subtitle:** A time-boxed Pi agent, a repaired local dev snapshot, and a native-tool gateway turn two 0.0 dev tasks into graded partial credit.

**Repository:** https://github.com/xxk-phy/ple-agent-harness

This report documents a measured, reproducible run of a Pi coding-agent harness on the public dev set of *Physical-Engineering's Last Exam* (PLE). The submission adapts the official `pi-opus` sample. The first complete pass (`full1`) scored 0.0 on every graded task and exposed concrete failure modes. A focused recovery pass (`v6`) fixes the local build snapshot and packaging path and records the first non-zero results: `cooling-water-flush-plan` at **0.033333** and `heat-rejection-life-cycle-cost` at **0.092857**. This is a partial-credit recovery on 3 of 29 dev tasks, not a complete dev score.

![Figure 1. Harness architecture](fig1_architecture.png)

*Figure 1. Architecture of the submitted Pi harness and local evaluation setup. Pi runs in the serve container; the relay tools in `task-tools.ts` operate on the isolated task container; the evaluator injects model configuration through the `google-cloud/claude-opus-5-5` protocol.*

## 1. Architecture and changes

The submission starts from Google's official `sample_submissions/pi-opus` harness (Apache-2.0). The serve container runs `serve.py`, which exposes `harness.solve` over the taskbridge WebSocket protocol. For each task, `harness.py` launches one headless Pi coding-agent session. Pi never gets direct access to the task container: `task-tools.ts` replaces its built-in `read`, `write`, `edit`, and `bash` tools with relay-backed implementations, and the task's MCP servers are proxied through the same relay.

Three changes are in `harness.py`:

1. **Earlier deliverable creation.** The appended system prompt requires a complete first version of the graded deliverable within the first eight tool calls, limits document reading, warns against `pdfplumber` on `.docx`, and tells the agent to iterate in place. Reasoning effort is set to `medium` instead of `max` to fit the wall-clock budget.
2. **Post-run archive finalization.** After Pi exits, `finalize_archive` checks whether the instruction asks for `output/submission.zip`. If so, it merges any non-empty loose files under `output/` into `submission.zip` while preserving existing zip entries. A missing archive was the dominant zero-score cause in the baseline; this step converts on-disk deliverables into the graded archive.
3. **Local dev-only gateway.** For local WSL2 testing I translated Anthropic `/v1/messages` to an OpenAI-compatible fallback pool. The gateway prefers native tool-calling Claude routes and uses a text-tool shim only as fallback. The gateway and its rate-limit workarounds are development scaffolding, not part of the submitted harness.

## 2. Baseline: the full1 zero-score run

The official kit and `eval/run.py` were run against all 29 public dev tasks with three concurrent trials from `/root/ple-runs/full1`. Coverage was limited by environment builds: 14 of 29 dev tasks never ran. Twelve Dockerfiles failed because the downloaded snapshot lacked `tools/uv.lock` (`COPY tools/uv.lock /app/tools/` fails in BuildKit); two more (`fire-test-validation-memo`, `landscape-sheet-revision`) failed during LibreOffice `apt-get` installation.

Of the 15 attempted trials, 12 reached a grader and all returned reward 0.0; three never produced a reward. Across recorded usage the harness consumed 4,719,381 input tokens and 62,810 output tokens (4.78M total). Per-trial wall-clock durations ranged from 121 s to 1,548 s; the run spanned about 64 minutes. The failures were:

| Outcome | Count | Representative detail |
|---|---:|---|
| `ERR_NO_SUBMISSION` | 10 | No deliverable file under the grader's exact path |
| `ERR_EXEC` | 1 | `data-hall-mep-routing` wrote a 2,161-byte `solution.py` that crashed on `ifcopenshell.createIfcSIUnit` |
| Unreadable/empty archive | 1 | `eor-review-corrections` collected a 3-byte zip containing only `PK\n` |
| Stalled / no reward | 1 | `data-center-site-model` ran without a deliverable and its grader dependency install failed |
| Build exception / cancelled | 2 | `frame-extension-method`, `lv-cable-sizing` stopped before running |

![Figure 3. Baseline failure analysis](fig3_failure_analysis.png)

*Figure 3. Baseline (`full1`) failure taxonomy from 15 attempted trials and coverage of the 29-task dev set.*

The exported baseline artifacts confirm the pattern: only `data-hall-mep-routing` (a crashing `solution.py`) and `eor-review-corrections` (a 3-byte invalid zip) had any file under a grader path; ten task folders contained only final messages and empty trajectories.

## 3. Recovery pass (v6): fixes and measured results

Three engineering fixes targeted the baseline failures while keeping the original task directories untouched:

- **Build snapshot repair.** I copied the tasks to `/root/ple_tasks_fixed` and generated the missing `tools/uv.lock` files and MCP server locks (16 generated, 107 reused from sibling packages). This unlocked the twelve world-model tasks without modifying the original dataset.
- **Native-tool model path.** Local requests now prefer Claude native-tool models; the text-tool shim is fallback only. This removed the deterministic read-file loops and malformed tool calls seen with `free-ai` in the baseline.
- **Harness changes above.** The `medium` thinking level, strict early-deliverable prompt, and post-run `finalize_archive` mean an agent that writes loose files under `output/` still finishes with a gradeable `output/submission.zip`.

The recovery batch ran three tasks sequentially with the same command and fixed snapshot:

| Task | Time (s) | Tokens in | Tokens out | Reward | Status |
|---|---:|---:|---:|---:|---|
| `cooling-water-flush-plan` | 515 | 324,909 | 5,524 | **0.033333** | ok |
| `heat-rejection-life-cycle-cost` | 1,647 | 1,034,919 | 39,809 | **0.092857** | ok |
| `data-hall-mep-routing` | 1,628 | 1,394,795 | 52,929 | 0.0 | ok, `ERR_VALIDATE` |

![Figure 2. Recovery score and cost](fig2_score_cost.png)

*Figure 2. Left: single-task rewards from the recovery batch; two of three tasks earn partial credit whereas all 12 baseline graded trials scored 0.0. Right: cumulative token cost versus cumulative reward across the three recovery runs.*

The two positive results come from gradeable deliverables rather than empty folders. For `cooling-water-flush-plan`, the exported artifact contains `output/submission.zip` plus CSV/JSON/Markdown deliverables (schedule, flush plan, chemistry plan, acceptance matrix, constraint register). For `heat-rejection-life-cycle-cost`, the agent wrote three DXF cooling-tower schedules; `finalize_archive` merged them into `output/submission.zip`. The heat verifier reported `reward=0.092857`, `paper_score.reward=0.092857`, with 15 forfeited requirement IDs and two plant items scored, so the partial credit reflects only the subset of checks the deliverable satisfies. The third task, `data-hall-mep-routing`, generated an IFC file and a 16 KB `solution.py`, but failed schema validation with 12 EXPRESS violations (`ERR_VALIDATE`), scoring 0.0 despite running for 27 minutes. These three runs sum to 0.12619 reward; the mean over only these three tasks is 0.04206, and treating the other 26 as zeros gives 0.00435 over the full public dev set. Neither number is a substitute for a full 29-task run.

The artifacts were re-exported with the official kit. The manifest now records the `v6-cool` and `v6-heat` trials and their deliverable files alongside the baseline entries; `final_message.md` and `trajectory.json` are present for each updated task.

## 4. What the results show

**1. Packaging is a first-class engineering problem.** Ten of twelve baseline graded failures had no file at the exact grader path; one was a 3-byte zip. The recovery batch shows that once a valid archive exists on disk, the graders award meaningful partial credit—even when much of the deliverable is incomplete (two plant items scored for heat; 15 requirement IDs forfeited).

**2. Environment repair multiplies agent value.** Generating missing locks was cheap compared with the 4.78M-token baseline that repeatedly hit missing images. Twelve world-model tasks could not even start before the repair.

**3. Structured-format APIs are the next bottleneck.** `data-hall-mep-routing` is not a missing-file failure anymore: the agent produced a full IFC model but violated EXPRESS schema constraints. Guessing `ifcopenshell` entity attributes without a validator loop is still too error-prone under the call budget.

**4. Partial-credit behavior is uneven.** The heat task cost 1.07M tokens for 0.092857; the cooling task cost 0.33M tokens for 0.033333; the MEP task cost 1.45M tokens for 0.0. The next iteration should stop early on invalid structured output and reserve calls for a schema self-check rather than re-reading input documents.

## 5. Limitations and reproducibility

This is a three-task recovery batch on the public dev set; 26 dev tasks were not rerun, 12 world tasks need long image builds, and two LibreOffice tasks remain unresolved. The local model gateway is a development proxy and its availability/rate limits are not reproducible from the repository. The submitted harness contains the prompt changes and `finalize_archive`; it contains no API keys or tokens. The baseline and recovery run directories, trajectories, and exported artifacts remain reproducible from the commands in the repository README. The reported scores are grader outputs, not estimates from loss or token counts, and zero-score results are reported as zeros.