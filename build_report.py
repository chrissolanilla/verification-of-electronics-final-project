"""Build the core sign-off report from saved evidence; do not run simulations.

Adapts Project 1's scratch-directory, repeated-pdflatex and pdfinfo approach.
Run from the full development repository in the existing course environment.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def load(name):
    return json.loads((HERE / name).read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def generate_tables(output):
    inputs = ['results/review/audit/AUDIT.json',
              'results/review/clean_v1/summary.json',
              'results/review/clean_v1/directed.json',
              'results/gradescope/aggregate.json']
    audit, clean, directed, remote = map(load, inputs)
    assert clean['tests'] == 4 and clean['bad'] == clean['skipped'] == 0
    assert audit['coverage']['combined'] == 90
    assert all(row['verdict'] == row['expected'] for row in audit['formal'].values())
    rows = [
        ('Clean simulation', f"{clean['tests']}/4 PASS; {clean['wall_seconds']:.2f} s local wall time"),
        ('Lint, both supplied variants', r'1 DECLFILENAME each; 2 waived, 0 remaining'),
        ('Functional coverage', f"Directed {audit['coverage']['directed']}/90; random-only {audit['coverage']['random']}/90; combined 90/90"),
        ('Coverpoint / cross bins', '54/54 points; 36/36 cross cells'),
    ]
    for cross in ('X1', 'X2', 'X3', 'X4'):
        counts = directed['bins'][cross]
        assert all(counts)
        closure = max(directed['first_hit'][cross])
        rows.append((cross + ' directed closure', f'{len(counts)}/{len(counts)} at sampled edge {closure}'))
    rows += [('Combined directed closure', f"Sampled edge {audit['coverage']['first_directed_closure']}"),
             ('Released / custom simulation', '7/7 / 8/9; custom arbitrary-key backdoor survives'),
             ('Hidden simulation (Gradescope)', f"{remote['hidden_found']}/{remote['hidden_total']}; autograder {remote['autograder_points'][0]}/{remote['autograder_points'][1]}"),
             ('Hidden difficulty counts', 'Standard %d/%d; hard %d/%d; very hard %d/%d' % tuple(sum(remote['difficulty'].values(), []))),
             ('Detection speed (ungraded)', f"{remote['detection_speed']}/100; median first failure {remote['median_failure_us']} us simulated"),
             ('Remote clean runtime', f"{remote['clean_us']} us simulated; {remote['clean_wall_seconds']} s wall-clock"),
             ('Strategy 1: CRV + scoreboard', '4/4 clean; random-only 84/90; full suite released 7/7, custom 8/9'),
             ('Strategy 2: formal contract', 'Clean BMC + induction PASS; six covers; both backdoors P1/P2 FAIL'),
             ('Security verdict', 'Clean P1/P2/P3 PASS; planted Trojan rejected; P3 alone insufficient')]
    table = [r'\begin{tabular}{@{}p{0.29\linewidth}p{0.67\linewidth}@{}}',
             r'\toprule Metric & Measured result \\ \midrule']
    table += [f'{name} & {value} ' + r'\\' for name, value in rows]
    table += [r'\bottomrule', r'\end{tabular}']
    (output / 'dashboard.tex').write_text('\n'.join(table) + '\n')
    return {name: digest(HERE / name) for name in inputs}


def main():
    output = HERE / 'results/report'
    output.mkdir(parents=True, exist_ok=True)
    inputs = generate_tables(output)
    source = (HERE / 'REPORT.tex').read_text()
    assert r'\input{results/report/dashboard.tex}' in source
    for label in ('tab:dashboard', 'tab:security'):
        assert r'\label{' + label + '}' in source
    for figure in re.findall(r'\\includegraphics(?:\[[^]]*\])?\{([^}]+)\}', source):
        assert (HERE / figure).is_file(), f'Missing figure: {figure}'
    scratch = HERE / 'scratch/core_report'
    scratch.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, SOURCE_DATE_EPOCH='1796860800', FORCE_SOURCE_DATE='1')
    command = ['pdflatex', '-interaction=nonstopmode', '-halt-on-error',
               f'-output-directory={scratch}', 'REPORT.tex']
    for index in range(3):
        process = subprocess.run(command, cwd=HERE, env=env, text=True,
                                 capture_output=True, timeout=120)
        (scratch / f'pass_{index}.log').write_text(process.stdout + process.stderr)
        if process.returncode:
            raise RuntimeError(f'LaTeX failed: inspect {scratch}/pass_{index}.log')
    log = (scratch / 'REPORT.log').read_text()
    assert 'undefined' not in log.lower() and 'Rerun to get' not in log
    boxes = re.findall(r'Overfull \\[hv]box \((\d+(?:\.\d+)?)pt too (?:wide|high)\)', log)
    assert all(float(size) <= 2 for size in boxes), f'Significant overfull boxes: {boxes}'
    pdf = scratch / 'REPORT.pdf'
    assert pdf.is_file() and pdf.stat().st_size > 0
    info = subprocess.check_output(['pdfinfo', str(pdf)], text=True)
    pages = int(re.search(r'Pages:\s+(\d+)', info)[1])
    assert 1 <= pages <= 4, f'Core report exceeds four pages: {pages}'
    aux = (scratch / 'REPORT.aux').read_text()
    assert all(r'\newlabel{' + label + '}' in aux for label in ('tab:dashboard', 'tab:security'))
    shutil.copyfile(pdf, HERE / 'REPORT.pdf')
    build = dict(pages=pages, command=command, overfull_pt=boxes,
                 pdflatex=subprocess.check_output(['pdflatex', '--version'], text=True).splitlines()[0],
                 source_revision=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
                 evidence_sha256=inputs, tex_sha256=digest(HERE / 'REPORT.tex'),
                 table_sha256=digest(output / 'dashboard.tex'), pdf_sha256=digest(HERE / 'REPORT.pdf'),
                 source_date_epoch=env['SOURCE_DATE_EPOCH'])
    (output / 'build.json').write_text(json.dumps(build, indent=2) + '\n')
    print(f'Built REPORT.pdf: {pages} pages; references/tables/layout checks PASS.')


if __name__ == '__main__':
    main()
