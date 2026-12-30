# M5b · Fuel–graphite conductance

The peak graphite temperature rise varied by a factor of **3.06** across the two M5b cases. Their peak thermal powers differed by **0.141 MW**. These peaks can occur at different times.

![Python histories for M5b and the M5a baseline](M5b.webp)

Both trials use the [M5a](../M5a/) load history and graphite–heat pipe conductance of 0.11938 MW/K. Halving and doubling fuel–graphite conductance tests sensitivity. The [nominal clearance](../#m5b-geometry-and-sources) alone cannot establish these values.

| Case and input | Fuel–graphite (MW/K) | Peak ΔT fuel (K) | Peak ΔT graphite (K) | Peak ΔT pipe (K) | Peak ΔE (MJ) | Settling (s) |
|---|---:|---:|---:|---:|---:|---:|
| [M5b Low](trial_0p5.i) | 0.5 | 2.006 | 13.613 | 63.818 | 223.27 | 104.5 |
| [M5a baseline](../M5a/) | 1.0 | 1.690 | 7.530 | 57.677 | 156.03 | 99.0 |
| [M5b High](trial_2p0.i) | 2.0 | 1.523 | 4.449 | 54.537 | 121.63 | 89.8 |

[Python metrics](metrics.csv) cover 3,600 s at 0.1 s intervals. Changes refer to each case’s initial equilibrium. Settling measures time from 840 s to the first sample that remains within 30 ± 0.1 MW through the end.

## Reproduce from the repository root

With Python 3 and NumPy, regenerate all three histories, compare M5a with archived MOOSE data and check the energy balance and table. The second command also requires Matplotlib.

```bash
python3 LF-01/M5b/verify.py
(cd LF-01/M5b && python3 plot.py)
```

With NumPy and moose on PATH, run both M5b cases in a fresh directory and compare each new CSV with Python.

```bash
bash LF-01/M5b/run.sh
```

## What passed

The original local MOOSE terminal output reported PASS for 36,001 samples per case. The [checker](check.py) compared time, prescribed removal, thermal power and three temperature changes at an absolute tolerance of 1e-6 in each column’s units. Maximum absolute power differences were 1.55 × 10⁻¹⁰ MW (Low) and 9.41 × 10⁻¹¹ MW (High).

The original M5b CSVs remain local. The figure and table use the matching Python histories. Both implementations use backward Euler at the same step. Agreement checks numerical implementation only. Physical calibration remains open.
