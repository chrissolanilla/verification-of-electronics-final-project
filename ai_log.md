# AI assistance log — secure_gate

**Date:** 2026-12-10. **Assistant:** general-purpose frontier coding assistant, API coding interface. Entries below preserve the scope and evidence of each phase. Technical authorship, experiment execution and independent human review are distinct in CONTRIBUTIONS.md.

## 1. Task

The student selected Track C, constrained-random and formal strategies, and graduate Q1, with about one day for both projects. The requested Phase 1 included packet/template/spec review, compatibility checks, original smoke/released scoring, worked-example reconstruction with provenance, preserved evidence, an official-template plan, shared-regression and Q1 design, checklist, accurate attribution/handoff and logical commits, followed by a stop for review. The complete user prompt is preserved verbatim in `baseline/phase1_prompt.txt`.

During Phase 1, student-controlled instructions were under templates; they are now at root `AGENTS.md`. They were followed unchanged. Phase 1 did not recreate the environment, change supplied RTL/spec/pool, modify Project 1 or proceed to the improved suite/papers.

## 2. Before

No contemporaneous human pre-run predictions were supplied; none are reconstructed after the fact. The guide provides expected **reference** outcomes (smoke 7/7, guide-only 6/7, examples 1/2, clean proof PASS and negative P1/P2 failures), used as reproduction criteria rather than attributed as student predictions. Compatibility with the August source/tools remained to be tested.

Review criteria: current-packet precedence; unchanged protected sources; baseline isolated from future grading modules; preserved commands/hashes/seeds/logs/JUnit; real checker failures separated from infrastructure; no hidden results invented; richer bins and Q1 controls drafted before improved measurements.

## 3. After

Commands and full raw evidence are under `baseline/evidence/phase1_complete/`; `commands.json`, source manifest and generated SUMMARY establish the measured results. Original smoke 2/2 clean and 7/7 released; guide-only 6/7, full 7/7; instructor example pool 1/2; 8/8 baseline coverage by saved step-50 checkpoint; clean induction PASS; P1/P2 fail on both backdoors with decoded keys. Full clean make wall time 14.47 s. All scored finds have failing JUnit testcases rather than build/timeout failures.

| Issue discovered | Correction / boundary | Evidence |
|---|---|---|
| August harness omits November speed/tier/time fields | Kept harness unchanged; capture original JSON and raw JUnit/logs in sidecars, mark unavailable fields honestly | shared scorer source; PROVENANCE; saved JSON |
| First outer tool call used default 120 s and interrupted a multi-minute sequence | Retained partial `phase1/`; reran into fresh `phase1_complete/` with 600 s outer bound | partial commands vs complete commands; no interrupted mutation credited |
| Cocotb make returns 0 even when negative tests fail | Judge JUnit, not exit status | `guide_trojan.junit.xml`, `guide_trojan.log` |
| Expected formal counterexample returns rc=0 | Read SBY status and violated rule/trace, not rc | formal status/log/trace files |
| Audit initially expected waived lint output to be empty, matching older guide | Actual Verilator prints informational report; audit now requires no warnings/errors | waived lint logs; audit script |
| `sby --version` says unknown | Record that exact output and resolved executable/hash, not invented version | version log; `phase1_checks.json` |
| Coverage first-hit step not saved, only checkpoints | Report closure **by checkpoint 50**, not exact step 50 | saved curve CSV |
| Git whitespace checks flagged verbatim simulator trailing spaces | Added evidence-local attributes exempting only raw `.log` output; did not rewrite tool evidence | `baseline/evidence/.gitattributes` |

The assistant drafted the baseline scripts and planning/documents, transcribed instructor code, ran tools and corrected the audit's lint-output assumption. Student review of these new artifacts is pending. Inherited Python resolves to a pre-existing working virtualenv path; no packages were installed or upgraded and no files there were intentionally edited.

## 4. Takeaway

The baseline demonstrates coverage saturation and released-pool saturation with known blind spots, while formal exposes a simulation-surviving arbitrary trigger. This motivates independently counted stimulus classes, full contract checks, stronger counter/reset properties and a frozen Q1 budget comparison. It does not establish final verification closure or independent human validation. The next phase is gated on student plan review; identity, actual review contributions, course administration, external sources and hidden results remain unconfirmed.

## Disclosure

- Prompt archive records the user request verbatim; technical docs are engineering artifacts rather than a chat transcript.
- AI-assisted drafting, reconstruction, execution and audit corrections are disclosed here and in CONTRIBUTIONS.
- At the end of Phase 1, independent human execution was not yet confirmed. Later confirmations are recorded below, without attributing all implementation authorship to the student.
- Human attestations remain unchecked; later student review/corrections should be added with actual evidence.

## Phase 2 — approved implementation and validation

**Assistant:** OpenAI `gpt-6.1-sol`, OpenCode API coding interface, 2026-12-10. The exact development brief is retained in repository-root `phase2-prompt.md`, outside the submission directory and excluded from the ZIP. No full session transcript is packaged. The student explicitly confirmed Phase 1 review and approved the 90-bin model and graduate Q1 design. No human pre-run numerical prediction was supplied.

