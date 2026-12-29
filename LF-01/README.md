# LF-01 · Thermal feedback in MOOSE

How much does the choice of feedback temperature change the recovery of thermal power? This one-hour numerical experiment couples six-group point kinetics to three lumped thermal nodes. MOOSE solves the coupled equations. Python checks energy accounting and compares the histories.

![Thermal power, recovery, reactivity, storage and temperature deviations](results/LF01_hour/comparison.webp)

| MOOSE input | Feedback in pcm for temperature changes in K | Peak MWth | Recovery (s) |
|---|---|---:|---:|
| [M3 Mean](M3_extended/M3_mean.i) | −(ΔTf + ΔTm + ΔTh) / 3 | 32.885 | 1040.9 |
| [M3 Fuel](M3_extended/M3_fuel.i) | −ΔTf | 32.177 | 579.7 |
| [M4a](M4/M4a_feedback.i) | −6.8 ΔTf + 0.4 ΔTm | 30.210 | 30.6 |

Heat removal ramps from 30 to 24 MW over 60–300 s, holds to 600 s and returns to 30 MW by 840 s. Recovery measures elapsed time from 840 s until generation stays within 30 ± 0.30 MW through 3600 s. M4a's peak stays below the upper threshold, so the selected band matters. Both feedback coefficients change between M3 Fuel and M4a.

## Run from this folder

Use a MOOSE executable with scalar ODE support (shown as `moose`), Python 3, NumPy and Matplotlib. Run in a working copy. The audit regenerates the tracked metrics and writes PNG and PDF plots.

```bash
(cd M3_extended && moose -i M3_mean.i Executioner/num_steps=36000)
(cd M3_extended && moose -i M3_fuel.i Executioner/num_steps=36000)
(cd M4 && moose -i M4a_feedback.i Executioner/num_steps=36000)
python3 audit_LF01.py
```

## Numerical checks and scope

The [audit](audit_LF01.py) checks the common 0.1 s grid, finite values, removal schedule and backward Euler balance. With each heat capacity set to 10 MJ/K, the stored-energy change is 10(ΔTf + ΔTm + ΔTh) MJ. The peak absolute step residual across the [reported runs](results/LF01_hour/metrics.csv) was 1.91 × 10⁻¹⁰ MJ.

Both original M3 runs wrote all 36,001 scheduled states and then exited with errors on an extra step. M4a completed an extra 2.18 ns step, excluded from the comparison. The commands above add a step cap for future runs. This change has not been retested in MOOSE. The extended M3 inputs were reconstructed by extending the last plateau and end time of the 1200 s inputs. Raw histories are generated locally.

M4a uses interval coefficients from [Ortensi et al., INL/RPT-24-77914, Tables 11–12](https://inldigitallibrary.inl.gov/content/uploads/50/2026/04/Sort_107118.pdf). The 30 MWth case uses illustrative capacities, conductances and kinetics. It evaluates sensitivity under imposed heat removal. It does not predict electrical output or establish plant operating limits.
