# Early submission status — Phase 2.5

The top-level cocotb suite and helper imports are working and locally measured. This archive is structurally compatible with an early Gradescope upload; it is **not a complete final deliverable**.

## Complete core artifacts

- Preserved smoke plus readable final directed/constrained-random tests; revised clean 4/4, 14.89 seconds.
- Fixed 90-bin model closed with official cocotb-coverage points/crosses and `coverage.yml`; separate directed/random JSON, raw logs/JUnit and count-for-count library/history agreement.
- Released 7/7 and original custom 8/9 with survivor analysis.
- Full-contract formal BMC/induction/cover evidence, independent Trojan P3 proof and saved counterexamples.
- Both supplied variants lint with documented filename waivers.
- Plan, closure, findings, strategies, proofs, README and disclosure/contributions drafts updated from measurements.
- Student manual source review and independent audits/simulation/mutation/formal/lint/probe executions recorded in CONTRIBUTIONS and `results/manual_*` (reviewed revision `830687a`). Revised sources are commit `6949fde`, with fresh assistant-executed evidence in `results/review/`; historical fingerprints/manifests are retained unchanged.
- Refreshed early archive: `dist/secure_gate_phase25.zip`; packaging/extracted clean validation record: `results/package_phase25/summary.json`. It includes current coverage/lint exports and labeled historical/manual/current evidence.

## Required before final submission

1. Student reviews the Phase 2.5 corrections and updated contribution record, and confirms identity/NID and human attestations. Review and independent reproduction of the pre-refactor core are complete as recorded above.
2. Student obtains early Gradescope hidden found/total, tier counts and detection speed; insert actual returned data in final dashboard. None is available locally.
3. Write the ≤4-page core REPORT.pdf with verdict, dashboard, strategy evidence, security verdict and residual risks. Intentionally not written during Phase 2.
4. After review, freeze the suite archive, run the Q1 doubling-budget study with released/custom pools and random-only ablation, verify ≥4 external sources including ≥2 peer-reviewed verification papers, and prepare the four-page IEEE study.pdf plus reproducible study.zip. Intentionally pending.
5. Confirm individual-work/group registration approval, question-post status and peer-evaluation applicability with the course. No status is invented here.
6. Rebuild/inspect the final archive and upload manually before the course deadline.

Modulo-256 wrap remains a documented specification ambiguity. The original custom arbitrary-key survivor is explained and exposed formally; it is not silently removed or converted into an extra directed trigger vector.
