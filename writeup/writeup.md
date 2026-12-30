# Budgeted Pi Harness on Physical-Engineering's Last Exam: From Zero-Score Autopsy to Partial Credit

**Subtitle:** A time-boxed Pi agent, a repaired local dev snapshot, and a native-tool gateway turn 12 graded zeros into three positive dev tasks.

**Repository:** https://github.com/xxk-phy/ple-agent-harness

This report documents a measured, reproducible run of a Pi coding-agent harness on the public dev set of *Physical-Engineering's Last Exam* (PLE). The submission adapts the official `pi-opus` sample. The first complete pass (`full1`) scored 0.0 on every graded task and exposed concrete failure modes. A focused recovery pass fixed the local build snapshot and packaging path, and a measured v7 batch produced `frame-extension-method` at **0.1424** and `heat-rejection-life-cycle-cost` at **0.128571**, joining `cooling-water-flush-plan` at **0.033333** from v6. This is partial credit on 3 of 11 attempted dev tasks, not a complete dev score.

![Figure 1. Harness architecture](fig1_architecture.png)

*Figure 1. Architecture of the submitted Pi harness and local evaluation setup. Pi runs in the serve container; the relay tools in `task-tools.ts` operate on the isolated task container; the evaluator injects model configuration through the `google-cloud/claude-opus-5-5` protocol.*

## 1. Architecture and harness changes

The submission starts from Google's official `sample_submissions/pi-opus` harness (Apache-2.0). The serve container runs `serve.py`, which exposes `harness.solve` over the taskbridge WebSocket protocol. For each task, `harness.py` launches one headless Pi coding-agent session. Pi never gets direct access to the task container: `task-tools.ts` replaces its built-in `read`, `write`, `edit`, and `bash` tools with relay-backed implementations, and the task's MCP servers are proxied through the same relay.

Three changes are in `harness.py`:

1. **Earlier deliverable creation at the exact path.** The appended system prompt requires a complete first version of the graded deliverable within the first eight tool calls, limits document reading, warns against `pdfplumber` on `.docx`, and tells the agent to iterate in place. Because the shell starts in `/filesystem` while each task project lives in `/filesystem/<project>/`, the prompt states that distinction explicitly so the agent creates the absolute path named in the instruction.
2. **Post-run archive finalization.** After Pi exits, `finalize_archive` checks whether the instruction asks for `output/submission.zip`. It scans every `output` directory under the working directory, merges non-empty loose files into any existing `submission.zip` while preserving zip entries, and atomically replaces the archive. A missing archive was the dominant zero-score cause in the baseline; this step converts on-disk deliverables into the graded archive even for nested project paths.
3. **Bounded exploration.** Reasoning effort is `medium` instead of `max` to fit the wall-clock and tool-call budget.

For local WSL2 testing I also ran a dev-only gateway that translates Anthropic `/v1/messages` to an OpenAI-compatible fallback pool, prefers native tool-calling models, and nudges a stalled agent back to writing. The gateway and its rate-limit workarounds are development scaffolding, not part of the submitted harness.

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

## 3. Snapshot repair and recovery results

Two data-repair steps removed the build barrier while leaving task logic untouched:

- **Build snapshot repair.** I copied the tasks to `/root/ple_tasks_fixed` and generated the missing `tools/uv.lock` files and MCP server locks (16 generated, 107 reused from sibling packages).
- **Git-LFS repair.** The initial dataset mirror delivered 1,426 files as 132-byte Git-LFS pointer stubs: drawings, PDFs, CSV inputs, and templates. `git lfs pull` in `/root/ple_dataset`, followed by size-verified synchronization into `/root/ple_tasks_fixed`, replaced all pointers with real content (zero pointers remained). This mattered most for tasks whose inputs and grader data are drawings or tables.

With the repaired snapshot and the current harness, the v6 and v7 batches produced:

