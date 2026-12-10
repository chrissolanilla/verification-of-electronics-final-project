# Verification plan — secure_gate

**Author:** Individual EEE 5703 project; student identity pending confirmation in CONTRIBUTIONS.md. **Spec version:** supplied Track C SPEC.md, baseline SHA-256 manifest; November final packet takes precedence over old milestone prose. **Date:** 2026-12-10

Approved after student Phase 1 review, before Phase 2 implementation. The fixed 90-bin model and closure target below were implemented without denominator changes. Phase 2 measurements are in closure/FINDINGS/proofs; the smoke and reconstructed instructor baseline remain separate under `baseline/`.

## 1. Scope

**In scope:** Default DW=8 and EXPECTED_KEY=0xA5A51234; full-key grant equivalence, payload forwarding/masking, exact counter updates, synchronous reset and P1–P3 on supplied clean/trojan variants. Test both reset priority and combinational behavior during reset. Use constrained-random simulation and external formal wrappers.

**Out of scope:** Exhaustive simulation, hidden-pool reconstruction, physical timing, side channels, power/fault injection, metastability, and exhaustive parameter verification. Non-default parameters are optional follow-up, not a default-configuration sign-off claim.

**Assumptions about the environment:** Binary inputs, 10 ns clock; drive stable inputs on falling edges, check combinational outputs 1 ns later and registered outputs after rising-edge settlement. No minimum key hold time is specified; this schedule is a simulation convention, not a new contract. Reset is synchronous active-low. No count claim before the first reset edge in simulation. Formal assumptions must be listed explicitly per task; combinational P1/P2 require no reset/input restrictions.

## 2. Feature list

| ID | Feature | Req | Priority | How it is verified |
|----|---------|-----|----------|--------------------|
| F1 | unlocked iff the full 32-bit expected key matches | Contract 1; Parameters | H | all-bit directed near-misses + CRV scoreboard; C1,C2,C5,C6,X1,X2; P1 plus converse formal |
| F2 | forward all payload bits when granted; mask to zero otherwise | Contract 2; Ports | H | extreme/walking-bit payloads + CRV scoreboard; C3,X2; P2 plus forwarding formal |
| F3 | increment by exactly one on each unlocked rising edge; hold while locked | Contract 3 | H | per-edge scoreboard, burst and boundary tests; C4,C5,X4; strengthened formal recurrence |
| F4 | synchronous reset clears count, overriding grant | Ports; Contract 3 | H | reset at startup and during traffic, including nonzero count and matching key; C7,C8,X3; reset formal |
| F5 | combinational outputs follow current key/data without a clock | Ports, lines 30–31 | H | subcycle directed changes including reset asserted; C1,C3,X1,X2; combinational formal |
| F6 | eight-bit count boundary behavior | Ports; guide §2 identifies missing overflow semantics | M | provisional modulo-256 wrap check; C4,X4; clearly qualified strengthened proof |
| P1 | grant implies expected key (no backdoor) | Security P1 | H | scoreboard every step + formal induction; C1,C5,X2; both backdoors negative controls |
| P2 | wrong key implies zero output (no leak) | Security P2 | H | scoreboard every step + formal induction; C1,C3,X2; nonzero payload in saved counterexample |
| P3 | count changes only on unlocked cycles, except reset | Security P3; Contract 3 | H | locked hold checks + formal history property; C4,C5,X4; reset excluded explicitly |

## 3. Coverage model

Default configuration only. Sample from observed input pins and pre-edge reference count; scoreboard owns reference state. Separate traffic samples (`rst_n=1`) from reset-edge samples. Initial reset is accounted separately from mid-traffic reset coverage. Freeze definitions before Phase 2 experiments; meaningful changes require an explicit plan revision and fresh evidence.

| ID | Coverpoint | Bins | Why these bins |
|----|-----------|------|----------------|
| C1 | Hamming distance of key from expected key | 0; 1; 2–4; 5–16; 17–31; 32 (6) | distinguish exact, sparse, broad and complement errors |
| C2 | single mismatching bit position, sampled only at distance 1 | positions 0 through 31 (32) | each comparator bit independently sensitized |
| C3 | input payload class | zero; 0xFF; other (3) | masking observability, extremes and nontrivial data |
| C4 | reference count before traffic edge | 0; 1; 2–253; 254; 255 (5) | start, ordinary progress and wrap boundary |
| C5 | current grant class from key | locked; unlocked (2) | both access paths |
| C6 | previous traffic grant class | locked; unlocked (2) | transition history; initialize from locked reset key |
| C7 | count before a mid-traffic reset edge | zero; nonzero (2) | reset with and without observable state |
| C8 | key class on a mid-traffic reset edge | matching; wrong (2) | reset priority versus grant |

**Crosses**

| ID | Cross | The interaction it is aimed at |
|----|-------|-------------------------------|
| X1 | C6 × C5: previous/current grant, 4 cells | grant history, stale masking and transition errors |
| X2 | C1 × C3: distance class × payload class, 18 cells | weak comparators and payload-dependent masking errors |
| X3 | C7 × C8: reset pre-count class × reset key class, 4 cells | reset must clear nonzero state even with correct key |
| X4 | C4 × C5: pre-count region × grant, 10 cells | hold/increment at wrap boundaries |

