"""Preserve Phase 2/manual evidence fingerprints and check the focused review."""

import argparse
import hashlib
import json
import subprocess

from regression import HERE, ROOT, detection_assertions, junit, save


def fingerprints():
    result = {}
    for path in (HERE / "results").rglob("*"):
        relative = path.relative_to(HERE / "results")
        if relative.parts[0] in ("review", "audit_phase25"):
            continue
        if path.is_file() and not any(
            part in ("scratch", "__pycache__") for part in relative.parts
        ):
            result[str(relative)] = hashlib.sha256(path.read_bytes()).hexdigest()
    return result


def manual_checks():
    base = HERE / "results"
    clean = base / "manual_clean"
    assert junit(clean / "results.xml") == {"tests": 4, "bad": 0, "skipped": 0}
    for scope in ("directed", "random", "combined"):
        actual = json.loads((clean / f"{scope}.json").read_text())
        previous = json.loads((base / "clean_v1" / f"{scope}.json").read_text())
        assert actual == previous
    trace = json.loads((clean / "stimulus.json").read_text())
    assert trace == json.loads((base / "clean_v1/stimulus.json").read_text())
    probe = json.loads((base / "manual_probe/full.log").read_text())
    assert probe["transactions"] == trace["transactions"]
    for name, expected in (("manual_released", 7), ("manual_custom", 8)):
        result = json.loads((base / name / "course.json").read_text())
        assert result["found"] == expected
        for index, mutant in enumerate(result["mutants"], 1):
            failures = detection_assertions(
                base / name / f"runs/run_{index:02d}.junit.xml",
                base / name / f"runs/run_{index:02d}.log",
            )
            assert bool(failures) == mutant["found"]
    formal = json.loads((base / "manual_formal/summary.json").read_text())
    assert len(formal) == 7
    for task, row in formal.items():
        status = (base / f"manual_formal/{task}/status").read_text().split()[0]
        assert status == row["expected"]
    for variant in ("clean", "trojan"):
        raw = (base / f"manual_lint/{variant}_raw.log").read_text()
        waived = (base / f"manual_lint/{variant}_waived.log").read_text()
        assert raw.count("%Warning-") == 1 and "%Warning-DECLFILENAME" in raw
        assert "%Warning-" not in waived and "%Error" not in waived


def isolation_check():
    from env.coverage import Coverage, EXPECTED_KEY

    first = Coverage("isolation")
    second = Coverage("isolation")
    first.sample(EXPECTED_KEY, 255, 0, 1)
    second.sample(0, 0, 0, 0)
    assert first.prefix != second.prefix
    assert first.bins["C7"] == [0, 0] and second.bins["C7"] == [1, 0]
    assert first.previous == 1 and second.previous == 0
    # Alternating live instances catches cross lookup or previous-state leakage.
    first.sample(0, 0, 1, 1)
    assert first.bins["X1"] == [0, 1, 1, 0]
    from cocotb_coverage.coverage import coverage_db

    for instance in (first, second):
        for name, counts in instance.bins.items():
            item = coverage_db[f"{instance.prefix}.{name}"]
            assert list(item.detailed_coverage.values()) == counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capture", action="store_true")
    args = parser.parse_args()
    record = HERE / "results/review/preservation.json"
    manual_checks()
    isolation_check()
    if args.capture:
        assert not record.exists()
        record.parent.mkdir(parents=True, exist_ok=True)
        environment_path = HERE / "results/manual_clean/environment.json"
        reviewed = json.loads(environment_path.read_text())
        save(record, {
            "reviewed_revision": reviewed["revision"],
            "reviewed_source_sha256": reviewed["source_sha256"],
            "phase25_start_revision": subprocess.check_output(
                ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
            ).strip(),
            "historical_evidence_sha256": fingerprints(),
            "human_execution_attribution": "Student confirmation in phase2.5-prompt.md",
        })
    else:
        saved = json.loads(record.read_text())
        for relative, digest in saved["historical_evidence_sha256"].items():
            path = HERE / "results" / relative
            assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, relative
    print(
        "Review checks PASS: manual evidence agrees; coverage instances isolated; "
        "historical fingerprints preserved."
    )


if __name__ == "__main__":
    main()
