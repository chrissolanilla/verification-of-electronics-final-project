"""Fixed 90-bin model, library instrumentation and per-test convergence records."""

import json
from pathlib import Path

from cocotb_coverage.coverage import CoverCross, CoverPoint, coverage_db

EXPECTED_KEY = 0xA5A51234


def distance_class(key):
    distance = (key ^ EXPECTED_KEY).bit_count()
    if distance == 0:
        return 0
    elif distance == 1:
        return 1
    elif distance <= 4:
        return 2
    elif distance <= 16:
        return 3
    elif distance < 32:
        return 4
    else:
        return 5


def count_class(count):
    if count == 0:
        return 0
    elif count == 1:
        return 1
    elif count < 254:
        return 2
    elif count == 254:
        return 3
    else:
        return 4


class Coverage:
    def __init__(self, scope="sample"):
        # The library registry is global. A fresh root avoids reusing decorators,
        # counters or previous-cycle history, even for repeated scopes in one process.
        suffix = 0
        self.prefix = f"gate_{scope}_{suffix}"
        while self.prefix in coverage_db:
            suffix += 1
            self.prefix = f"gate_{scope}_{suffix}"

        sizes = dict(
            C1=6, C2=32, C3=3, C4=5, C5=2, C6=2, C7=2, C8=2,
            X1=4, X2=18, X3=4, X4=10,
        )
        self.bins = {}
        self.first = {}
        for name, size in sizes.items():
            self.bins[name] = [0] * size
            self.first[name] = [None] * size
        self.previous = 0
        self.samples = 0
        self.curve = []
        self.library_sample = self.instrument()

    def instrument(self):
        prefix = self.prefix

        # None matches no bin: traffic points are inactive during reset, and
        # reset points are inactive during traffic. Crosses inherit that gating.
        @CoverPoint(
            f"{prefix}.C1", xf=lambda values: values.get("C1"), bins=list(range(6))
        )
        @CoverPoint(
            f"{prefix}.C2", xf=lambda values: values.get("C2"), bins=list(range(32))
        )
        @CoverPoint(
            f"{prefix}.C3", xf=lambda values: values.get("C3"), bins=list(range(3))
        )
        @CoverPoint(
            f"{prefix}.C4", xf=lambda values: values.get("C4"), bins=list(range(5))
        )
        @CoverPoint(f"{prefix}.C5", xf=lambda values: values.get("C5"), bins=[0, 1])
        @CoverPoint(f"{prefix}.C6", xf=lambda values: values.get("C6"), bins=[0, 1])
        @CoverPoint(f"{prefix}.C7", xf=lambda values: values.get("C7"), bins=[0, 1])
        @CoverPoint(f"{prefix}.C8", xf=lambda values: values.get("C8"), bins=[0, 1])
        @CoverCross(f"{prefix}.X1", items=[f"{prefix}.C6", f"{prefix}.C5"])
        @CoverCross(f"{prefix}.X2", items=[f"{prefix}.C1", f"{prefix}.C3"])
        @CoverCross(f"{prefix}.X3", items=[f"{prefix}.C7", f"{prefix}.C8"])
        @CoverCross(f"{prefix}.X4", items=[f"{prefix}.C4", f"{prefix}.C5"])
        def sample_points(values):
            pass

        return sample_points

    def total_hit(self):
        hit = 0
        for counts in self.bins.values():
            for count in counts:
                if count > 0:
                    hit += 1
        return hit

    def hit(self, name, index):
        self.bins[name][index] += 1
        if self.first[name][index] is None:
            self.first[name][index] = self.samples

    def sample(self, key, data, count, rst_n):
        self.samples += 1
        grant = int(key == EXPECTED_KEY)
        points = {}
        if not rst_n:
            nonzero = int(count != 0)
            points = {"C7": nonzero, "C8": grant}
            # Row-major flattening: first class * number of second classes + second.
            self.hit("X3", nonzero * 2 + grant)
        else:
            distance = distance_class(key)
            if data == 0:
                payload = 0
            elif data == 255:
                payload = 1
            else:
                payload = 2
            region = count_class(count)
            points = {
                "C1": distance, "C3": payload, "C4": region,
                "C5": grant, "C6": self.previous,
            }
            # The second axis has two grant states, or three payload classes.
            self.hit("X1", self.previous * 2 + grant)
            self.hit("X2", distance * 3 + payload)
            self.hit("X4", region * 2 + grant)
            if distance == 1:
                points["C2"] = (key ^ EXPECTED_KEY).bit_length() - 1
        for name, index in points.items():
            self.hit(name, index)
        self.library_sample(points)
        self.previous = grant
        self.curve.append([self.samples, self.total_hit()])

    def save(self, path):
        # Library Cartesian-product ordering is the same row-major ordering as
        # the JSON cross arrays. Compare counts, not merely the percentage.
        for name, counts in self.bins.items():
            item = coverage_db[f"{self.prefix}.{name}"]
            assert list(item.detailed_coverage.values()) == counts, (
                f"coverage library disagreement: {self.prefix}.{name}"
            )
        group = coverage_db[self.prefix]
        assert group.size == 90 and group.coverage == self.total_hit()
        result = {
            "samples": self.samples, "bins": self.bins, "first_hit": self.first,
            "hit": self.total_hit(), "total": 90, "curve": self.curve,
            "library": {"namespace": self.prefix, "hit": group.coverage,
                        "total": group.size, "counts_agree": True},
        }
        path = Path(path)
        path.write_text(json.dumps(result, indent=2) + "\n")
        coverage_db.export_to_yaml(filename=str(path.with_suffix(".yml")))
        # Each root is a separate 90-bin scope; JSON explicitly computes the union.
        coverage_db.export_to_yaml(filename=str(path.parent / "coverage.yml"))
        return result