**Prediction / criteria before experiments:** the deterministic matrix should close the fixed 90 bins cheaply; shaped near-miss stimulus should exercise individual comparator bits; finite simulation need not hit an arbitrary trigger. Full-contract formal should expose backdoors while P3 independently holds because it follows actual grant. Require passing clean JUnit, genuine assertion failures for mutations, and measured local runtime below 30 seconds.

**Evidence:** `results/clean_v1` passes 4/4 in 17.01 seconds; directed 90/90, random 84/90. Released 7/7, original custom 8/9, arbitrary backdoor survivor. `formal_v2` proves the clean contract and independent P3 on both backdoors, with expected P1/P2 counterexamples. `lint_v1` has only the documented filename warnings. These experiments were executed by the assistant, not independently by the student.

**Decisions and corrections:** Python and cocotb-config already resolve to this project's own virtualenv; no environment installation was needed. Coverage uses explicit instance-owned counters and first-hit indices rather than the instructor's global singleton, preventing inter-test leakage and retaining per-bin evidence. PyVSC shapes distance/payload classes; a separate seeded Python RNG selects distinct mismatch positions uniformly. Prefix reset cadence depends on transaction index, never total budget. An initial SBY file incorrectly used multiple task-name prefixes; the retained `formal_v1/clean_bmc.log` records configuration failure, not a proof. Task tags corrected the syntax; all `formal_v2` verdicts are validated. Covers start from unconstrained count, so the shallow wrap witness is explicitly not a reset-to-wrap reachability claim. Saturation mutation detection remains conditional on the documented overflow interpretation.

**Scope boundary:** no main graduate sweep, final PDFs, hidden-score claims, automatic uploads or human attestations. Early packaging identifies missing final deliverables. Phase 2 source, measurements and documentation are AI-assisted under the student's approved design and detailed implementation direction.

## Phase 2.5 — human review corrections and readability

**Assistant:** OpenAI `gpt-6.1-sol`, OpenCode API coding interface, 2026-12-10. The student supplied actual manual review and independent execution results, retained in repository-root `phase2.5-prompt.md` outside the ZIP. CONTRIBUTIONS lists the reviewed files and checks. Manual results are under `results/manual_*`, source revision `830687a`; their fingerprints are recorded separately in `results/review/preservation.json`. These are student-performed checks, not assistant reruns relabeled as human validation.

**Prediction / acceptance criteria:** the requested readability pass must preserve every fixed-seed transaction, RNG call order, simulation delay/reset, all 90 coverage bins/four crosses and all observed verdicts. The student specified 90/90 directed/combined, 84/90 random, released 7/7 and custom 8/9. No new numerical prediction is attributed to the student.

**Corrections:** replaced nested class-selection expressions with if/elif/else, expanded pin reads, count updates, mismatch-mask construction and coverage union loops, and named intermediate values. Driver/monitor/scoreboard/environment responsibilities and key-based expected count remain separate. Ruff and Black were absent; formatting was performed manually without installing tools. Supplied RTL, smoke, shared infrastructure and baseline examples were not edited.

The earlier custom-only coverage choice did not retain the assignment's listed tool and the guide §5 instrumentation/export. The revised model uses official CoverPoint/CoverCross decorators for C1–C8 and X1–X4. Python bookkeeping retains convergence/first hits; every saved bin count is compared with the library. Fresh library namespaces isolate tests and repeated live instances; reset/traffic gating and reset-updated previous-key history are unchanged. Library-exported `coverage.yml` labels directed/random roots separately (90 bins each); combined JSON is the explicit union, never a 180-bin redefinition.

Historical manifests remain unchanged. `audit.py` validates historical sources at `1daded7`, or current files with `--current`; new audit output must use a fresh directory. Current auditing checks all captured source hashes and matches historical bins, first hits, curves and transactions. Mutation analysis now requires every failed testcase to correspond to a recognized DUT-behavior assertion location/message, excluding coverage/testbench assertions and infrastructure failures.

**Evidence:** `results/review/audit/` validates the reruns: clean 4/4 in 14.8862 s, directed/combined 90/90 at edge 354, random 84/90, released 7/7, custom 8/9 with the same arbitrary trigger survivor, all seven expected formal verdicts, six covers, and unchanged lint warnings/waivers. Probe reproduces all six prefixes, distribution and checksum `acfcc17c0db5ae6ec03e167589a5bdff9e4127a7599c3a74ee40cc4ca5888b68`. Directed-only and random-only checks also agree. `review_checks.py` confirms manual evidence agreement, independent coverage instances and byte-identical preserved evidence. No unexpected behavioral difference was observed; wall-clock variation is recorded rather than treated as stimulus change. Source commit: `6949fde`; rerun manifests record precommit HEAD plus exact source hashes.

**Boundary:** this revision's changes/reruns are AI-assisted and await subsequent student review. Refreshed early ZIP validation is recorded under `results/package_phase25/`. Human attestations, hidden results, Q1 freeze/main study and both final papers remain pending.
