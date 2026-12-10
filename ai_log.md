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

## Phase 3 — frozen Q1 study, feedback and packaging

Assistant: OpenAI `gpt-6.1-sol`, OpenCode API coding interface, 2026-12-10.
The student supplied actual Gradescope feedback, confirmed manual lightweight
packaging and successful submission, and specified the two-configuration Q1
matrix, freeze, evidence controls, documentation corrections and IEEE paper.
The student also supplied the engineering-oriented README and readability
direction. These are confirmed contributions, distinct from AI-assisted
implementation and experiment execution.

Prediction / acceptance criteria: preserve the successful testbench exactly;
expect fixed directed coverage and smoke detection to saturate the full suite,
while the random-only ablation may expose budget-dependent coverage and finds.
No favorable curve is required. Use clean coverage and genuine checker failures,
six nested prefixes, one seed and both fixed pools. No new numerical prediction
is attributed to the student.

Evidence and corrections: fourteen submitted files match preview `100ea5c`
byte-for-byte, including all six Python testbench/helper files. Twenty source
hashes and a source archive are frozen at tag `q1-verification-freeze`, commit
`d4ef1b6`. The pilot at N=32 passed: full cross 36/36, functional 90/90,
released/custom 7/7 and 8/9; random-only cross 25/36, functional 48/90,
released/custom 7/7 and 4/9. Initial audit assumptions about the existing
runner's fingerprint scope were corrected: SPEC, baseline capture and craft_tmp
are protected by the study freeze even though the old per-run manifest omits
them. Interrupted launcher attempts are retained and not scored; completed valid
pilot evidence was reused. A detached sequential runner provides isolated
measurement paths without concurrent simulation jobs.

The remote score is 10/10 autograder credit, hidden 18/20 (standard 8/8, hard
8/8, very hard 2/4); clean 4/4 and released 7/7 are independently confirmed by
Gradescope. The prior rejected 0/10 upload exceeded the file-count limit and
is not a mutation measurement. No hidden source or survival cause is invented.
The graduate paper uses only permitted aggregate hidden counts.

The revised preview package has 28 files including its manifest, is below both
confirmed limits and passes extracted clean simulation 4/4. Final mode has an
explicit 129-file plan and refuses missing REPORT.tex/REPORT.pdf. The final core
sign-off report remains Phase 4 work. No submission repository modification,
push, upload or human attestation is performed.

External-source checking used author-hosted original PDFs of Just et al. (FSE
2014) and Chen et al. (ASE 2020), plus versioned cocotb and cocotb-coverage
documentation. Failed/inaccessible candidate URLs were not cited. PDF hashes
and claim checks are saved under `study/`; downloaded papers remain local
scratch. The previous Project 1 report/build script were read-only formatting
and automation references; no technical content/results were copied.

Final measured evidence: all 13 cells and 39 clean/pool runs are complete.
Full and fixed-only remain cross 36/36, functional 90/90, released 7/7 and
custom 8/9. Random-only cross hits at the six budgets are 25, 26, 27, 28, 28,
32; functional hits 48, 51, 64, 72, 76, 84; released finds 7 throughout; custom
finds 4, 4, 5, 5, 5, 7. Budget increases therefore do not consistently translate
coverage gains into additional finds. The final ablation survivors are
grant_over_reset and arbitrary_backdoor; its one scheduled reset uses a wrong
key. Full coverage still coexists with the arbitrary-trigger simulation gap.

The study audit reconciles raw coverage/YAML/first-hit curves, clean and pool
baselines, fingerprints/tag, toolchain, seed/prefix checks, original course JSON,
JUnit and recognized checker failures. Deliberately corrupted copies of evidence
are rejected for timeout, build failure, unrelated assertion and source drift.
Only those temporary scratch copies are modified; raw experimental evidence is
preserved. One generated CSV used Python's default CRLF endings, which Git
flagged; its generator now emits LF. No stimulus or measured value changed.

The first IEEE build exceeded four body pages by a short final passage. Prose
was tightened without changing the official layout or omitting required
sections. The final paper has four body pages plus one reference page, a
141-word abstract, no unresolved references and no overfull boxes. The final
1,272-file graduate archive passes manifest checks and an extracted-source
raw-audit/IEEE rebuild. It is distinct from the 28-file core preview and
129-file final core plan. Latest preview extraction passes 4/4 with no skips
in 14.43 s. Study source/evidence/paper commit: `6ae221a`. Student review and
attestations for these new artifacts remain pending; no independent human
validation of the graduate measurements or paper is claimed.

## Final reports and submission preparation — 2026-12-10

Prompt scope: finish the core report, review the IEEE paper/documents, validate
the final packages and leave transfer/upload to the student. The successful suite
is protected at `q1-verification-freeze` (`d4ef1b6`), matching snapshot `100ea5c`.
No extra verification feature or full graduate experiment rerun was requested.

Prediction/check: a scoped GO with waivers should be supportable from the saved
clean proofs, coverage and mutation evidence, provided the known custom survivor,
two unknown hidden survivors and provisional overflow remain explicit. The core
report and generated dashboard use the audited review JSON and actual remote
aggregate. OpenAI gpt-6.1-sol via OpenCode drafted the report/build script,
reviewed the documents and paper, and performed final automated checks. Project 1
was consulted only for formatting/build automation. The first core LaTeX build
correctly rejected overfull text and a fifth page; breakable paths and conventional
10-point Times-compatible type corrected the layout without dropping required content.

Student confirmation: Christopher Solanilla personally ran
`python code/capstone/trojan/study/run_study.py --audit-only --build` and separately
`pdfinfo` and `unzip -t`. All 13 cells were reproduced from saved measurements;
timeout, build failure, unrelated assertion and source-drift controls were rejected.
The rebuild regenerated tables, grayscale figures, PDF and archive. Confirmed
pre-final-edit outputs: four body pages plus one reference page, US letter,
141-word abstract per build, 1,272 files, 1,570,491 bytes and ZIP integrity PASS.
This is independent saved-evidence audit/rebuild, not fresh matrix execution or
an attestation to final scientific/document review. Identity is confirmed; no
course approval, question-post status or human attestation is inferred.

Correction: the previous archive replay could inherit its enclosing repository's
Git metadata. The final validator creates an isolated repository, fetches the
genuine freeze tag from the development checkout and checks the Git root. The
study README documents both the archive's frozen sources and external Git/tool
prerequisites. This changes reproduction validation only, not the frozen suite
or measured evidence. Final results/commands are recorded in HANDOFF.md and
SUBMISSION_STATUS.md. Student-owned prompt files and sibling repositories remain
untouched; submission is manual.
