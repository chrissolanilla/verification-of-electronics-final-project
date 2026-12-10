# Contributions — individual final project · secure_gate

**Members:** Christopher Solanilla (ch862076)
**Repo:** Development `craft-vv-final`, branch `final-project-track-c`; separate private `secure-gate-submission` stores submission snapshots.
**Track:** secure_gate
**Last updated:** 2026-12-10 · **through milestone:** Final reports and submission preparation

## How to read this file

Initialized from `templates/CONTRIBUTIONS.md`. The November final packet explicitly removes M1–M4 sections; whole-project, non-code, AI assistance and attestation sections remain. Table wording referring to “all four milestones” is adapted to this single-submission project. Claims are based on the student's Phase 1 brief, existing repository history and saved artifacts; a Git author identity is not proof of manual authorship or human review.

## Whole-project summary

| Member | Principal contributions (whole project to date) | Overall share |
|--------|-----------------------------------------------|--------------:|
| Christopher Solanilla | Selected Track C, constrained-random and formal strategies, and graduate Q1; established scope, budget, experimental controls, protected-file and attribution rules. Set up the working Nix environment and reported its verification. Reviewed Phase 1 and approved the 90-bin plan/Q1 design. Manually reviewed the specification, clean RTL, environment, tests, stimulus, coverage, formal properties, custom mutation pool, regression and audit; independently reran the core checks. Identified readability and coverage-library compliance corrections and directed evidence-preserving validation. Reworked the README toward natural engineering documentation, manually corrected the oversized GitHub submission to a lightweight snapshot, and performed the successful Gradescope upload. Specified the frozen two-configuration study and remaining document/package corrections. Independently audited and rebuilt the graduate results from saved measurements and checked the PDF/ZIP. | Sole student project owner; implementation/manual-review proportions not quantified |

**The three things this team did that we would each defend in an interview:**

1. Student selected a property-oriented verification approach and coverage-versus-mutation study; rationale is in the project brief and plans.
2. The baseline distinguishes released-score saturation from verification completeness. The student reviewed the work and independently executed both evidence audit scripts; reconstruction and initial execution were AI-assisted.
3. The plan defines richer bins and a controlled budget sweep before improved experiments. The student confirmed reviewing Phase 1 and approved the 90-bin plan and Q1 design before Phase 2 implementation.

## Non-code contributions

| Member | Contribution | Where it shows |
|--------|--------------|----------------|
| Individual student | Method/question selection, experiment-sharing requirement, deadline/scope prioritization, environment setup reported complete, documentation/attribution policy and protected-file direction; reviewed Phase 1, approved plan/Q1 design, directed Phase 2 requirements and early-submission preparation | Phase 1 and Phase 2 briefs; root `AGENTS.md` as student-controlled instructions; plans follow these constraints |
| Individual student | Manual review of SPEC, clean RTL, `env/gate_env.py`, `test_final.py`, `env/stimulus.py`, `env/coverage.py`, `formal/gate_props.sv`, `mutants_mine.yaml`, `regression.py`, and `audit.py`; requested ordinary control flow, descriptive locals, preserved timing/RNG order, library-backed coverage, independent expected behavior, precise mutation verdicts and historical/current source validation | Phase 2.5 brief; reviewed revision `830687a`; `results/review/preservation.json` retains reviewed source fingerprints |
| Individual student | Independently executed both audits (PASS), clean seed 0xC0FFEE/1024 (4/4, directed/combined 90/90, random 84/90, 14.81 s), released pool (7/7, approximately 51.05 s), custom pool (8/9; arbitrary_backdoor survives), all seven expected formal verdicts, lint (one filename warning per variant; none after waivers), and stimulus repeatability/distribution/checksum with six prefix budgets | Student confirmation in Phase 2.5 brief; raw `results/manual_clean`, `manual_released`, `manual_custom`, `manual_formal`, `manual_lint`, `manual_probe`; preservation checker cross-validates the saved outputs |
| Individual student | Recommended engineering-oriented writing and supplied README revisions; manually reduced the rejected submission to 27 files in the separate private repository and submitted preview `100ea5c` to Gradescope | Commits `22792b4` and private snapshot `100ea5c`; confirmed submission 455478228: autograder 10/10, hidden 18/20, released 7/7, clean 4/4; aggregate feedback under `results/gradescope/` |
| Individual student | Required suite preservation rather than score/speed tuning; specified full versus random-only ablation, six nested budgets, seed and both mutation pools; directed permanent file-limit validation, survivor formatting and graduate-paper completion | Phase 3 brief; `study/freeze.json`, tagged freeze `d4ef1b6`, study README and packaging modes |
| Christopher Solanilla | Independently ran `python code/capstone/trojan/study/run_study.py --audit-only --build`: reproduced all 13 aggregate cells from saved measurements; confirmed rejection of timeout, build failure, unrelated assertion and source-drift controls; regenerated tables, grayscale figures, paper and ZIP. Independently ran `pdfinfo` and `unzip -t`: five total pages (four body plus references), US letter, 141-word abstract per build, 1,272 ZIP files, 1,570,491 bytes, integrity PASS | Student confirmation in Phase 4 brief, 2026-12-10. This validates saved-evidence audit/rebuild, not a fresh 39-run simulation matrix. These archive measurements describe the paper before final author/document edits |

