"""Independent LF-01 backward Euler check. Python 3.9+, standard library only."""
import csv
import math
from pathlib import Path

REFERENCE = Path(__file__).resolve().parent / "results/LF01_hour/metrics.csv"
DT = 0.1
STEPS = 36000
BETA = [x * 1e-6 for x in (215, 1424, 1274, 2568, 748, 273)]
DECAY = (0.0124, 0.0305, 0.111, 0.301, 1.14, 3.01)
# Negative of the feedback coefficients in pcm/K, for fuel, graphite and pipe.
WEIGHTS = {"M3 Mean": (1/3, 1/3, 1/3), "M3 Fuel": (1, 0, 0),
           "M4a": (6.8, -0.4, 0)}


def conduct(rhs):
    """Solve the tridiagonal thermal balance with implicit inter-node fluxes."""
    a, b, c = rhs
    h = DT / 10.0  # heat capacity of each node in MJ/K
    u, v = h, 0.5*h
    middle = (b + u*a/(1+u) + v*c/(1+v)) / (
        1 + u + v - u*u/(1+u) - v*v/(1+v))
    return (a + u*middle)/(1+u), middle, (c + v*middle)/(1+v)


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def simulate(weights):
    n = 1.0
    prec = [1.0]*6
    x = (0.0, 0.0, 0.0)
    factors = [1/(1+DT*rate) for rate in DECAY]
    effective = [a*b for a, b in zip(factors, BETA)]
    lag = 1e-4/DT
    # The new temperature change is offset + response*n_new.
    response = conduct((30*DT/10, 0, 0))
    quadratic = 1e-5*dot(weights, response)
    low = high = 30.0
    last_outside = 8399
    peak_residual = 0.0
    for i in range(1, STEPS+1):
        q = 30 - 6*min(1, max(0, (i-600)/2400)) + 6*min(1, max(0, (i-6000)/2400))
        offset = conduct((x[0]-30*DT/10, x[1], x[2]+(30-q)*DT/10))
        # Eliminate the six precursor equations. Take the positive root
        # of quadratic*n_new**2 + linear*n_new - source = 0.
        linear = lag + sum(effective) + 1e-5*dot(weights, offset)
        source = lag*n + dot(effective, prec)
        n = 2*source/(linear + math.sqrt(linear**2 + 4*quadratic*source))
        prec = [a*c + (1-a)*n for a, c in zip(factors, prec)]
        old = x
        x = tuple(b + v*n for b, v in zip(offset, response))
        p = 30*n
        if not all(math.isfinite(z) for z in (p, *prec, *x)):
            raise ArithmeticError(f"Nonfinite state at step {i}")
        residual = 10*(sum(x)-sum(old)) - DT*(p-q)
        peak_residual = max(peak_residual, abs(residual))
        low, high = min(low, p), max(high, p)
        if i == 6000:
            storage = 10*sum(x)
        if i >= 8400 and abs(p-30) > 0.3+1e-12:
            last_outside = i
    if last_outside == STEPS or peak_residual > 1e-7:
        raise ArithmeticError("Unsettled power or failed energy balance")
    return dict(P_MWth_min=low, P_MWth_max=high, P_MWth_end=p,
                U600_MJ=storage, settling_s=(last_outside+1-8400)*DT)


def main():
    with REFERENCE.open(newline="", encoding="utf-8-sig") as stream:
        rows = list(csv.DictReader(stream))
    if sorted(r["model"] for r in rows) != sorted(WEIGHTS):
        raise ValueError("Expected exactly one row for each model")
    tolerances = dict(P_MWth_min=1e-5, P_MWth_max=1e-5, P_MWth_end=1e-5,
                      U600_MJ=1e-3, settling_s=0.100001)
    failures = []
    for row in rows:
        name = row["model"]
        values = simulate(WEIGHTS[name])
        print(f"{name:8}  peak {values['P_MWth_max']:.6f} MWth  "
              f"recovery {values['settling_s']:.1f} s")
        for key, actual in values.items():
            if not math.isclose(actual, float(row[key]), abs_tol=tolerances[key], rel_tol=0):
                failures.append(f"{name} {key}: {actual} vs {row[key]}")
    if failures:
        raise SystemExit("\n".join(failures))
    print("PASS: 15 reference metrics across three cases")


if __name__ == "__main__":
    main()
