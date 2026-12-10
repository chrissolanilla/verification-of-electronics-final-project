# secure_gate — Hardware Security Verification

The access gate releases an eight-bit payload only when a 32-bit key matches
EXPECTED_KEY. Verification checks authorization, masking, synchronous reset and
the access counter with cocotb, PyVSC, cocotb-coverage and SymbiYosys.

## Run this snapshot

Activate the course cocotb environment, then run from this directory:

```bash
make -s SIM=icarus
SEED=0xC0FFEE STEPS=1024 GATE_RUN_DIR=run_output make -s SIM=icarus
```

The default Makefile discovers `test_smoke.py` and `test_final.py` at the root.
Helpers live in `env/`; `env/gate_env.py` separates driver, monitor and independent
scoreboard. Directed tests exercise comparator bits, payloads, reset priority,
counter boundaries and subcycle combinational behavior. The random generator
uses fixed nested prefixes. Configuration is SEED=0xC0FFEE, STEPS=1024 and
GATE_DIRECTED=1; outputs go to GATE_RUN_DIR (default run_output).

## Results and interpretation

Clean simulation passes 4/4. Directed and combined coverage are 90/90;
random coverage is 84/90. `coverage.yml` has separate directed/random 90-bin
scopes; their union is 90 bins, not 180. `lint.log` records the filename warnings
waived by `lint_waivers.vlt`. Released simulation finds 7/7 and custom simulation
8/9. Formal exposes the custom arbitrary-key backdoor that simulation misses.
Gradescope submission 455478228 earned 10/10 autograder credit with 18/20 hidden:
standard 8/8, hard 8/8, very hard 2/4. Its clean baseline passed 4/4; released 7/7
was independently confirmed. Remote speed was 74.1/100, ungraded; median first
failure 2.3 us simulated, clean runtime 16.0 us simulated / 20.8 s wall-clock.
The two hidden survivors' implementations and causes are unknown.

Coverage classes do not enumerate every key or history. Overflow is provisionally
modulo 256; non-default parameters, X/Z behavior, physical transients and side
channels are outside the assurance claim. Read `vplan.md`, `closure.md`,
`FINDINGS.md`, `strategies.md` and `proofs.md` for traceability and limitations.

## Snapshot contents and reproduction scope

`PACKAGE_MANIFEST.json` identifies preview versus final contents and fingerprints.
A preview carries the working testbench and documentation for autograder checks;
it is not a complete final submission. A final snapshot additionally includes
REPORT.pdf, REPORT.tex and selected raw coverage, mutation, formal and lint
evidence under results/. It is refused by the packager until the report exists.
The graduate study is a separate Webcourses deliverable.

This is a snapshot of the track directory, not the complete development
repository. Historical paths mentioned in the technical documents are evidence
references in that repository; only the manifest's selected evidence is included.
Development-root regression and audit commands require the full course checkout,
its code/lib tools and Git metadata. Use the direct make command above here.
The snapshot Makefile also needs the standard cocotb simulator makefiles.
`build_report.py` is provided as report-build source; it also requires the full
development repository, Git and LaTeX tools. The ready-built REPORT.pdf and its
generated dashboard/build record are included in the final snapshot.

## Starter and guide provenance

RTL, SPEC, `test_smoke.py` and the released pool are retained unchanged. The
Makefile's MODULE selects smoke and final tests. The printed guide examples were
reconstructed in the development repository because the guide ZIP was unavailable;
the current `test_final.py`, `env/` and `probe.py` replace those examples with the
expanded contract, generator and 90-bin model. The custom pool and `formal/` extend
the examples to nine faults and full-contract BMC/induction/cover tasks. Optional
simulation SVA and pyuvm examples are not selected strategies. Baseline provenance
and historical examples remain in the full repository, outside this snapshot.

The supplied RTL, SPEC, smoke tests and released mutations are instructor
material. Expanded verification and automation are AI-assisted; the student's
design choices, review, independent validation and packaging work are recorded
in `CONTRIBUTIONS.md` and `ai_log.md`. Human attestations remain for the student.
