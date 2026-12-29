# LF-01 · Thermal feedback in MOOSE

How much does the choice of feedback temperature change the recovery of thermal power? This one-hour numerical experiment couples six-group point kinetics to three lumped thermal nodes. MOOSE solves the coupled equations. Python checks energy accounting and compares the histories.

**Conductance study** · [M4d Full versus M5a](M5a/). Explore the temperature and energy response at nearly identical thermal power. Run `python3 M5a/verify.py` from this folder with NumPy to check all 36,001 samples per case.

**Related study** · [How the tolerance band changes the settling-time ranking](tolerance/). This separate M4c/M4d comparison varies heat-pipe capacity while keeping the feedback law fixed.

## Choose a run

**Start with [verify.py](verify.py)**. Run `python3 verify.py` from `LF-01/` with Python 3.9+ alone. Expect `PASS: 15 reference metrics across three cases`.

**To run MOOSE**, choose one row below from `LF-01/` in Bash. Each command writes a CSV beside its input and can replace an earlier local output. Use the [temporary-directory workflow](#run-from-this-folder) to run all three and regenerate the plots.

| Case | MOOSE command from LF-01/ | Output |
|---|---|---|
| [M3 Mean](M3_extended/M3_mean.i) | `(cd M3_extended && moose -i M3_mean.i Executioner/num_steps=36000)` | `M3_extended/M3_mean.csv` |
| [M3 Fuel](M3_extended/M3_fuel.i) | `(cd M3_extended && moose -i M3_fuel.i Executioner/num_steps=36000)` | `M3_extended/M3_fuel.csv` |
| [M4a](M4/M4a_feedback.i) | `(cd M4 && moose -i M4a_feedback.i Executioner/num_steps=36000)` | `M4/M4a_feedback.csv` |

The step cap targets 36,000 updates plus the initial state. See [original run diagnostics](#numerical-checks-and-scope) for the extra end step and the untested cap. The [audit script](audit_LF01.py) needs all three CSVs.

![Thermal power, recovery, reactivity, storage and temperature deviations](results/LF01_hour/comparison.webp)

| MOOSE input | Feedback in pcm for temperature changes in K | Peak MWth | Recovery (s) |
|---|---|---:|---:|
| [M3 Mean](M3_extended/M3_mean.i) | −(ΔTf + ΔTm + ΔTh) / 3 | 32.885 | 1040.9 |
| [M3 Fuel](M3_extended/M3_fuel.i) | −ΔTf | 32.177 | 579.7 |
| [M4a](M4/M4a_feedback.i) | −6.8 ΔTf + 0.4 ΔTm | 30.210 | 30.6 |

Heat removal ramps from 30 to 24 MW over 60–300 s, holds to 600 s and returns to 30 MW by 840 s. Recovery measures elapsed time from 840 s until generation stays within 30 ± 0.30 MW through 3600 s. M4a's peak stays below the upper threshold, so the selected band matters. Both feedback coefficients change between M3 Fuel and M4a.

## Independent check

From this folder, run `python3 verify.py` (Python 3.9+, standard library). The [solver](verify.py) eliminates precursor concentrations and solves a three-node thermal balance at each backward Euler step. The remaining power equation is quadratic. This uses the same discretization as the MOOSE runs, so agreement checks implementation consistency and cannot establish time-step convergence or physical accuracy.

The check compares minimum, peak and final generation (absolute tolerance 0.00001 MW), stored energy change at 600 s (0.001 MJ) and recovery time (one 0.1 s sample) for each case. Disagreement returns a nonzero exit status. The model constants are encoded independently of the input files. Changes to a deck require a fresh MOOSE run to test that deck.

## Run from this folder

Use a MOOSE executable with scalar ODE support (shown as `moose`), Python 3, NumPy and Matplotlib 3.6+. From `LF-01/`, run the following in Bash. The subshell creates a new temporary directory, keeps the reference CSV intact and stops on the first failed command.

```bash
(
set -e
run_dir=$(mktemp -d)
echo "Working directory: $run_dir"
mkdir "$run_dir/M3_extended" "$run_dir/M4"
cp M3_extended/*.i "$run_dir/M3_extended/"
cp M4/*.i "$run_dir/M4/"
cp audit_LF01.py verify.py "$run_dir/"
cd "$run_dir"
(cd M3_extended && moose -i M3_mean.i Executioner/num_steps=36000)
(cd M3_extended && moose -i M3_fuel.i Executioner/num_steps=36000)
(cd M4 && moose -i M4a_feedback.i Executioner/num_steps=36000)
python3 audit_LF01.py
python3 verify.py
)
```

## Numerical checks and scope

The [audit](audit_LF01.py) checks the common 0.1 s grid, finite values, removal schedule and backward Euler balance. With each heat capacity set to 10 MJ/K, the stored-energy change is 10(ΔTf + ΔTm + ΔTh) MJ. The peak absolute step residual across the [reported runs](results/LF01_hour/metrics.csv) was 1.91 × 10⁻¹⁰ MJ.

Both original M3 runs wrote all 36,001 scheduled states and then exited with errors on an extra step. M4a completed an extra 2.18 ns step, excluded from the comparison. The commands above add a step cap for future runs. This change has not been retested in MOOSE. The extended M3 inputs were reconstructed by extending the last plateau and end time of the 1200 s inputs. Raw histories are generated locally.

M4a uses interval coefficients from [Ortensi et al., INL/RPT-24-77914, Tables 11–12](https://inldigitallibrary.inl.gov/content/uploads/50/2026/04/Sort_107118.pdf). The 30 MWth case uses illustrative capacities, conductances and kinetics. It evaluates sensitivity under imposed heat removal. It does not predict electrical output or establish plant operating limits.