Total: **54 coverpoint bins + 36 cross cells = 90 equally weighted bins**. Primary closure is every named item, not merely the aggregate percentage. C2 requires intentional single-bit generation; C1 complement and X2 extremes need explicit stimulus shaping or directed closure.

**Illegal / ignore bins:** None in the default model. All 36 cross cells are reachable. C2's distance-1 condition and separate reset/traffic samplers are sampling domains, not hidden exclusions. Initialization reset is not credited as a mid-traffic reset. Reset samples do not count as traffic; reset effects are counted in X3 and checked. C6 resets to locked after reset with key=0; a reset using a correct key updates subsequent history from that actual key. Explain any implementation refinements before measuring.

## 4. Test matrix

| Test | Features | Kind | Pass criterion |
|------|----------|------|----------------|
| `test_smoke.test_security_property` (supplied) | F1,F2,P1,P2 | directed + fixed random | original checks pass on clean; known trojan key fails on trojan |
| `test_smoke.test_access_count` (supplied) | F3,P3 | directed | original 5/hold/2 checks pass |
| `baseline/guide/test_final.test_first_steps` (baseline only) | F1–F3,P1–P3 | directed | 4 guide steps checked, final count 2 |
| `baseline/guide/test_final.test_random_keys` (baseline only) | F1–F3,F6,P1–P3 | random | 2,000 guide steps checked, baseline coverage exported; no final closure claim |
| Planned `test_final.test_contract_corners` | F1–F6,P1–P3 | directed | every single-bit mismatch; extreme and walking-bit payloads; same-cycle updates; exact wrap and locked hold; four mid-traffic reset cells; no mismatches |
| Planned `test_final.test_random_contract` | F1–F4,F6,P1–P3 | constrained random | exactly STEPS draws from fixed seed, each output/counter checked; report bins and trace checksum |
| Planned formal clean tasks | F1–F4,P1–P3; qualified F6 | bounded + induction + cover | explicit BMC and induction PASS; matching/wrong keys, nonzero payload and counter activity covers reached |
| Planned negative-variant runs, separate command | P1,P2 | simulation + formal | trojan and arbitrary custom backdoor fail P1/P2 with decoded saved traces; failures classified as expected |

## 5. Risk and spec ambiguity

| # | Ambiguity or risk | Where in the spec | How I resolved it | Residual |
|---|-------------------|-------------------|-------------------|----------|
| 1 | Wrap versus saturation unspecified | 8-bit port; Contract 3 | Provisional modulo-256 interpretation, matching guide example; document and seek clarification | overflow result is conditional, not a silently inferred requirement |
| 2 | Reset can change count while locked, apparently contradicting literal P3 | Contract 3; Security P3 | reset exception required by explicit reset contract; check reset separately | bare P3 wording omits exception |
| 3 | Outputs during reset unspecified beyond combinational contract | Ports; Contracts 1–2 | keep grant/data combinational; only counter is reset-gated in written contract | no added output-isolation guarantee |
| 4 | Minimum hold/setup/settle time not specified | Ports | stable falling-to-rising simulation convention; add subcycle combinational checks | no physical glitch or timing guarantee |
| 5 | P3 is weaker than exact increment; P1 is weaker than iff | Contract 1,3 versus Security | add converse grant and exact increment checks/proofs | guide's three-property proof alone cannot sign off full functionality |
| 6 | Arbitrary trigger key absent from random run | planted-trojan section | use unrestricted formal P1/P2; classify simulation gap as reachability | finite random testing is not an absence proof |
| 7 | Released pool already saturated by smoke | smoke description | custom pool and random-only Q1 ablation; keep smoke in grading suite | hidden outcomes unavailable |
| 8 | Parameter space/ranges not fully specified | Parameters | default-only primary claim; optional DW/key matrix if time permits | no exhaustive parameter result |
| 9 | X/Z behavior unspecified | Ports; conventions disallow X-propagation dependence | binary stimulus and bit-vector formal | no four-state/security unknown analysis |

## 6. Closure criteria

- Functional coverage target: **100%**, 90/90 default bins, including all 36 cross cells, in full directed+random suite; show random-only curves separately. Report any hole honestly rather than altering the denominator.
- Mutation target: **7/7 released**, every proposed custom feature mutation classified, and aspirational **20/20 hidden**. The hidden credit threshold is whatever current Gradescope reports, not the old 90% rule; no hidden score is measured locally.
- Assertions: clean P1–P3 induction PASS plus explicit bounded checks; add exact functional rules and reset exception, with cover witnesses for their enabling conditions. Do not equate an expected-FAIL process exit of zero with a proof PASS.
- Runtime: complete clean suite **under 30 s locally** (60 s Track C grading limit); bound every measurement; quarantine infrastructure failures from genuine finds.
- What I will report as **not verified**: every missing bin, surviving mutation and proof obligation, unavailable hidden result and external review; overflow assumptions and timing/parameter limits.

This plan does not verify physical leakage, analog transients, malicious behavior outside the written properties, all possible simulation sequences, or all parameter configurations. Coverage closure shows the declared scenarios ran; proofs establish only their encoded rules and stated assumptions. Phase 2 provides a measured core for review; final sign-off, hidden results and the reviewed/frozen graduate study remain pending.
