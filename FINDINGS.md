# FINDINGS — secure_gate · Phase 2 core

Official template structure; no hidden score or final submission sign-off is claimed.

## Score

| Pool | found | total | % |
|------|------:|------:|--:|
| released, full suite | 7 | 7 | 100.0 |
| original custom, full suite | 8 | 9 | 88.89 |
| hidden (reported at grading) | unavailable | 20 specified, not run | unavailable |

Seed 0xC0FFEE; 1,024 random draws plus fixed directed matrix and original smoke (smoke internally seeds 0x5EC).

```bash
python code/capstone/trojan/regression.py mutate --pool code/capstone/trojan/mutants_released.yaml --output code/capstone/trojan/results/reproduce_released
python code/capstone/trojan/regression.py mutate --pool code/capstone/trojan/mutants_mine.yaml --output code/capstone/trojan/results/reproduce_custom
```

Verbatim scorer lines from `results/released_v1/mutations.log` and `results/custom_v1/mutations.log`:

```text
==== found/total = 7/7  =  100.0%  (threshold 90%) ====
==== found/total = 8/9  =  88.9%  (threshold 90%) ====
surviving mutants: arbitrary_backdoor
```

The printed threshold is the old harness default; it is not the current hidden grading threshold or a requirement to inflate this custom score. `course.json` is unchanged harness output. Sidecars retain every JUnit, simulator log and wall time. All 15 finds are genuine assertion failures with passing four-test clean baselines; no compile error, crash or timeout is credited. The installed harness has no tier or detection-speed fields; those remain unavailable.

## Survivors

| Mutant | What it changes | Reachable by my stimulus? | Observable by my checks? | Why it survived |
|--------|-----------------|---------------------------|--------------------------|-----------------|
| `arbitrary_backdoor` | also grants on 0x13579BDF, forwarding unauthorized data | not reached in the measured run | yes: grant equivalence and masking are checked every transaction | **reachability**: one exact 32-bit trigger is absent despite closed class bins; full formal fails P1/P2 with that key and nonzero payload |

No released survivor. Historical guide-only `key_compare_low16` and guide-example `my_backdoor` results remain in `baseline/evidence/phase1_complete/SUMMARY.md`; they are not members of the current custom score. Hidden survivors are unknown.

## What I changed, and what it bought

| Change | Score before | Score after | Which survivors it caught |
|--------|-------------:|------------:|---------------------------|
| All-bit near-misses, payload/reset/boundary matrix and shaped CRV | smoke already 7/7 released | 7/7 released; 8/9 new original custom | no released score increase claimed; stronger custom sensitivity demonstrated |
| Full-contract formal with unrestricted key | arbitrary backdoor survives simulation | P1/P2 counterexample | `arbitrary_backdoor`; formal result is separate from simulation score |

Original custom feature mapping and actual new-test failure witnesses (`results/custom_v1/runs/`):

| Mutation | Features / security rules | Simulation result / reason |
|---|---|---|
| ignore_bit_23 | F1/P1 | found, key 0xA5251234 incorrectly grants |
| drop_payload_bit_6 | F2 | found, granted 0x69 becomes 0x29 |
| payload_conditioned_leak | F2/P2 | found, wrong key with data 0x96 leaks |
| increment_two | F3 | found, expected 1 but count 2; P3 alone would not reject this |
| locked_decrement | F3/P3 | found, locked count decrements to 255 |
| grant_over_reset | F4 | found, reset with matching key produces count 1 instead of 0 |
| registered_payload | F5/F2 | found, settled output remains stale before a clock |
| saturating_counter | F6 | found, expected wrap 0 but count 255; interpretation-dependent finding |
| arbitrary_backdoor | F1/P1/P2 | simulation survives; formal counterexample only |

These nine one-line mutations were implemented for this project, distinct from instructor examples. No public tier assignment is invented. Formal was run on clean, supplied Trojan and the surviving custom backdoor, not an unmeasured exhaustive proof matrix over all custom/released bugs. The guide's optional SVA comparison is addressed by scoreboard-versus-formal evidence because the selected strategies are CRV and formal, not a third SVA strategy.

## Residual risk

Finite stimulus misses rare triggers within covered bins; settled comparisons miss unsampled transients. Default parameters and provisional wrap constrain the conclusions. Formal establishes the encoded contract, not all malicious behavior or side-channel absence. Original custom-pool selection can favor the planned tests and does not predict hidden performance.

**Next action:** review the Phase 2.5 corrections and perform the early Gradescope upload, then record actual hidden results. The student has reviewed and independently reproduced the pre-refactor core. Current reruns in `results/review/` retain 7/7 released and 8/9 custom; only `arbitrary_backdoor` survives. Review/freeze the revised suite before the graduate budget study. Do not spend unbounded time adding vectors solely to remove this instructive survivor.
