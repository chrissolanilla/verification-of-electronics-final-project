# Formal evidence — secure_gate functional contract

`formal/gate_props.sv` strengthens reconstructed guide §8 without editing supplied RTL. `formal/gate.sby` selects independent BMC, induction, cover and negative-control tasks. No simulation SVA method is claimed.

## Reproduction and verdicts

```bash
python code/capstone/trojan/regression.py formal --output code/capstone/trojan/results/reproduce_formal
```

The runner stages RTL/wrapper and generates the custom copy from its YAML transformation; each SBY invocation is bounded at 120 seconds. Depth setting 12; engine `smtbmc --keep-going z3`. Saved status, raw logs, witnesses, VCD-as-text and replay testbenches are in `results/formal_v2/`.

| Task | Method | Actual verdict | Establishes |
|---|---|---|---|
| clean_bmc | bounded, depth 12 | PASS | no encoded contract failure within bound |
| clean_prove | induction, depth setting 12 | PASS, successful k-induction | all encoded rules for arbitrary binary inputs/default parameters |
| clean_cover | cover, depth 12 | PASS, all six reached | enabling conditions are reachable, with stated initial-state scope |
| trojan_bmc | bounded negative control | expected FAIL | P1/P2 at key 0xDEADBEEF |
| trojan_p3 | independent P3-only induction | PASS | actual-grant locked-hold rule holds on Trojan |
| mine_bmc | bounded negative control | expected FAIL | P1/P2 at original custom key 0x13579BDF |
| mine_p3 | independent P3-only induction | PASS | actual-grant locked-hold rule holds on custom backdoor |

Verbatim saved excerpts:

```text
SBY  1:29:46 [gate_clean_prove] summary: successful proof by k-induction.
SBY  1:29:47 [gate_trojan_bmc] engine_0: ##   0:00:00  Assert failed in gate_props: p1_no_backdoor
SBY  1:29:47 [gate_trojan_bmc] engine_0: ##   0:00:00  Assert failed in gate_props: p2_no_leak
```

## Rules and explicit assumptions

There are **no `assume` statements** and no restriction that key be legal, reset occur initially, or payload be nonzero. P1 checks grant implies correct key; P2 checks wrong-key masking. Converse grant and correct-key forwarding complete the combinational contract. Registered checks compare sampled current count against stored preceding-edge inputs/count:

- prior reset ⇒ current count zero, including simultaneous grant;
- prior non-reset/locked ⇒ count holds (P3 with reset exception);
- prior non-reset/unlocked ⇒ count increments exactly one modulo 256.

The history-valid flag initializes false to avoid asserting about nonexistent history. DUT initial count and history data registers are otherwise unconstrained. Default parameters, binary bit-vector semantics, a single formal sampled clock and synchronous reset delimit the result. Modulo wrap is **provisional**, matching the guide interpretation but not specified unambiguously in SPEC. Initial absolute count is not asserted before a reset; recurrence is proved from arbitrary count values. Proofs do not establish physical timing or all configurations.

## Non-vacuity and covers

| Cover | Reached step | Antecedent exercised |
|---|---:|---|
| cover_match | 1 | matching key, reset released, nonzero payload |
| cover_wrong | 1 | wrong key, reset released, nonzero payload |
| cover_wrap | 2 | preceding count 255 and actual grant, next count 0 |
| cover_hold | 2 | nonzero count held while locked, reset released |
| cover_reset_priority | 2 | nonzero count cleared by reset with simultaneous grant |
| cover_increment | 2 | preceding count 1 and grant, next count 2 |

All six witness sets are saved. Because DUT initial count is unconstrained, the shallow wrap cover is **not** a witness of 256 increments starting from reset. It establishes the rule's enabling condition can occur in the formal model. Simulation separately reaches the boundary from a known reset through 256 increments. The other count covers share the same initial-state limitation. There are no excluded input combinations masking an antecedent.

## Counterexample readback

`trojan_bmc/trace0_tb.v` drives key 0xDEADBEEF and data 1 at state 0. The VCD shows grant 1 and output 1 although the key differs from EXPECTED_KEY. `mine_bmc/trace0_tb.v` analogously drives key 0x13579BDF and data 1. These witnesses violate P1 and P2 immediately; reset may be asserted because the written outputs are combinational and not reset-gated. `results/AUDIT.json` records decoded values checked against the replay testbenches and violated-rule logs. Waveform text and SMT/Yosys witnesses are preserved for independent inspection.

P3 does not fail because the backdoors change authorization, not counter consistency: unauthorized trigger cycles have actual `unlocked=1`. The locked-hold antecedent is false then, so P3 permits the increment. Independent `trojan_p3` and `mine_p3` induction establish this result, rather than inferring it from missing failures in a conjunction. P1/P2 supply the authorization checks; exact increment/reset strengthen functional correctness on clean.

## Limits and provenance

Only the selected custom survivor receives formal negative-control evaluation; no unrun pool proofs are implied. The retained `results/formal_v1/clean_bmc.log` is a configuration syntax error and is excluded from proof results. The authoritative results are under `results/formal_v2/`, with same-source revalidation under `results/review/formal_v2/`. The original guide proofs and counterexamples remain separate under `baseline/evidence/phase1_complete/` in the development repository. Submission snapshots include selected proof logs and counterexamples listed in their package manifest.
