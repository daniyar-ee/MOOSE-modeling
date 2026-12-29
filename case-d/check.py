"""Recompute Case D summary statistics from the published samples."""
import csv
import math
from pathlib import Path


def samples(name, times):
    with Path(__file__).with_name(name).open(newline="") as stream:
        rows = [tuple(map(float, row)) for row in list(csv.reader(stream))[1:]]
    if [r[0] for r in rows] != times or not all(
        len(r) == 4 and all(map(math.isfinite, r)) for r in rows
    ):
        raise ValueError(f"Check the time grid and numeric columns in {name}")
    return rows


def main():
    energy = samples("energy.csv", [0.1, 0.2, 0.3])
    surfaces = samples("surfaces.csv", [0.1, 0.3, 0.7, 0.8, 0.9, 1.0])
    print("  t (s)   storage vs weak (%)   gradient vs weak (%)")
    errors = []
    for t, storage, weak, gradient in energy:
        errors.append(100 * abs(storage - weak) / abs(weak))
        print(f"{t:7.2f} {errors[-1]:21.6f} {100*abs(gradient-weak)/abs(weak):22.2f}")
    print("  t (s)   mean drop (K)   gap change (um)")
    for t, graphite, steel, gap in surfaces:
        print(f"{t:7.2f} {graphite-steel:15.6f} {gap-200:17.6f}")
    if (max(errors) >= 0.0038 or round(graphite-steel, 6) != 10.343880
            or round(gap-200, 6) != 0.529011):
        raise SystemExit("FAIL: check the reported balance and endpoint values")
    print("PASS: three balance samples and the 1 s interface summary")


if __name__ == "__main__":
    main()
