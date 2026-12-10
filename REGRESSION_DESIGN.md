# Shared regression interface

Implemented by `regression.py`, `capture_phase2.py`, `probe.py` and `audit.py`. The baseline capture adapter is reused; no shared scorer/model was modified. `study/run_study.py` executes and audits the completed Q1 sweep around this frozen interface. Study revision, results and reproduction instructions are under `study/`; historical core measurements remain separate.

## Simulation contract

| Input | Planned default | Meaning |
|---|---|---|
| `SEED` | `0xC0FFEE` | integer parsed with base 0; seed Python, PyVSC initialization and cocotb RANDOM_SEED explicitly |
| `STEPS` | `1024` | number of random transactions, reset transactions included; excludes initialization and fixed directed tests |
| `GATE_RUN_DIR` | per-run project scratch directory | all coverage JSON/YAML, curve CSV and trace diagnostics; no cross-run file reuse |
| `GATE_DIRECTED` | `1` | final directed-corner test enabled; study ablation disables it with an explicitly recorded skip |
| `SIM`, `DUT`, `SIM_BUILD` | existing Makefile conventions | simulator, unmodified/mutated/negative RTL, unique build directory |

Top-level `test_final.py` holds directed and random cocotb entry points; helper modules under `env/` hold driver/monitor/scoreboard, stimulus and coverage. Smoke stays unchanged. The model computes expected grant/data and one eight-bit expected count; no internal RTL reads. Driver presents transactions; monitor reads actual pins/pre-edge outputs and settled post-edge count; scoreboard checks contract and updates reference. Coverage records observed inputs and reference pre-state, never simulator internal state.

Proposed CRV class weights: 40% exact key, 25% single-bit wrong, 15% 2–4-bit wrong, 15% broadly wrong (distance 5–31), 5% complement. Payload weights 20% zero, 20% all ones, 60% other. Keep legality separate from shaping. Within single-bit class, choose position uniformly. Reset on each 1,024th random transaction (index 1,023), so reset never depends on total requested budget and prefixes remain nested; directed tests cover all reset classes cheaply. Probe distributions; do not claim ideal probabilities without checking solver behavior. A prefix cannot depend on `STEPS`; avoid final drains or budget-dependent extra stimulus.

## Runner CLI

```text
python regression.py clean --seed 0xC0FFEE --steps 1024 --output results/run_name
python regression.py mutate --pool mutants_released.yaml --seed 0xC0FFEE --steps 1024 --output results/run_name
python regression.py negative --variant trojan --output results/trojan
python regression.py formal --output results/formal
```

These commands are executable. `lint` and `probe` modes additionally retain lint/constraint/prefix evidence. `--steps 0` supplies a fixed-directed reference. `--directed 0 --modules test_final` supplies the random-only ablation; the directed test is explicitly skipped, with no smoke. `study/run_study.py` calls this same CLI without duplicating the verification environment.

Each new output directory records command argv/cwd/environment overrides, UTC timestamp, wall limit/duration, source revision + dirty state + SHA-256 manifest, tool identities, JUnit, raw logs, original course JSON, coverage bins/denominators and stimulus checksum. Saved evidence cannot be overwritten. `MAKEFLAGS=MODULE=...` records module selection in the mutation command path; `capture_phase2.py` supplies unique `runs/coverage_NN` output directories. Full clean measurements remain separate from mutation-generated files.

Use the unmodified `craft_mutate` scorer and preserve its JSON schema. Sidecar rows correlate YAML order to run index, record JUnit tests/failures and wall seconds, and distinguish test-failed / expected counterexample / unexpected counterexample / compile error / infrastructure crash / timeout / incomplete results. The baseline capture adapter is reusable; extend it only if needed. A process return code of 0 is insufficient: Phase 1 observed both failed cocotb tests and expected formal FAIL with exit 0.

The August harness lacks November detection-time/tier/speed fields. Q1's required coverage and found/total are available. Keep missing fields null/unavailable; do not label elapsed wall time as detection time. If a newer official harness is obtained, test compatibility and record that source change before freezing. Do not silently fork shared course tools.

## Summaries and checks

- JSON coverage: each named point/cross's ordered bin hit counts, aggregate hit/total, first hit index and per-edge curve; aggregate fixed denominator 90; separate directed/random scopes and transaction counts. Bin order and cross flattening follow vplan/README. `audit.py` generates readable per-item totals and CSV/SVG convergence from the saved reports.
- CSV curve: random budget, per-cross hit/total, aggregate coverage, released/custom found/total, survivor IDs, infrastructure statuses and wall cost.
- Assertions: clean JUnit positive test counts, no errors; mutation rows validated against retained JUnit; no build/crash/timeout credited as genuine checker detections; counterexample decoding checked against violated property.
- Fresh-process coverage per run, reset previous-state tracking per test. Merge directed/random counts only by an explicit union from their identified reports.
- Use Icarus for rapid grading-equivalent iteration, Verilator for lint. Formal is a separate strategy and does not change simulation found/total.
