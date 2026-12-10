# Worked-baseline provenance and compatibility

## Sources and reconstruction

The local course packet is revision `8b9d934` (August 31, 2026, as supplied in the project brief). The controlling final packet is revision nov17 (November 17); the Track C guide is revision nov16 (November 16). The graduate packet identifies itself as `1999190+dirty`, October 21. PDFs and their existing text extractions are under repository-root `instructions/`; baseline manifests fingerprint both.

The companion `final-guide-track-c-files.zip` was unavailable according to the project brief. `guide/` reconstructs the printed instructor examples, attributed to **CRAFT V&V, Track C field guide**, CC BY-SA 4.0 text / MIT code as identified in the guide footer. These are instructor examples transcribed with AI assistance, not original student-designed verification. No course RTL or specification was recreated or changed.

| Artifact | Printed source | Reconstruction/adaptation |
|---|---|---|
| `guide/Makefile` | §1 and supplied track Makefile | Isolated equivalent with MODULE including both tests; library path comes from runner |
| `guide/env/gate_env.py` | §3, pp. 2–3 | Restored Python indentation; retained timing, initial-only reset, modulo counter and checks |
| `guide/env/stimulus.py`, `probe.py` | §4, pp. 3–4 | Restored indentation; retained RIGHT/OTHER, weighting and seed; omitted probe's unnecessary relative sys.path insertion |
| `guide/env/coverage.py` | §5, p. 5 | Retained eight-bin model, four-cell cross and global previous key |
| `guide/test_final.py` | §§3,5, pp. 3,5–6 | Combined imports; retained 4 fixed + 2,000 random steps, default seed and 200-step mix changes |
| `guide/mutants_mine.yaml` | §6, pp. 6–7 | Both printed example mutations; description explicitly identifies instructor provenance |
| `guide/lint_waivers.vlt` | §7, p. 7 | Same two filename waivers and specification-based reason |
| `guide/formal/gate_props.sv`, `gate.sby` | §8, pp. 8–9 | Same assertions, history state, depth 10, three tasks, engines and expectation settings |
| Staged `my_backdoor.sv` | §8, p. 9 | Runner applies the printed single-line change to a scratch copy of supplied clean RTL |

Comments/docstrings are shortened and long assertions reformatted without changing the printed behavior. `env/__init__.py` is empty as instructed. The original smoke module is copied byte-for-byte into the scratch guide bench. The actual track Makefile remains the original smoke-only baseline during Phase 1. MODULE overrides for the guide-only experiment are carried via `MAKEFLAGS` to the course harness's make subprocesses; its two-test clean baseline confirms smoke was omitted.

Optional §9 SVA files and SVA/Verilator mutation experiments were reviewed but are not reconstructed: the selected strategies are constrained random and formal, and §§1–8 provide the worked baseline needed for them. The six Yours items, including the conditional SVA comparison, are all tracked in `../PHASE1_REQUIREMENTS.md`.

## August/November differences

- Supplied ports, parameter defaults, RTL replacement strings, seven released mutations, two smoke tests and Makefile DUT override are compatible with the guide. Distinct scratch build paths prevent stale clean/trojan executables.
- Local `craft_mutate` JSON has `found`, `total`, `percent`, `threshold`, `pass`, and mutation rows with `id/found/why/desc`. It has **no tier, detection time, detection speed, or simulated-baseline-duration fields**. The shared harness is unchanged. `capture_mutations.py` wraps its functions only to retain full output, original JUnit files, parsed verdicts and elapsed wall time; scoring still uses the course implementation.
- The local `CONVENTIONS.md` contains **no hidden-tier definitions**, despite the November packets referring to them. Do not invent tier labels for custom bugs; obtain current definitions if tier reporting is needed. Hidden scores/speed require student Gradescope results.
- November removes staged M1–M4 requirements, the recorded demo, the forced Lecture-method rule, and the fixed 90% grading threshold. The harness's printed 90% default is not the current hidden grading contract.
- Actual tools are newer than the guide's Icarus 12.0 / Verilator 5.020 stack; saved outputs report Icarus 13.0 and Verilator 5.050. Both measured probe counts and the 1,031 unlocked random steps match the guide here. This is observed compatibility, not a promise across tool versions.
- `sby --version` returns `unknown SBY version`; formal tasks work. Record executable identity separately rather than inventing a release number.
- Verilator 5.050 prints an informational build report after waived lint. Zero diagnostics, rather than empty stdout, is the correct clean criterion on this version.
- The active Python executable resolves through the previously working course worktree's virtualenv path (see `environment.json`). It was used as inherited, without installing or upgrading packages or editing that worktree.
- At Phase 1 start there was no root instruction file or pre-existing final-project handoff; instructions were read from the then-current template location, and Project 1's handoff was consulted without modification. Current instructions have since moved to root `AGENTS.md`; the current final-project handoff is root `HANDOFF.md`.

## Evidence boundaries

`evidence/phase1/` is an interrupted first attempt: the outer tool call stopped at 120 seconds during the guide-only mutation matrix. It contains valid earlier outputs but no complete matrix or phase-completion claim. `evidence/phase1_complete/` is the authoritative full run, completed with a 600-second outer limit, 60-second mutation-case limits, and 120-second other-command limits. No interrupted case is scored as a detected bug.

`environment.json` records invocation HEAD plus uncommitted-source SHA-256 hashes, so the source version does not rely on HEAD alone. Builds and generated mutant RTL remain under ignored per-run `scratch/`; raw logs, JUnit, JSON, coverage, curves, proof statuses and counterexample traces are retained outside scratch. `trace*.vcd.txt` preserves VCD text despite the repository-wide waveform ignore rule. Do not include scratch or redundant baseline tests in a final grading zip.

Evidence-local Git attributes disable whitespace diagnostics only for raw `.log` files, preserving simulator trailing spaces and blank final lines verbatim rather than editing evidence to satisfy source-format checks.
