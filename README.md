# secure_gate — Phase 2.5 core verification

**Human review and independent core reproduction are recorded; the readability/library revision passes renewed checks.** The refreshed archive is for early autograder evaluation. Default configuration only; counter wrap remains a provisional modulo-256 interpretation. Final PDFs and graduate Q1 measurements remain pending.

## Quick reproduction

From repository root, inside the existing Nix environment:

```bash
source .venv/bin/activate
python -c 'import sys; print(sys.executable, sys.prefix)'
python code/capstone/trojan/regression.py clean --seed 0xC0FFEE --steps 1024 --output code/capstone/trojan/results/reproduce_clean
```

Use a **new output directory** for every invocation. Python and cocotb-config were confirmed to use `craft-vv-final/.venv`, not Project 1. No installation or tool upgrade was needed. For a direct grading-equivalent run:

```bash
make -s -C code/capstone/trojan SIM=icarus
```

The local Makefile lists `test_smoke,test_final`; Gradescope discovers both top-level cocotb modules and supplies trusted RTL/Makefile. Helpers remain under `env/`. Direct make writes coverage to ignored `run_output/`; use the runner for retained, isolated evidence.

## Measured dashboard

| Item | Phase 2.5 result |
|---|---|
| Clean simulation | 4/4 PASS, 14.89 s make wall including build |
| Instrumented coverage | directed 90/90; random 84/90; explicit combined 90/90 |
| Crosses, combined | X1 4/4; X2 18/18; X3 4/4; X4 10/10 |
| Exact closure | directed sampled edge 354/354; no excluded bins |
| Released mutations | 7/7 found |
| Original custom mutations | 8/9 found; arbitrary-key trigger survives simulation |
| Formal clean | depth-12 BMC PASS, induction PASS, six covers reached |
| Formal negative controls | P1/P2 expected FAIL on both backdoors; independent P3 induction PASS on each |
| Trojan simulation | 1/4 tests fails as expected; excluded from clean suite |
| Lint | one DECLFILENAME per supplied variant, waived; no remaining warnings |
| Hidden tiers / speed / score | unavailable, require actual Gradescope results |

Current evidence is `results/review/`; generated `results/review/audit/{SUMMARY.md,AUDIT.json,convergence.csv,convergence.svg}` summarize raw JSON/JUnit/logs. Original Phase 2 evidence in `results/*_v1`/`formal_v2`/`probe_v2`, original summaries, and Phase 1 `baseline/evidence/` remain unchanged. Student-performed review/reproduction is recorded in CONTRIBUTIONS and `results/manual_*`; it precedes this source revision's assistant-executed checks. Runtime is local, not a prediction of grader runtime. Packages: cocotb 1.9.2, PyVSC 0.9.5.27214109393, cocotb-coverage 1.2.0. Tool identities/fingerprints are in each run's `environment.json`; SBY reports “unknown SBY version.”

## Full independent commands

```bash
python code/capstone/trojan/regression.py mutate --pool code/capstone/trojan/mutants_released.yaml --output code/capstone/trojan/results/reproduce_released
python code/capstone/trojan/regression.py mutate --pool code/capstone/trojan/mutants_mine.yaml --output code/capstone/trojan/results/reproduce_custom
python code/capstone/trojan/regression.py formal --output code/capstone/trojan/results/reproduce_formal
python code/capstone/trojan/regression.py lint --output code/capstone/trojan/results/reproduce_lint
python code/capstone/trojan/regression.py negative --output code/capstone/trojan/results/reproduce_trojan
python code/capstone/trojan/regression.py probe --output code/capstone/trojan/results/reproduce_probe
python code/capstone/trojan/regression.py clean --steps 0 --output code/capstone/trojan/results/reproduce_directed
python code/capstone/trojan/regression.py clean --directed 0 --modules test_final --output code/capstone/trojan/results/reproduce_random
python code/capstone/trojan/audit.py --current --results code/capstone/trojan/results/review --output code/capstone/trojan/results/review/audit_recheck
python code/capstone/trojan/audit.py --source-revision 1daded7 --output code/capstone/trojan/results/review/historical_recheck
python code/capstone/trojan/review_checks.py
python code/capstone/trojan/baseline/check_phase1.py code/capstone/trojan/results/review/document_checks_recheck.json
git diff --check
```

