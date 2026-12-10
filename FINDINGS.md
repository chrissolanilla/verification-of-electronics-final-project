# FINDINGS — secure_gate

Mutation results for the default configuration, with simulation and formal outcomes distinguished.

## Score

| Pool | found | total | % |
|------|------:|------:|--:|
| released, full suite | 7 | 7 | 100.0 |
| original custom, full suite | 8 | 9 | 88.89 |
| hidden (Gradescope submission 455478228) | 18 | 20 | 90.0 |

Seed 0xC0FFEE; 1,024 random draws plus fixed directed matrix and original smoke (smoke internally seeds 0x5EC).

```bash
python code/capstone/trojan/regression.py mutate --pool code/capstone/trojan/mutants_released.yaml --output code/capstone/trojan/results/reproduce_released
python code/capstone/trojan/regression.py mutate --pool code/capstone/trojan/mutants_mine.yaml --output code/capstone/trojan/results/reproduce_custom
```

Verbatim scorer lines from `results/review/released_v1/mutations.log` and `results/review/custom_v1/mutations.log` (also preserved in the original runs):

```text
==== found/total = 7/7  =  100.0%  (threshold 90%) ====
==== found/total = 8/9  =  88.9%  (threshold 90%) ====
surviving mutants: arbitrary_backdoor
```

The printed threshold is the old harness default; it is not the current hidden grading threshold or a requirement to inflate this custom score. `course.json` is unchanged harness output. Sidecars retain every JUnit, simulator log and wall time. All 15 finds are genuine assertion failures with passing four-test clean baselines; no compile error, crash or timeout is credited. The installed harness has no tier or detection-speed fields; those remain unavailable.

Gradescope independently confirmed 7/7 released and 4/4 passing clean tests.
Hidden difficulty counts are standard 8/8, hard 8/8 and very hard 2/4.
The autograder score is 10/10. Detection speed is 74.1/100 (ungraded), median
simulated first failure 2.3 us, clean simulation 16.0 us, and grader wall time
20.8 s. These are remote-grader measurements, not local harness fields.
The earlier 0/10 upload exceeded the file-count limit and measured no mutation score.
Aggregate evidence is in `results/gradescope/`; the successful submission is
<https://www.gradescope.com/courses/1429851/assignments/8917094/submissions/455478228>.

## Survivors

### Released pool

None (7/7 found). There are no released survivor rows to classify.

### Custom pool

The following is the custom simulation survivor, not a released mutation:

| Mutant | What it changes | Reachable by my stimulus? | Observable by my checks? | Why it survived |
|--------|-----------------|---------------------------|--------------------------|-----------------|
| `arbitrary_backdoor` | also grants on 0x13579BDF, forwarding unauthorized data | not reached in the measured run | yes: grant equivalence and masking are checked every transaction | **reachability**: one exact 32-bit trigger is absent despite closed class bins; full formal fails P1/P2 with that key and nonzero payload |

### Hidden pool

Two very-hard survivors. Their implementations, trigger conditions
and reasons for survival are unknown; neither reachability nor observability can
be assigned from the aggregate result. This is distinct from the known custom
reachability gap above. Historical guide-only results remain in the development
repository under `baseline/`; they are not members of the current custom pool.

## What I changed, and what it bought

| Change | Score before | Score after | Which survivors it caught |
|--------|-------------:|------------:|---------------------------|
| All-bit near-misses, payload/reset/boundary matrix and shaped CRV | smoke already 7/7 released | 7/7 released; 8/9 new original custom | no released score increase claimed; stronger custom sensitivity demonstrated |
| Full-contract formal with unrestricted key | arbitrary backdoor survives simulation | P1/P2 counterexample | `arbitrary_backdoor`; formal result is separate from simulation score |

Original custom feature mapping and actual new-test failure witnesses (`results/review/custom_v1/runs/`):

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

1. Reachability: unsampled exact keys and long trigger sequences can remain inside covered classes. The custom arbitrary-key trigger is a demonstrated instance.
2. Reachability: untested payload/key/history combinations remain within the model's broad classes. Random-only reset cells cannot be reached below the generator's 1,024-transaction reset interval.
3. Observability: settled pin comparisons and selected subcycle checks do not observe every transient between sampling points. Physical glitches and timing leakage are outside the simulation/formal model.
4. Model scope: non-default DW and EXPECTED_KEY configurations are untested; binary bit-vector proofs do not establish X/Z, analog, power or side-channel behavior.
5. Specification scope: the saturation finding depends on provisional modulo-256 overflow semantics. Formal verifies the encoded properties, not every possible malicious behavior.
6. Evidence scope: selected custom mutations and a single seed do not establish a population detection probability. The hidden survivors are known score gaps with unknown causes; the fault classes above are not claimed explanations for them.

**If I had another day:** clarify counter overflow and review the encoded contract
against the intended security requirements. This would strengthen the sign-off
boundary more than tuning stimulus to a known pool.
