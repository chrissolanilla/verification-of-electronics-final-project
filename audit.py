"""Audit saved core evidence and generate the measured dashboard and convergence artifacts."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
from regression import HERE, ROOT, detection_assertions, junit, save
import yaml


def load(path):
    return json.loads(path.read_text())


def coverage(path):
    report = load(path)
    assert sum(map(len, report['bins'].values())) == 90
    assert report['hit'] == sum(sum(n > 0 for n in b) for b in report['bins'].values())
    if 'first_hit' in report:
        for name, counts in report['bins'].items():
            for count, first in zip(counts, report['first_hit'][name], strict=True):
                assert (first is None) == (count == 0)
                assert first is None or 1 <= first <= report['samples']
        traffic = sum(report['bins']['C1'])
        reset = sum(report['bins']['C7'])
        assert traffic + reset == report['samples']
        for name in ('C3', 'C4', 'C5', 'C6', 'X1', 'X2', 'X4'):
            assert sum(report['bins'][name]) == traffic
        assert sum(report['bins']['C8']) == sum(report['bins']['X3']) == reset
        assert len(report['curve']) == report['samples']
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--results', type=Path, default=HERE / 'results')
    parser.add_argument('--current', action='store_true', help='Compare manifests to current files')
    parser.add_argument('--source-revision', default='1daded7', help='Historical source revision')
    parser.add_argument('--output', type=Path, default=HERE / 'results/audit_phase25')
    args = parser.parse_args()
    base = args.results.resolve()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    rows = []
    for name, expected_bad in [('clean_v1', 0), ('directed_only_v1', 0), ('random_only_v1', 0), ('trojan_v1', 1)]:
        report = load(base / name / 'summary.json')
        assert junit(base / name / 'results.xml')['bad'] == report['bad'] == expected_bad
        rows.append((name, report['tests'], report['bad'], report['wall_seconds']))
    clean = base / 'clean_v1'
    directed, random = coverage(clean / 'directed.json'), coverage(clean / 'random.json')
    combined = coverage(clean / 'combined.json')
    assert directed['hit'] == combined['hit'] == 90
    assert coverage(base / 'directed_only_v1/directed.json')['bins'] == directed['bins']
    assert coverage(base / 'random_only_v1/random.json')['bins'] == random['bins']
    assert load(base / 'random_only_v1/stimulus.json') == load(clean / 'stimulus.json')
    assert load(base / 'probe_v2/full.log')['transactions'] == load(clean / 'stimulus.json')['transactions']
    first_close = max(first for values in directed['first_hit'].values() for first in values)
    # Do not modify or rerun the saved baseline; verify its tracked files remain byte-identical.
    changed = subprocess.check_output(['git', 'diff', 'b978d5b', '--',
                                      'code/capstone/trojan/baseline/evidence'], cwd=ROOT, text=True)
    assert not changed
    immutable = load(HERE / 'baseline/evidence/phase1_complete/environment.json')['source_sha256']
    for name in ('SPEC.md', 'test_smoke.py', 'secure_gate_clean.sv', 'secure_gate_trojan.sv', 'mutants_released.yaml'):
        path = HERE / name
        assert hashlib.sha256(path.read_bytes()).hexdigest() == immutable[str(path.relative_to(ROOT))]
    matrix = {}
    for name in ('released_v1', 'custom_v1'):
        result = load(base / name / 'course.json')
        observed = load(base / name / 'runs/runs.json')
        assert observed[0]['bad'] == 0 and observed[0]['tests'] == 4
        for index, row in enumerate(result['mutants'], 1):
            actual = junit(base / name / f'runs/run_{index:02d}.junit.xml')
            assert actual['tests'] == 4 and actual['bad'] == observed[index]['bad']
            assert row['found'] == (actual['bad'] > 0)
            assert row['why'] == ('test-failed' if row['found'] else 'passed')
            assert not observed[index]['timed_out']
            if row['found']:
                detection_assertions(
                    base / name / f'runs/run_{index:02d}.junit.xml',
                    base / name / f'runs/run_{index:02d}.log',
                )
        assert result['found'] == sum(m['found'] for m in result['mutants'])
        matrix[name] = {'found': result['found'], 'total': result['total'],
                        'survivors': [m['id'] for m in result['mutants'] if not m['found']]}
    formal = load(base / 'formal_v2/summary.json')
    for task, row in formal.items():
        assert (base / f'formal_v2/{task}/status').read_text().split()[0] == row['verdict'] == row['expected']
    for task in ('clean_prove', 'trojan_p3', 'mine_p3'):
        assert 'successful proof by k-induction' in (base / f'formal_v2/{task}/logfile.txt').read_text()
    decoded = {}
    for task, key in [('trojan_bmc', 0xDEADBEEF), ('mine_bmc', 0x13579BDF)]:
        text = (base / f'formal_v2/{task}/trace0_tb.v').read_text()
        got = int(re.search(r"PI_key = 32'b([01]+)", text)[1], 2)
        data = int(re.search(r"PI_data_in = 8'b([01]+)", text)[1], 2)
        assert got == key and data != 0
        log = (base / f'formal_v2/{task}/logfile.txt').read_text()
        for rule in ('p1_no_backdoor', 'p2_no_leak'):
            assert f'Assert failed in gate_props: {rule}' in log
        wave = (base / f'formal_v2/{task}/trace0.vcd.txt').read_text()
        scope, identifiers, values = [], {}, {}
        for line in wave.splitlines():
            words = line.split()
            if line.startswith('$scope'):
                scope.append(words[2])
            elif line.startswith('$upscope'):
                scope.pop()
            elif line.startswith('$var') and scope == ['gate_props']:
                identifiers[words[4]] = words[3]
            elif line.startswith('b') and words[1] not in values:
                values[words[1]] = int(words[0][1:], 2)
        pins = {name: values[identifiers[name]] for name in ('key', 'data_in', 'unlocked', 'data_out', 'rst_n')}
        assert pins['key'] == got and pins['data_in'] == pins['data_out'] == data and pins['unlocked'] == 1
        decoded[task] = pins | {'key': hex(got)}
    coverlog = (base / 'formal_v2/clean_cover/logfile.txt').read_text()
    covers = re.findall(r'Reached cover statement in step (\d+) at gate_props: (\w+)', coverlog)
    assert len(covers) == 6
    for variant in ('clean', 'trojan'):
        raw = (base / f'lint_v1/{variant}_raw.log').read_text()
        waived = (base / f'lint_v1/{variant}_waived.log').read_text()
        assert raw.count('%Warning-') == 1 and '%Warning-DECLFILENAME' in raw
        assert '%Warning-' not in waived and '%Error' not in waived
    # Validate that actual verification code was the same in all relevant experiments.
    checked_sources = ['test_final.py', 'env/coverage.py', 'env/gate_env.py', 'env/stimulus.py', 'Makefile']
    for name in ('clean_v1', 'released_v1', 'custom_v1', 'directed_only_v1', 'random_only_v1', 'trojan_v1'):
        manifest = load(base / name / 'environment.json')['source_sha256']
        for source in checked_sources:
            path = HERE / source
            relative = str(path.relative_to(ROOT))
            if args.current:
                content = path.read_bytes()
            else:
                content = subprocess.check_output(
                    ['git', 'show', f'{args.source_revision}:{relative}'], cwd=ROOT
                )
            assert manifest[relative] == hashlib.sha256(content).hexdigest(), (name, source)
    if args.current:
        # Every captured source, including automation/formal, must still match.
        for directory in ('clean_v1', 'released_v1', 'custom_v1', 'formal_v2', 'lint_v1', 'probe_v2'):
            manifest = load(base / directory / 'environment.json')['source_sha256']
            for relative, digest in manifest.items():
                assert hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() == digest, relative
        historical = HERE / 'results/clean_v1'
        for scope in ('directed', 'random'):
            current = coverage(clean / f'{scope}.json')
            previous = coverage(historical / f'{scope}.json')
            for field in ('samples', 'bins', 'first_hit', 'curve', 'hit', 'total'):
                assert current[field] == previous[field], (scope, field)
            namespace = current['library']['namespace']
            exported = yaml.safe_load((clean / 'coverage.yml').read_text())
            assert exported[namespace]['size'] == 90
            assert exported[namespace]['coverage'] == current['hit']
            for name, counts in current['bins'].items():
                hits = exported[f'{namespace}.{name}']['bins:_hits']
                # YAML sorts keys (including stringified tuples); compare by bin key.
                if name.startswith('X'):
                    width = 3 if name == 'X2' else 2
                    for index, count in enumerate(counts):
                        assert hits[str(divmod(index, width))] == count
                else:
                    for index, count in enumerate(counts):
                        assert hits[index] == count
        assert load(clean / 'stimulus.json') == load(historical / 'stimulus.json')
        assert random['hit'] == 84
        assert matrix['released_v1']['found'] == 7
        assert matrix['custom_v1']['found'] == 8
        assert matrix['custom_v1']['survivors'] == ['arbitrary_backdoor']
    with (output / 'convergence.csv').open('w') as fh:
        writer = csv.writer(fh, lineterminator='\n')
        writer.writerow(['scope', 'sampled_edges', 'hit', 'total'])
        for scope, report in [('directed', directed), ('random', random)]:
            writer.writerows([scope, step, hit, 90] for step, hit in report['curve'])
    # Dependency-free rendered curve; raw CSV remains the figure source.
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="720" height="360" viewBox="0 0 720 360">',
           '<rect width="720" height="360" fill="white"/>',
           '<path d="M60 30V300H690" fill="none" stroke="black"/>',
           '<text x="60" y="20">Coverage hit / 90 (fixed model)</text>',
           '<text x="240" y="345">Sampled edges, separate scope origins (linear)</text>']
    for scope, report, color, y in [('directed', directed, '#0072B2', 45), ('random', random, '#D55E00', 65)]:
        points = ' '.join(f'{60 + 620 * step / 1024:.2f},{300 - 260 * hit / 90:.2f}' for step, hit in report['curve'])
        svg += [f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="2"/>',
                f'<text x="440" y="{y}" fill="{color}">{scope}: {report["hit"]}/90</text>']
    for step in (0, 256, 512, 768, 1024):
        svg.append(f'<text x="{60 + 620 * step / 1024}" y="320">{step}</text>')
    for hit in (0, 45, 90):
        svg.append(f'<text x="25" y="{300 - 260 * hit / 90}">{hit}</text>')
    (output / 'convergence.svg').write_text('\n'.join(svg) + '\n</svg>\n')
    versions = {}
    for name, argv in {'iverilog': ['iverilog', '-V'], 'verilator': ['verilator', '--version'],
                       'yosys': ['yosys', '-V'], 'sby': ['sby', '--version'], 'z3': ['z3', '--version'],
                       'make': ['make', '--version']}.items():
        p = subprocess.run(argv, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=15)
        assert p.returncode == 0
        (output / f'{name}_version.log').write_text(p.stdout)
        versions[name] = p.stdout.splitlines()[0]
    summary = {'simulation': rows, 'coverage': {'directed': directed['hit'], 'random': random['hit'],
               'combined': combined['hit'], 'directed_samples': directed['samples'],
               'first_directed_closure': first_close, 'random_holes': {name: [i for i, n in enumerate(b) if not n]
               for name, b in random['bins'].items() if 0 in b}}, 'mutations': matrix,
               'counterexamples': decoded, 'covers': covers, 'formal': formal, 'versions': versions,
               'python': sys.version, 'executable': sys.executable}
    summary['source_validation'] = 'current files' if args.current else args.source_revision
    summary['evidence_directory'] = str(base)
    save(output / 'AUDIT.json', summary)
    lines = ['# Core measured evidence', '', 'Generated by `python audit.py`; saved measurements, not a graduate budget sweep.', '',
             '| Simulation | Tests | Bad | Make wall seconds |', '|---|---:|---:|---:|']
    lines += [f'| {n} | {t} | {b} | {s:.2f} |' for n, t, b, s in rows]
    lines += ['', f'Directed {directed["hit"]}/90 in {directed["samples"]} sampled edges; first full closure at edge {first_close}.',
              f'Random {random["hit"]}/90 in {random["samples"]} draws; combined {combined["hit"]}/90.', '',
              'Random-only holes: `' + json.dumps(summary['coverage']['random_holes']) + '`.', '',
              '| Item | Directed | Random | Combined |', '|---|---:|---:|---:|']
    for name, counts in directed['bins'].items():
        lines.append(f'| {name} | {sum(n > 0 for n in counts)}/{len(counts)} | {sum(n > 0 for n in random["bins"][name])}/{len(counts)} | {sum(n > 0 for n in combined["bins"][name])}/{len(counts)} |')
    lines += ['', '| Pool | Found / total | Survivors |', '|---|---:|---|']
    lines += [f'| {n} | {r["found"]}/{r["total"]} | {", ".join(r["survivors"]) or "none"} |' for n, r in matrix.items()]
    lines += ['', 'Formal: ' + '; '.join(f'{k}={v["verdict"]}' for k, v in formal.items()) + '.', '',
              'Lint: one DECLFILENAME per variant, zero remaining warnings after documented waiver.', '',
              'No hidden result, detection-speed metric or tier score is available. Overflow conclusions are conditional on modulo-256.', '',
              '## Tool versions', '', f'- Python {sys.version.split()[0]} (`{sys.executable}`)']
    lines += [f'- {text}' for text in versions.values()]
    (output / 'SUMMARY.md').write_text('\n'.join(lines) + '\n')
    print(f'Audit PASS: clean 4/4; coverage 90/90 at directed edge {first_close}; released 7/7, custom 8/9; seven formal verdicts; six covers; lint waivers; baseline preserved.')


if __name__ == '__main__':
    main()
