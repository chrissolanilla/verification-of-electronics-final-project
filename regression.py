"""Bounded shared core/study runner; refuse to overwrite saved evidence."""
import argparse
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + '\n')


def junit(path):
    tests = list(ET.parse(path).getroot().iter('testcase'))
    return {'tests': len(tests), 'bad': sum(t.find('failure') is not None or t.find('error') is not None for t in tests),
            'skipped': sum(t.find('skipped') is not None for t in tests)}


def combine(out):
    reports = [json.loads(p.read_text()) for p in [out / 'directed.json', out / 'random.json'] if p.exists()]
    assert reports
    bins = {}
    for name, values in reports[0]['bins'].items():
        counts = [0] * len(values)
        for report in reports:
            for index, count in enumerate(report['bins'][name]):
                counts[index] += count
        bins[name] = counts
    result = {'bins': bins, 'hit': sum(sum(n > 0 for n in b) for b in bins.values()), 'total': 90,
              'scopes': {p.stem: json.loads(p.read_text())['hit'] for p in
                         [out / 'directed.json', out / 'random.json'] if p.exists()},
              'holes': {k: [i for i, n in enumerate(v) if not n] for k, v in bins.items() if 0 in v}}
    save(out / 'combined.json', result)
    return result


def detection_assertions(xml_path, log_path):
    """Require every failed test to end at a recognized DUT-behavior checker."""
    verdict = junit(xml_path)
    messages = []
    text = log_path.read_text()
    for traceback in text.split('Traceback (most recent call last):')[1:]:
        locations = re.findall(r'File "([^"]+)", line \d+, in (\w+)', traceback)
        failure = re.search(r'AssertionError: ([^\n]+)', traceback)
        assert locations and failure, 'Non-checker exception in mutation run'
        filename, function = locations[-1]
        message = failure[1]
        if filename.endswith('/env/gate_env.py'):
            assert function in ('combinational', 'edge')
            assert re.match(r'F[123](?:/F[46])*(?: key=| count=| synchronous)', message)
        else:
            assert filename.endswith('/test_smoke.py')
            assert function in ('test_security_property', 'test_access_count')
            assert message.startswith((
                'gate unlocked on wrong key ', 'data leaked ', 'leak on random wrong key ',
                'correct key did not unlock', 'data_out ', 'count ', 'count advanced ',
            ))
        messages.append(message)
    assert len(messages) == verdict['bad'], 'JUnit/recognized checker failure mismatch'
    return messages


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['clean', 'mutate', 'negative', 'formal', 'lint', 'probe'])
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--seed', type=lambda x: int(x, 0), default=0xC0FFEE)
    parser.add_argument('--steps', type=int, default=1024)
    parser.add_argument('--pool', type=Path, default=HERE / 'mutants_released.yaml')
    parser.add_argument('--directed', type=int, choices=[0, 1], default=1)
    parser.add_argument('--modules', default='test_smoke,test_final')
    parser.add_argument('--variant', choices=['trojan'], default='trojan')
    args = parser.parse_args()
    assert args.steps >= 0
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    scratch = out / 'scratch'
    scratch.mkdir()
    env = dict(os.environ, PYTHONPATH=str(ROOT / 'code/lib'), TMPDIR=str(scratch),
               PYTHONHASHSEED='0', RANDOM_SEED=str(args.seed), SEED=hex(args.seed),
               STEPS=str(args.steps), GATE_DIRECTED=str(args.directed), GATE_RUN_DIR=str(out),
               COCOTB_ANSI_OUTPUT='0')
    records = []

    def run(label, command, cwd=HERE, timeout=120):
        start = time.monotonic()
        try:
            p = subprocess.run([str(c) for c in command], cwd=cwd, env=env,
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=timeout)
            text, rc, timed_out = p.stdout, p.returncode, False
        except subprocess.TimeoutExpired as error:
            text = error.stdout or b''
            if isinstance(text, bytes):
                text = text.decode(errors='replace')
            rc, timed_out = None, True
        (out / f'{label}.log').write_text(text)
        row = dict(label=label, command=[str(c) for c in command], cwd=str(cwd),
                   timeout=timeout, returncode=rc, timed_out=timed_out, wall_seconds=time.monotonic() - start)
        records.append(row)
        save(out / 'commands.json', records)
        assert not timed_out, label
        return row

    sources = [p for p in HERE.rglob('*') if p.is_file() and
               not any(part in p.relative_to(HERE).parts for part in
                       ('baseline', 'results', 'scratch', '__pycache__', 'run_output', 'dist', 'sim_build'))
               and p.suffix in ('.py', '.sv', '.sby', '.yaml', '.vlt')]
    sources += [HERE / 'Makefile', ROOT / 'code/lib/craft_mutate/mutate.py']
    metadata = {'utc': datetime.now(timezone.utc).isoformat(), 'argv': sys.argv,
                'python': sys.version, 'executable': sys.executable, 'prefix': sys.prefix,
                'revision': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
                'status': subprocess.check_output(['git', 'status', '--short'], cwd=ROOT, text=True),
                'environment': {k: env[k] for k in ('SEED', 'STEPS', 'RANDOM_SEED', 'GATE_DIRECTED',
                                'GATE_RUN_DIR', 'PYTHONHASHSEED', 'PYTHONPATH', 'TMPDIR')},
                'packages': {p: importlib.metadata.version(p) for p in ('cocotb', 'pyvsc', 'cocotb-coverage', 'PyYAML')},
                'source_sha256': {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}}
    metadata['tools'] = {}
    for tool in ('python', 'iverilog', 'verilator', 'yosys', 'sby', 'z3', 'make', 'cocotb-config'):
        path = Path(shutil.which(tool)).resolve()
        metadata['tools'][tool] = {'path': str(path), 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}
    save(out / 'environment.json', metadata)
    result = {}
    if args.mode in ('clean', 'negative'):
        command = ['make', '-s', '-C', HERE, 'SIM=icarus', f'SIM_BUILD={scratch / "build"}',
                   f'COCOTB_RESULTS_FILE={out / "results.xml"}', f'MODULE={args.modules}']
        if args.mode == 'negative':
            command.append(f'DUT={HERE / "secure_gate_trojan.sv"}')
        row = run('simulation', command, timeout=60)
        result = junit(out / 'results.xml') | {'wall_seconds': row['wall_seconds']}
        assert result['tests'] > 0
        assert (result['bad'] == 0) == (args.mode == 'clean')
        if args.mode == 'clean':
            result['coverage'] = combine(out)
    elif args.mode == 'mutate':
        env['MAKEFLAGS'] = f'MODULE={args.modules}'
        run('mutations', [sys.executable, HERE / 'capture_phase2.py', out / 'runs', '--tb', HERE,
                         '--sim', 'icarus', '--pool', args.pool.resolve(), '--dut-dir', HERE,
                         '--timeout', '60', '--json', out / 'course.json'], timeout=1200)
        result = json.loads((out / 'course.json').read_text())
        runs = json.loads((out / 'runs/runs.json').read_text())
        assert runs[0]['bad'] == 0 and runs[0]['tests'] > 0
        assert len(runs) == result['total'] + 1
        for index, (mutant, observed) in enumerate(zip(result['mutants'], runs[1:], strict=True), 1):
            parsed = junit(out / f'runs/run_{index:02d}.junit.xml')
            assert parsed['tests'] == observed['tests'] and parsed['bad'] == observed['bad']
            assert not observed['timed_out'] and observed['tests'] > 0
            assert mutant['why'] in ('passed', 'test-failed')
            assert mutant['found'] == (observed['bad'] > 0)
            mutant['detection_assertions'] = detection_assertions(
                out / f'runs/run_{index:02d}.junit.xml',
                out / f'runs/run_{index:02d}.log',
            )
        result['survivors'] = [r['id'] for r in result['mutants'] if not r['found']]
        result['tiers'] = result['detection_speed'] = None
    elif args.mode == 'lint':
        for variant in ('clean', 'trojan'):
            source = HERE / f'secure_gate_{variant}.sv'
            raw = run(f'{variant}_raw', ['verilator', '--lint-only', '-Wall', '--top-module', 'secure_gate', source])
            waived = run(f'{variant}_waived', ['verilator', '--lint-only', '-Wall', '--top-module', 'secure_gate', HERE / 'lint_waivers.vlt', source])
            assert raw['returncode'] == 1 and waived['returncode'] == 0
            text = (out / f'{variant}_raw.log').read_text()
            assert text.count('%Warning-') == 1 and '%Warning-DECLFILENAME' in text
            result[variant] = {'raw_warnings': 1, 'waived_warnings': 0}
        (out / 'lint.log').write_text(''.join((out / f'{v}_raw.log').read_text() for v in ('clean', 'trojan')))
    elif args.mode == 'probe':
        traces = []
        for label, budget in [('short', 32), ('repeat', 32), ('long', 64),
                              ('b128', 128), ('b256', 256), ('b512', 512), ('full', args.steps)]:
            row = run(label, [sys.executable, HERE / 'probe.py', '--seed', hex(args.seed), '--steps', budget, '--trace'])
            assert row['returncode'] == 0
            traces.append(json.loads((out / f'{label}.log').read_text()))
        assert traces[0]['transactions'] == traces[1]['transactions'] == traces[2]['transactions'][:32]
        for short, long in zip(traces[2:-1], traces[3:]):
            assert short['transactions'] == long['transactions'][:short['steps']]
        result = {'repeatable': True, 'prefix_budgets': [32, 64, 128, 256, 512, args.steps],
                  'distribution': {k: v for k, v in traces[-1].items() if k != 'transactions'}}
    elif args.mode == 'formal':
        stage = scratch / 'formal'
        shutil.copytree(HERE / 'formal', stage)
        for variant in ('clean', 'trojan'):
            shutil.copy2(HERE / f'secure_gate_{variant}.sv', scratch)
        pool = yaml.safe_load((HERE / 'mutants_mine.yaml').read_text())
        mutation = next(m for m in pool['mutants'] if m['id'] == 'arbitrary_backdoor')
        source = (HERE / 'secure_gate_clean.sv').read_text()
        assert source.count(mutation['find']) == 1
        (scratch / 'arbitrary_backdoor.sv').write_text(source.replace(mutation['find'], mutation['replace']))
        for task in ('clean_bmc', 'clean_prove', 'clean_cover', 'trojan_bmc', 'trojan_p3', 'mine_bmc', 'mine_p3'):
            row = run(task, ['sby', '-f', 'gate.sby', task], cwd=stage)
            work = stage / f'gate_{task}'
            verdict = (work / 'status').read_text().split()[0]
            expected = 'FAIL' if task in ('trojan_bmc', 'mine_bmc') else 'PASS'
            saved = out / task
            saved.mkdir()
            for name in ('status', 'logfile.txt'):
                shutil.copy2(work / name, saved)
            for path in (work / 'engine_0').glob('trace*'):
                if path.is_file():
                    shutil.copy2(path, saved / (path.name + ('.txt' if path.suffix == '.vcd' else '')))
            result[task] = {'verdict': verdict, 'expected': expected}
            save(out / 'summary.json', result)
            assert verdict == expected, (task, verdict)
    save(out / 'summary.json', result)
    print(json.dumps({k: v for k, v in result.items() if k not in ('coverage', 'mutants')}, sort_keys=True))
    if 'coverage' in result:
        print(f"coverage {result['coverage']['hit']}/90; scopes={result['coverage']['scopes']}")


if __name__ == '__main__':
    main()
