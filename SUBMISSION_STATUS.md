# Submission status — secure_gate

Final reports and the complete core package are prepared for manual review and
submission. No final transfer, push or upload is claimed. The technical core
verdict is GO with waivers for the supplied clean default design only; the
planted Trojan is rejected.

The frozen suite earned 10/10 autograder credit on Gradescope submission
455478228: clean 4/4, released 7/7, hidden 18/20 (standard 8/8, hard 8/8,
very hard 2/4). The successful private snapshot is `100ea5c`; development freeze
is `d4ef1b6`, tag `q1-verification-freeze`. Hidden survivor causes are unknown.
The earlier file-limit rejection is not a mutation measurement.

## Final deliverables

Paths are relative to the development repository root:

- Core report: `code/capstone/trojan/REPORT.pdf` (at most four pages), with
  `REPORT.tex`, `build_report.py`, `results/report/dashboard.tex` and `build.json`.
- Graduate paper: `code/capstone/trojan/study/study.pdf`, four IEEE body pages
  plus one references page. Archive: `code/capstone/trojan/study/study.zip`.
  Current sizes/hashes and layout checks: `study/archive.json`, `build.json` and
  `archive_validation.json`. The study has 39 completed clean/pool runs across
  13 cells; final validation replays saved evidence without repeating that matrix.
- Complete core archive: `code/capstone/trojan/dist/final.zip`. Inventory, size,
  hash and extracted four-test verdict: `dist/final.zip.json` and
  `results/package_final/summary.json`; independent manifest/frozen-source check:
  `results/package_checks_final.json`.

The core final plan has 132 files including the manifest, below the confirmed
400-file / 25 MB limits. The separate graduate archive is not a Gradescope
core upload. Historical experiments remain preserved in the development tree.

## Build and validation commands

From the full development repository, in the existing Nix environment:

```bash
source .venv/bin/activate
python code/capstone/trojan/build_report.py
python code/capstone/trojan/audit.py --source-revision 194ac74 \
    --results code/capstone/trojan/results/review \
    --output code/capstone/trojan/results/final_audit_saved
python code/capstone/trojan/study/run_study.py --audit-only --build
python code/capstone/trojan/study/validate_archive.py --stage code/capstone/trojan/study/scratch/archive_replay_final
python code/capstone/trojan/package.py --kind final \
    --output code/capstone/trojan/dist/final.zip --validate \
    --validation-output code/capstone/trojan/results/package_final
python code/capstone/trojan/check_package.py \
    --archive code/capstone/trojan/dist/final.zip \
    --validation-output code/capstone/trojan/results/package_final \
    --output code/capstone/trojan/results/package_checks_final.json
```

Archive, stage and validation paths must be fresh on subsequent runs. Final
mode validates the report, inventory, root cocotb test discovery and direct
extracted `make` execution. In an extracted core archive use the course
environment and `make -s SIM=icarus`; development regression/audit/report commands
require the full checkout, course helpers and Git metadata. The study README
gives explicit extracted-archive saved-evidence replay instructions and its
genuine freeze-tag prerequisite.

## Manual transfer and upload

Run these yourself from `craft-vv-final` after reviewing the reports and saved
validation. Confirm `../secure-gate-submission` has no uncommitted or untracked
work, the branch name is unused, and `autograder-preview` is the intended base.
The removal below affects only tracked snapshot files in that sibling repository.

```bash
git -C ../secure-gate-submission status --short --branch
git -C ../secure-gate-submission switch -c final-submission autograder-preview
git -C ../secure-gate-submission rm -r -- .
unzip code/capstone/trojan/dist/final.zip -d ../secure-gate-submission
git -C ../secure-gate-submission add -- .
git -C ../secure-gate-submission diff --cached --stat
git -C ../secure-gate-submission diff --cached
git -C ../secure-gate-submission status --short
git -C ../secure-gate-submission log --oneline -10
git -C ../secure-gate-submission commit -m "Prepare final secure_gate submission"
git -C ../secure-gate-submission push -u origin final-submission
```

Select that repository/branch in Gradescope, or upload `dist/final.zip` manually.
The last upload is graded. Upload `study/study.pdf` and `study/study.zip`
separately to the EEE 5703 Graduate Study assignment on Webcourses.

## Remaining student and administrative actions

Christopher Solanilla's identity is confirmed. The contribution template includes
the required NID; no UCF ID is required by the current packets or that template.
The student's independent graduate saved-evidence audit/build and PDF/ZIP checks
are recorded in CONTRIBUTIONS.md; this was not a fresh simulation matrix.

Review the final reports, scientific conclusions, waivers, contribution record
and rendered documents. Complete applicable human attestations personally.
Confirm individual-work/group administration with the course (the packet
normally specifies teams), graduate Q1 question-post status and peer-evaluation
applicability. No approval, question submission or attestation is inferred.
Overflow remains provisional modulo 256; physical/parameter assurance and the
two unknown hidden survivors remain limitations. Final submission is pending
these manual actions, transfer and upload.