Audits require a new output directory and validate the named runs within `--results`; they do not silently score newly named reproductions. Historical mode checks source fingerprints against the recorded Git revision; `--current` checks present files and the library/JSON agreement. `review_checks.py` verifies the saved preservation inventory without changing old evidence. JUnit verdicts govern simulation, SBY status governs formal. Mutation classification requires recognized checker assertions for all failed tests, with source locations/messages; unrelated assertions, exceptions, timeouts and build failures are rejected. Mutation commands reuse the unchanged course scorer and capture adapter. Each simulation has a 60-second bound; formal commands 120 seconds; matrix outer bound 1,200 seconds. Allow at least 1,200 seconds for an external call around a matrix. Full logs remain on disk; no detection times or missing tier definitions are invented.

## Configuration and measurement boundaries

- `SEED` default `0xC0FFEE`, parsed base 0; runner `--seed` sets it and cocotb RANDOM_SEED. PyVSC has object-local RandState and Python mismatch-bit selection has a separate seeded RNG.
- `STEPS` default 1024, runner `--steps`; exactly this many random transactions including reset on each 1024th draw. No budget-dependent drain or postamble.
- `GATE_DIRECTED=0`, runner `--directed 0`, skips the added directed test. For the study's random-only ablation also use `--modules test_final` to remove smoke.
- `GATE_RUN_DIR` identifies the per-run output. Each Coverage and scoreboard instance starts fresh. Explicit combined reports merge only the two clean instrumented scopes; mutation scopes are separate.
- The 354 directed sampled edges exclude startup reset and three explicit subcycle samples; smoke's fixed 200 random keys remain constant directed-reference work, outside STEPS and the instrumented denominator.
- Per-bin arrays follow vplan bin order; grant/key labels are locked/wrong=0, unlocked/matching=1. Cross index is first-axis index times second-axis size plus second-axis index. `first_hit` is one-based sampled edge within the named scope.
- Official cocotb-coverage CoverPoint/CoverCross decorators implement C1–C8 and X1–X4, with no ignored bins. Separate roots `gate_directed_0` and `gate_random_0` each contain the same 90-bin model; repeated instances use fresh suffixes. `coverage.yml` is exported by the library and contains these separately labeled scopes. Read the directed root as 90/90 and the random root as 84/90; do not add their denominators. `combined.json` remains the explicit 90-bin union. Per-scope `.yml` snapshots and structured JSON retain the library totals and bin-by-bin agreement.

`results/review/probe_v2` checks repeatability and nested prefixes at 32/64/128/256/512/1024 in separate processes. The simulation trace matches the historical/manual traces, probe and random-only trace. Q1 uses this same environment and runner; no full study has run and no reviewed study freeze exists yet. `results/review/REVIEW.md` records the focused comparison and exact validation commands.

## Files, provenance and limitations

The reconstructed instructor examples remain unchanged in `baseline/guide/`; their pin scheduling, small contract reference and PyVSC class-shaping approach are the foundation. `env/` replaces the global history/coverage hook with separate driver/monitor/scoreboard and instance-local 90-bin accounting. `test_final.py` replaces the four-step/2,000-draw example with the approved corner matrix and configurable random budget. `formal/` strengthens the guide properties and separates proof obligations; `mutants_mine.yaml` is an original nine-bug pool, not the guide's two examples. Supplied smoke, RTL, SPEC, released pool and shared harness are unchanged. Attribution is in `CONTRIBUTIONS.md` and `ai_log.md`; the development prompt is retained outside the submission directory.

The formal initial count is unconstrained and its shallow wrap cover does not prove reset-to-wrap reachability; simulation does exercise that path. Outputs during reset still follow key/payload because the specification resets the counter only. No physical timing, X/Z, side-channel or non-default-parameter sign-off is implied. Current instructions are root `AGENTS.md`; the missing guide ZIP and old harness metadata discrepancies are documented in baseline provenance.

## Early packaging and remaining grading work

```bash
python code/capstone/trojan/package.py --output code/capstone/trojan/dist/secure_gate_phase25_rebuild.zip --validate --validation-output code/capstone/trojan/results/package_phase25_rebuild
```

The refreshed early archive is `dist/secure_gate_phase25.zip`; use a new filename/output directory to rebuild it. The allowlist puts tests, helpers, documents, formal evidence, library-exported `coverage.yml` and `lint.log` at the correct ZIP paths; it excludes scratch/builds, caches, virtualenvs, prompts/transcripts, assignment PDFs and unrelated coursework. Validation extracts to dedicated project scratch and runs the exact archived tests. Mutation/formal automation requires this course repository's shared harness and existing tools; it does not package copies of shared infrastructure. An extracted ZIP can run direct make independently with those tools installed.

`SUBMISSION_STATUS.md` identifies unfinished final requirements: REPORT.pdf, the reviewed/frozen Q1 study and study.pdf/study.zip, actual hidden results, identity/course administration and human attestations. The initial ZIP is for **early evaluation**, not final-complete submission. Upload manually; nothing is uploaded automatically.
