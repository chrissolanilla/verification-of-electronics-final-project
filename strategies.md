# Verification strategies — secure_gate

## 1. Constrained-random verification with an independent scoreboard

**Why here:** weak comparators and payload/state-dependent faults can evade broad random keys. Plan F1–F6 calls for individually sensitized comparator bits, payload observability, exact counter history and reset priority.

**Implementation:** `env/stimulus.py` uses PyVSC legal constraints and solve-order-controlled shaping: 40% exact, 25% distance one, 15% distance 2–4, 15% distance 5–31 and 5% complement. An independent Python RNG chooses distinct mismatch positions; payload shaping is 20% zero, 20% ones and 60% other. `probe.py` measures the actual stream. At seed 0xC0FFEE, 1,024 draws contain 428 exact, 262 single-bit, 134 sparse, 138 broad and 62 complement keys; payload counts are 192 zero, 212 ones and 620 other. These are measured frequencies, not claims of exact ideal weights.

`env/gate_env.py` separates driver, pin monitor and scoreboard. It checks combinational outputs after settling, counter stability before the edge and exact count after the edge, using only public pins and specification constants. `test_final.py` adds a small directed matrix for all 32 comparator bits, payload extremes/walking patterns, subcycle changes, all count regions and four reset conditions. Counter overflow is explicitly provisional modulo-256. Fresh coverage/history per test and separate directed/random reports prevent contamination. SEED and STEPS configure the stream; reset cadence is index-based, preserving prefixes.

**Measured result:** authoritative runner/scorer output:

```text
coverage 90/90; scopes={'directed': 90, 'random': 84}
==== found/total = 7/7  =  100.0%  (threshold 90%) ====
==== found/total = 8/9  =  88.9%  (threshold 90%) ====
surviving mutants: arbitrary_backdoor
```

The original clean four-test run passes in 17.01 seconds including build; revalidation takes 14.89 seconds, under the 30-second local target and 60-second grading limit. `results/probe_v2` verifies repeatability and nested prefixes at 32/64/128/256/512/1024 draws in separate processes; clean and random-only simulation traces match the full probe. `closure.md` and `FINDINGS.md` trace per-bin and per-bug evidence. Gradescope independently confirms clean 4/4 and released 7/7, with hidden 18/20. Its aggregate result is separate from local mutation measurements and does not identify the hidden survivors' causes.

**Limit:** coverage closure is a scenario count, not exhaustive input enumeration. The arbitrary trigger survives; class shaping does not make every wrong key likely. A single seed and hand-written pool do not predict hidden performance. Gradescope supplies hidden score/speed separately.

## 2. Formal verification of the full contract

**Why here:** one exact extra 32-bit key is impractical to exclude by random simulation. P1–P3 alone also omit right-key availability, permitted data correctness and exact increments. Unrestricted formal inputs address reachability while stronger properties address those omissions.

**Implementation:** `formal/gate_props.sv` and `gate.sby` encode grant equivalence, both payload directions, exact modulo increment, locked hold and reset priority. No assumptions constrain key, payload, reset or initial DUT count. History-valid gating suppresses only nonexistent prior-cycle obligations. The runner separately executes bounded checking, induction, six non-vacuity covers, expected backdoor counterexamples and independent P3-only induction on both backdoors.

**Measured result:** from `results/formal_v2/clean_prove/logfile.txt`:

```text
SBY  1:29:46 [gate_clean_prove] summary: successful proof by k-induction.
SBY  1:29:46 [gate_clean_prove] DONE (PASS, rc=0)
```

All clean BMC/prove/cover tasks pass. The supplied Trojan and simulation-surviving custom backdoor fail P1/P2 with decoded keys 0xDEADBEEF and 0x13579BDF, both forwarding payload 1. P3 independently proves on each because their counters remain consistent with actual grant, including unauthorized grant. Saved logs, waveform text and replay witnesses are listed in `proofs.md`. Expected-FAIL rc=0 is interpreted using SBY status, not exit code.

**Limit:** the proof establishes only the encoded default-configuration bit-vector contract. Overflow remains a specification ambiguity; initial count is unconstrained, so shallow wrap covers do not establish a reset-to-wrap path. Physical glitches, side channels and arbitrary malicious properties are outside the model. Formal exposes the custom simulation survivor, while simulation demonstrates the actual reset-to-boundary sequence and grading-equivalent runtime. No optional SVA checker or unmeasured all-mutant formal matrix is claimed.
