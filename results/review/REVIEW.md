# Phase 2.5 validation

Source corrections are committed as `6949fde`. Experiments captured precommit HEAD
`830687a` and exact source SHA-256 in each `environment.json`; current auditing
checks every captured source against the committed files. Student review and
independent executions concern the preceding version, separately recorded under
`results/manual_*` and in CONTRIBUTIONS. Reruns here were assistant-executed.

## Comparison

| Check | Preserved/manual result | Revised result |
|---|---|---|
| Clean seed 0xC0FFEE, STEPS=1024 | 4/4; manual 14.8106 s | 4/4; 14.8862 s |
| Directed / random / combined | 90 / 84 / 90 of 90 | identical bins, first hits and curves |
| Directed closure | sampled edge 354 | sampled edge 354 |
| Crosses, combined | 4/4, 18/18, 4/4, 10/10 | identical |
| Released pool | 7/7 | 7/7; recognized DUT-checker assertions |
| Original custom pool | 8/9; arbitrary_backdoor survives | identical |
| Formal | five PASS, two expected FAIL | all seven expected verdicts; six covers |
| Lint, each supplied variant | one DECLFILENAME; zero after waiver | identical |
| Stream/prefixes | six budgets: 32/64/128/256/512/1024 | identical transactions/distribution/checksum |
| Directed-only / random-only | 90 / 84 bins | 90 / 84; 4.9472 / 14.5315 s |
| Separate Trojan simulation | one expected failing test | one expected failing test; 14.6934 s |

Checksum: `acfcc17c0db5ae6ec03e167589a5bdff9e4127a7599c3a74ee40cc4ca5888b68`.
Distance classes: 428/262/134/65/73/62; payload zero/ones/other: 192/212/620.
Runtime includes make/build and remains below the local 30-second target.
No unexpected behavioral difference was observed.

## Coverage and verdict checks

The packet lists cocotb-coverage among core tools; guide §5 explicitly defines
CoverPoint/CoverCross instrumentation and exports `coverage.yml`. The revised
code retains the approved model and uses the official decorators. Each instance
has its own root in the global registry, so points/crosses and prior-key history
cannot alias another instance. A same-process alternating-instance check verifies
this property. No other instrumentation is cleared or modified.

The library exports separately labeled roots `gate_directed_0` (90/90) and
`gate_random_0` (84/90). These are independent scopes, not a 180-bin target.
`combined.json` explicitly unions corresponding bins with denominator 90.
Python first hits and convergence remain available. Every point/cross hit count
is compared with the library before saving; the audit also decodes YAML keys and
compares all counts with JSON, then checks historical equality.

Recognized mutation assertions require both a DUT-checker source/function and
its behavior-check message; the number must equal failing JUnit testcases.
Coverage consistency assertions, configuration assertions, other exceptions,
timeouts and build failures cannot be credited as detections. Original course
JSON and JUnit/log evidence remain separate and unchanged.

## Preservation and commands

`preservation.json` separately records reviewed source hashes/revision and a
pre-rerun inventory of all historical/manual evidence outside scratch. The
preservation checker verifies those bytes without rewriting old manifests.
Historical audit output is `../audit_phase25/`; it validates the old source at
`1daded7`. Current output is `audit/`, with all current-source checks enabled.

From repository root, with `.venv` active, the reruns used:

```bash
python code/capstone/trojan/regression.py clean --seed 0xC0FFEE --steps 1024 --output code/capstone/trojan/results/review/clean_v1
python code/capstone/trojan/regression.py mutate --pool code/capstone/trojan/mutants_released.yaml --output code/capstone/trojan/results/review/released_v1
python code/capstone/trojan/regression.py mutate --pool code/capstone/trojan/mutants_mine.yaml --output code/capstone/trojan/results/review/custom_v1
python code/capstone/trojan/regression.py formal --output code/capstone/trojan/results/review/formal_v2
python code/capstone/trojan/regression.py lint --output code/capstone/trojan/results/review/lint_v1
python code/capstone/trojan/regression.py probe --output code/capstone/trojan/results/review/probe_v2
python code/capstone/trojan/regression.py clean --steps 0 --output code/capstone/trojan/results/review/directed_only_v1
python code/capstone/trojan/regression.py clean --directed 0 --modules test_final --output code/capstone/trojan/results/review/random_only_v1
python code/capstone/trojan/regression.py negative --output code/capstone/trojan/results/review/trojan_v1
python code/capstone/trojan/audit.py --current --results code/capstone/trojan/results/review --output code/capstone/trojan/results/review/audit
python code/capstone/trojan/review_checks.py
```

Use fresh output directories for reruns/audits. Each experiment records exact
commands, bounds, runtime, tools, packages, seed and source fingerprints.
Ruff/Black were unavailable; conventional formatting was applied manually.
No packages were installed. The full graduate study and both papers remain pending.
