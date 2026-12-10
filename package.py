"""Build an allowlisted early Gradescope ZIP and optionally test the extracted archive."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time
import xml.etree.ElementTree as ET
import zipfile

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--validate', action='store_true')
    parser.add_argument('--validation-output', type=Path, default=HERE / 'results/package_v1')
    args = parser.parse_args()
    output = args.output.resolve()
    assert not output.exists(), 'Refusing to overwrite an archive'
    output.parent.mkdir(parents=True, exist_ok=True)
    names = ['Makefile', 'test_smoke.py', 'test_final.py', 'mutants_released.yaml', 'mutants_mine.yaml',
             'secure_gate_clean.sv', 'secure_gate_trojan.sv', 'SPEC.md', 'lint_waivers.vlt',
             'vplan.md', 'closure.md', 'FINDINGS.md', 'strategies.md', 'proofs.md', 'README.md',
             'CONTRIBUTIONS.md', 'ai_log.md', 'SUBMISSION_STATUS.md', 'REGRESSION_DESIGN.md',
             'regression.py', 'probe.py', 'capture_phase2.py', 'audit.py', 'package.py', 'review_checks.py',
             'baseline/capture_mutations.py', 'baseline/PROVENANCE.md',
             'baseline/evidence/phase1_complete/environment.json',
             'baseline/evidence/phase1_complete/SUMMARY.md']
    sources = {name: HERE / name for name in names}
    for directory in ('env', 'formal'):
        for path in (HERE / directory).rglob('*'):
            if path.is_file() and path.suffix in ('.py', '.sv', '.sby'):
                sources[str(path.relative_to(HERE))] = path
    evidence_dirs = ('clean_v1', 'directed_only_v1', 'random_only_v1', 'released_v1', 'custom_v1',
                     'formal_v1', 'formal_v2', 'lint_v1', 'probe_v2', 'trojan_v1',
                     'manual_clean', 'manual_released', 'manual_custom', 'manual_formal',
                     'manual_lint', 'manual_probe', 'review', 'audit_phase25')
    for directory in evidence_dirs:
        for path in (HERE / 'results' / directory).rglob('*'):
            if path.is_file() and not any(part in ('scratch', '__pycache__') for part in path.parts):
                sources[str(path.relative_to(HERE))] = path
    for path in (HERE / 'results').glob('*'):
        if path.is_file() and path.suffix in ('.json', '.md', '.csv', '.svg', '.log'):
            sources[str(path.relative_to(HERE))] = path
    sources['coverage.yml'] = HERE / 'results/review/clean_v1/coverage.yml'
    sources['lint.log'] = HERE / 'results/review/lint_v1/lint.log'
    assert all(path.is_file() for path in sources.values())
    assert not any('prompt' in name.lower() or name.endswith('.pdf.txt') for name in sources)
    manifest = {name: hashlib.sha256(path.read_bytes()).hexdigest() for name, path in sorted(sources.items())}
    content = json.dumps({'purpose': 'early evaluation; not reviewed Q1 freeze or final-complete submission',
                          'missing_final_artifacts': ['REPORT.pdf', 'study.pdf', 'study.zip'],
                          'sha256': manifest}, indent=2, sort_keys=True).encode() + b'\n'
    with zipfile.ZipFile(output, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
        for name, path in sorted(sources.items()):
            info = zipfile.ZipInfo(name, date_time=(2026, 12, 10, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, path.read_bytes())
        info = zipfile.ZipInfo('PACKAGE_MANIFEST.json', date_time=(2026, 12, 10, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        archive.writestr(info, content)
    digest = hashlib.sha256(output.read_bytes()).hexdigest()
    summary = {'archive': str(output), 'sha256': digest, 'files': len(sources) + 1,
               'bytes': output.stat().st_size, 'missing_final_artifacts': ['REPORT.pdf', 'study.pdf', 'study.zip']}
    if args.validate:
        out = args.validation_output.resolve()
        out.mkdir(parents=True, exist_ok=False)
        stage = out / 'scratch/extracted'
        stage.mkdir(parents=True)
        with zipfile.ZipFile(output) as archive:
            assert {'test_smoke.py', 'test_final.py', 'env/gate_env.py', 'lint.log'} <= set(archive.namelist())
            for name, expected in manifest.items():
                assert hashlib.sha256(archive.read(name)).hexdigest() == expected
            archive.extractall(stage)
        command = ['make', '-s', 'SIM=icarus', f'SIM_BUILD={out / "scratch/build"}',
                   f'COCOTB_RESULTS_FILE={out / "results.xml"}']
        env = dict(os.environ, GATE_RUN_DIR=str(out / 'scratch/coverage'), SEED='0xC0FFEE', STEPS='1024',
                   GATE_DIRECTED='1', RANDOM_SEED='12648430', PYTHONHASHSEED='0', COCOTB_ANSI_OUTPUT='0')
        start = time.monotonic()
        p = subprocess.run(command, cwd=stage, env=env, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, text=True, timeout=60)
        (out / 'simulation.log').write_text(p.stdout)
        tests = list(ET.parse(out / 'results.xml').getroot().iter('testcase'))
        bad = sum(t.find('failure') is not None or t.find('error') is not None for t in tests)
        summary['validation'] = {'command': command, 'cwd': str(stage), 'timeout': 60,
                                  'wall_seconds': time.monotonic() - start, 'returncode': p.returncode,
                                  'tests': len(tests), 'bad': bad}
        (out / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
        assert p.returncode == 0 and len(tests) == 4 and bad == 0
    output.with_suffix('.zip.json').write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps(summary, sort_keys=True))


if __name__ == '__main__':
    main()
