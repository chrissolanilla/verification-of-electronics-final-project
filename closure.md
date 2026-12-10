# Coverage closure — secure_gate · individual EEE 5703 project

Default-configuration coverage evidence. The original eight-bin instructor example remains separate in the development repository under `baseline/`; the current model has 90 bins and four crosses.

## 1. The number

| | |
|---|---|
| Coverpoints closed | 8/8, 54/54 bins |
| Crosses closed | X1 4/4; X2 18/18; X3 4/4; X4 10/10 |
| Target declared in my vplan | 100%, fixed 90-bin default-configuration model |
| Reached | **100%, 90/90 combined**; directed 90/90; random-only 84/90 (93.33%) |
| Vectors to closure | exact directed sampled edge 354 of 354; startup and three subcycle checks excluded |
| Vectors soaked past closure | zero directed edges; separate 1,024-draw random experiment |

```bash
python code/capstone/trojan/regression.py clean --output code/capstone/trojan/results/reproduce_clean
python code/capstone/trojan/audit.py --source-revision 194ac74 --results code/capstone/trojan/results/review --output code/capstone/trojan/results/review/closure_recheck
```

The second command audits the saved core runs against their source revision, not the newly named reproduction. New output directories are required. Current study sources are checked by `study/run_study.py --audit-only`; packaging changes are outside its verification freeze. Seed 0xC0FFEE, STEPS=1024. `results/review/clean_v1/{directed,random,combined}.json` retain every bin's hit count and first-hit index; the original versions remain unchanged. `results/review/audit/convergence.csv` and [rendered convergence](results/review/audit/convergence.svg) are generated from saved per-edge evidence. Official cocotb-coverage points/crosses instrument the approved model, with fresh namespaces per instance and independent Python first-hit/convergence bookkeeping. Every library bin count agrees with JSON and historical measurements. Library-exported `coverage.yml` contains separately labeled directed/random roots of 90 bins each; the explicit combined JSON union retains denominator 90. Smoke is preserved but uninstrumented and receives no coverage credit.

## 2. The convergence argument

**Shape:** all 32 single-bit positions and six distance/payload classes are intentionally sensitized early. A 256-increment burst with locked holds at 0, 1, ordinary, 254 and 255 closes X4; the final reset matrix closes X3 and hence the aggregate at edge 354. Random-only reaches 84 bins but cannot reliably cover the four reset conditions with its single reset at draw 1024. More arbitrary draws are unnecessary for inexpensive deterministic corners.

| Bin | Why it was rare | What I changed to hit it |
|-----|-----------------|--------------------------|
| X3 zero-count × wrong/matching key | random reset cadence gives only one reset sample | predeclared directed zero-count reset cells |
| X3 nonzero-count × matching key | requires count activity before reset with simultaneous grant | explicit increment then matching-key reset; final closure edge 354 |
| X4 count 254 × locked | random traffic can pass through 254 without holding | deterministic locked hold before increment at that boundary |

No coverage definitions or stimulus shaping were changed after observing these results. The independent random-only holes are C7 zero-count reset; C8 matching-key reset; X3 zero/wrong, zero/matching, nonzero/matching; and X4 count-254/locked. All six holes are covered by the directed component. Its zero-random reference passes with 90/90 in 5.55 seconds including smoke and build. The full suite takes 17.01 seconds; random-only takes 16.25 seconds, with the directed test explicitly skipped.

Those are the preserved original timings. Revalidation in `results/review/` gives full clean 14.89 s, directed-only 4.95 s and random-only 14.53 s, with identical bin counts, first hits and curves. First directed closure remains edge 354. No denominator, exclusion or target changed; wall time varies between executions.

## 3. Bin justification

| Bin | illegal / ignore | The claim | Authority (spec line, or the argument) |
|-----|------------------|-----------|----------------------------------------|
| none | neither | all 90 declared bins are reachable and retained | SPEC imposes no key/payload transition restrictions; deterministic sequence reaches every bin |
| C2 domain | neither | only distance-one samples identify one mismatching bit | vplan C2 definition; broad mismatches cannot isolate one comparator bit |
| reset versus traffic domains | neither | startup reset excluded; mid-traffic resets counted in C7/C8/X3, not traffic crosses | vplan §3; avoid crediting initialization as reset-in-traffic |

History starts locked after startup key=0 and updates to the actual key class after any sampled reset. Separate Coverage and GateEnv instances reset counters/history for every independent test. Combined coverage is an explicit sum/union of labeled directed/random reports; mutation coverage is isolated by harness run and never merged into clean evidence.

## 4. What the cross is aimed at

X1 detects stimulus gaps around stale grant/masking transitions; X2 relates comparator distance to masking observability; X3 exercises reset state/priority; X4 relates hold/increment to count boundaries. The scoreboard checks outputs and count independently of coverage.

All four crosses can close while the arbitrary-key backdoor is never driven. Its trigger belongs to an already-covered distance/payload class. Coverage partitions inputs; it does not exhaust every member of a class.

## 5. Coverage vs. correctness — the blind spots

1. The custom `arbitrary_backdoor` survives despite 90/90 bins: finite simulation misses key 0x13579BDF. Formal supplies the counterexample.
2. Overflow remains unspecified. The wrap checks and saturation-mutation finding establish the documented provisional modulo interpretation, not clarification of SPEC.
3. Default DW/key only; binary settled observations and bit-vector proofs do not establish X/Z behavior, physical glitches, side-channel security or exhaustive parameter correctness.

Subcycle key/payload updates under reset check immediate output behavior without a rising edge; no claim covers every instant between samples.

## 6. Correlation with mutation

| | found / total |
|---|---|
| Before closing holes | Phase 1 smoke already 7/7 released; guide-only 6/7 |
| After closing holes | Phase 2 full suite 7/7 released; 8/9 original custom |

Released saturation predates these improvements. The custom pool is new, so its score is not a before/after estimate on the guide's different two-bug pool. Every custom feature bug except the arbitrary trigger is found by the new tests; the trigger remains a reachability gap. Gradescope independently confirmed released 7/7 and measured hidden 18/20 (standard 8/8, hard 8/8, very hard 2/4). Hidden implementations are unknown. The separate frozen-suite budget experiment is in `study/`, with coverage measured only on clean RTL.

---

- [x] Every illegal/ignore claim has an authority; none excluded.
- [x] Blind spots are specific to this gate.
- [x] Reported numbers agree with audited JSON, JUnit and scorer evidence.