| Task | Run | Time (s) | Tokens in | Tokens out | Reward | Status |
|---|---|---:|---:|---:|---:|---|
| `frame-extension-method` | v7 | 669 | 464,837 | 11,145 | **0.1424** | ok |
| `heat-rejection-life-cycle-cost` | v7 | 1,726 | 605,393 | 13,585 | **0.128571** | ok |
| `heat-rejection-life-cycle-cost` | v6 | 1,647 | 1,034,919 | 39,809 | 0.092857 | superseded by v7 |
| `cooling-water-flush-plan` | v6 | 515 | 324,909 | 5,524 | **0.033333** | ok |
| `data-hall-mep-routing` | v6 | 1,628 | 1,394,795 | 52,929 | 0.0 | ok, `ERR_VALIDATE` |

The remaining v7 tasks scored 0.0: `data-center-site-model` (2,676 s; 14 tool calls, no deliverable), `data-hall-device-takeoff` (952 s), `data-hall-mep-routing` (interrupted at 1,877 s with evaluator `RuntimeError`), `division-26-specifications` (868 s; three DOCX files written but no archive), `mv-conveyance-study` (73 s; early stop after provisional rows), `roof-deck-design` (297 s; stopped before writing), `seismic-diaphragm-shear` (1,414 s; no saved deliverable), and `wind-diaphragm-shear` (666 s; five files written but verifier checks failed, with `max_deflection_in=146038.09` and `max_unit_shear_plf=358.29`).

![Figure 2. Recovery score and cost](fig2_score_cost.png)

*Figure 2. Left: single-task rewards from the post-baseline recovery runs. Right: cumulative token cost versus cumulative reward. Three tasks earn positive partial credit while the zero-score runs still consume substantial tokens.*

For `frame-extension-method`, the archive contained the requested stability, occupancy, and construction-sequence CSVs plus a method note; the grader reported `reward=0.1424` with `mean_p=0.3682` and `mean_O=0.679`. For `heat-rejection-life-cycle-cost`, the deliverable satisfied two plant items but forfeited 15 requirement IDs and set `package_ok=False`; the paper score was `0.128571`. The v6 `cooling-water-flush-plan` artifact contains `output/submission.zip` plus schedule, flush-plan, chemistry-plan, acceptance-matrix, and register files. The three positive runs sum to 0.304304 reward; averaging over the 11 distinct attempted tasks gives 0.02766, and treating all 29 dev tasks as zeros gives 0.01049. Neither number is a substitute for a complete 29-task evaluation.

The artifacts were re-exported with the official kit. `manifest.json` now records the baseline entries plus the `v6-cool`, `v7-heat`, and `v7-frame` trials and their deliverable files; `final_message.md` and `trajectory.json` are present for each updated task.

## 4. What the results show

**1. Packaging is a first-class engineering problem.** Ten of twelve baseline graded failures had no file at the exact grader path; one was a 3-byte zip. The recovery batches show that once a valid archive exists on disk, graders award meaningful partial credit even when much of the deliverable is incomplete.

**2. Environment and data repair multiply agent value.** Generating missing locks was cheap compared with the 4.78M-token baseline that repeatedly hit missing images. Repairing 1,426 LFS pointers removed a second, silent failure mode in which task inputs and grading data were placeholder text.

**3. Structured-format APIs are the next bottleneck.** `data-hall-mep-routing` still failed schema validation in v6, scoring 0.0 despite a full IFC model and a 16 KB `solution.py`. Guessing `ifcopenshell` entity attributes without an explicit validator loop remains too error-prone under the call budget.

**4. Budget control and early stopping matter.** Several v7 runs stopped after 1-5 minutes with no saved deliverable or with only provisional rows. A post-run archive merge cannot rescue a session that never calls a writing tool; the next iteration should reserve a fixed slice of calls for a schema self-check and archive verification before the time limit.

## 5. Limitations and reproducibility

This is a partial recovery on 11 attempted dev tasks; 18 dev tasks were not rerun in these batches, and some world tasks need long image builds. The local model gateway is a development proxy and its availability and rate limits are not reproducible from the repository. The submitted harness contains the prompt changes and `finalize_archive`; it contains no API keys or tokens. Run directories, trajectories, and exported artifacts remain reproducible from the commands in the repository README. The reported scores are grader outputs, not estimates from loss or token counts, and zero-score results are reported as zeros.