Prior Project 1 artifacts were consulted for patterns. Their presence and Git authorship do not establish new manual implementation by the student. The Phase 2.5 brief confirms the manual review and independent executions above. These contributions do not imply independent authorship of all implementation code. The subsequent readability/library changes and `results/review/` reruns were assistant-executed; student review of those new changes remains to be recorded.

## AI assistance

A general-purpose frontier coding assistant, API interface, December 2026, inspected the packets/code, reconstructed the printed instructor examples, wrote baseline capture/audit scripts, executed the saved measurements, analyzed compatibility and drafted Phase 1 documentation. Instructor examples remain instructor-attributed, and new script/doc drafting is explicitly AI-assisted. `ai_log.md` records prompt scope, evidence and corrections.

| Where | Used for | Verified by | Where the verification shows |
|-------|----------|-------------|------------------------------|
| `baseline/guide/`, `baseline/PROVENANCE.md` | PDF example reconstruction and compatibility assessment | Human verifier not yet recorded; student review pending | Source attribution table, fingerprints, baseline outputs; automated checks are not independent human validation |
| Baseline/core evidence audits | Automation, initial tool execution and log/JUnit/JSON audit | Student reports independently executing both evidence audit scripts: PASS | Phase 2.5 confirmation; historical evidence retained; the confirmation does not claim a fresh rerun of every baseline experiment |
| vplan, closure, FINDINGS, proofs, requirements, regression/study plans, handoff | Requirement extraction, model/experiment design and engineering documentation | Student reviewed Phase 1 and approved the model/Q1 design; full final-document attestation pending | Plans and `ai_log.md`; final reports prepared subject to student review |
| `env/`, `test_final.py`, original custom pool, `formal/`, regression/audit/packaging scripts and Phase 2 documents | OpenAI gpt-6.1-sol via OpenCode implemented the approved plan, ran initial experiments and drafted documentation | Student manually reviewed the listed verification sources and independently reproduced the core results | Phase 2.5 confirmation and `results/manual_*`; specific review/execution scope recorded above |
| Phase 2.5 readability, cocotb-coverage instrumentation, current/historical audit separation and refreshed package | OpenAI gpt-6.1-sol via OpenCode implemented the student's corrections, executed reruns and updated documentation | Automated bin-by-bin/library/history checks PASS; independent student review of this new revision pending | Commit `6949fde`, `results/review/`, `results/audit_phase25/`, `ai_log.md` |
| `study/`, packaging and feedback/documentation corrections | OpenAI gpt-6.1-sol via OpenCode compared submitted sources, froze the suite, implemented study/audit/figure/PDF/archive automation, ran the study, verified external sources, and drafted the IEEE paper and corrections | All 39 study runs audited; extracted study archive audit/IEEE rebuild passes; preview extraction passes 4/4. Student review of the study, paper and current documentation remains pending | Study commit `6ae221a`; `study/results/`, `study/build.json`, `study/archive_validation.json`, `results/package_preview_phase3_checked/`; verification files at freeze tag unchanged |
| Graduate saved-evidence audit and rebuild | AI-assisted automation and initial measurements, independently exercised by the student | Christopher Solanilla personally ran the audit/build and PDF/ZIP checks recorded above | Phase 4 confirmation; this does not attest to fresh matrix execution or final paper review |
| Core `REPORT.tex`, `build_report.py`, graduate author/readability edits and final packaging/documentation | OpenAI gpt-6.1-sol via OpenCode drafted the scoped sign-off, generated the dashboard from audited data, built reports and validated packages under the student's freeze/scope direction | Automated build/audit/extraction checks recorded in final handoff; student review of final reports and attestations pending | `results/report/`, final package validation, `HANDOFF.md`, `ai_log.md` |

## Attestation

- [ ] Every claim above can be traced to the repo history and confirmed student record.
- [ ] This file was updated at each actual project phase, not reconstructed as fictitious M1–M4 history.
- [ ] Every member has read this file and agrees it is accurate.
- [ ] Any required confidential individual peer evaluation has been submitted outside this repo; applicability to individual work is confirmed with the course.

These are human attestations and remain unchecked. Identity is confirmed; submission/group administration, peer-evaluation applicability and agreement with the updated contribution record remain for the student before final submission.
