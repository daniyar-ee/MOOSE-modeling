# LF-01 · Thermal feedback in MOOSE

How much does the choice of feedback temperature change the recovery of thermal power? This one-hour numerical experiment couples six-group point kinetics to three lumped thermal nodes. MOOSE solves the coupled equations. Python checks energy accounting and compares the histories.

**Conductance study** · [M4d Full versus M5a](M5a/). Explore the temperature and energy response at nearly identical thermal power. Run `python3 M5a/verify.py` from this folder with NumPy to check all 36,001 samples per case.

**Related study** · [How the tolerance band changes the settling-time ranking](tolerance/). This separate M4c/M4d comparison varies heat-pipe capacity while keeping the feedback law fixed.

[Jump to the three published MOOSE inputs](#choose-a-run) · [Check the M5a histories](M5a/#reproduce-the-comparison)

## Model guide

**LF-01** identifies the load-following scenario. Prescribed heat removal falls from 30 to 24 MW and returns to 30 MW. Each **M** label identifies a model used to study that same transient. The number groups related experiments, the lowercase letter identifies a variant, and the final word distinguishes alternatives. These are project labels. You can run each available case independently.

| Family | Question |
|---|---|
| **M3** | Which temperature drives reactivity feedback? |
| **M4** | How do feedback coefficients and heat storage affect recovery? |
| **M5** | How does the conductance between components affect their temperatures and power recovery? |

### What changed in each case?

Read each row against its baseline. M4d Full and M4d Active are parallel alternatives based on M4c. M5a follows the Full branch.

| Case | Baseline | Change under study | Where to check |
|---|---|---|---|
| **M3 Mean** | Three thermal nodes | Feedback uses the mean temperature change of fuel, graphite and heat pipes. | [MOOSE input](M3_extended/M3_mean.i) |
| **M3 Fuel** | M3 Mean | Only the fuel temperature change drives feedback. | [MOOSE input](M3_extended/M3_fuel.i) |
| **M4a** | M3 Fuel | Fuel and graphite contribute −6.8 and +0.4 pcm/K, respectively. | [MOOSE input](M4/M4a_feedback.i) |
| **M4b** | M4a | Fuel heat capacity falls from 10 to 4.45 MJ/K using a provisional 9 mm compact radius. | Intermediate case documented here. No standalone run package. |
| **M4c** | M4b | Graphite heat capacity changes from 10 to 9.600977 MJ/K using the monolith volume. | [Tolerance study](tolerance/) |
| **M4d Full** | M4c | The heat-pipe capacity estimate includes the full 4 m length. | [Tolerance study](tolerance/) and [M5a baseline](M5a/) |
| **M4d Active** | M4c | The estimate includes only the 1.6 m active section. | [Tolerance study](tolerance/) |
| **M5a** | M4d Full | A helium-gap estimate from [Case D](../case-d/) represents the graphite–heat pipe link. | [Histories and verification](M5a/) |
| **M5b** | M5a (proposed) | Investigate fuel–graphite conductance, including uncertainty in the compact clearance. | **Planned.** [Geometry and sources](#m5b-geometry-and-sources) |

### Parameter table

Heat capacity measures energy stored per kelvin (MJ/K). Conductance measures heat flow per kelvin of temperature difference (MW/K). The three nodes represent fuel, the graphite monolith and the heat pipes (HP). All cases from M4a through M5a use the M4a feedback coefficients.

| Case | Fuel capacity | Graphite capacity | HP capacity | Fuel–graphite conductance | Graphite–HP conductance |
|---|---:|---:|---:|---:|---:|
| M3 Mean / Fuel | 10 | 10 | 10 | 1 | 0.5 |
| M4a | 10 | 10 | 10 | 1 | 0.5 |
| M4b | 4.45 | 10 | 10 | 1 | 0.5 |
| M4c | 4.45 | 9.600977 | 10 | 1 | 0.5 |
| M4d Full | 4.45 | 9.600977 | 1.335124 | 1 | 0.5 |
| M4d Active | 4.45 | 9.600977 | 0.534049 | 1 | 0.5 |
| M5a | 4.45 | 9.600977 | 1.335124 | 1 | 0.11938 |

**Reading the results.** Compare M4c with the two M4d cases to isolate heat-pipe capacity. Compare M4d Full with M5a to isolate conductance. These parameter choices support sensitivity studies. The gap estimate covers one part of the thermal path, and the model tracks thermal generation under prescribed heat removal. Electrical output is outside this study.

**Case D and M4d are separate studies.** The capital D labels the local 3D mortar calculation. The lowercase d identifies the heat-pipe capacity variants of M4. The separate [1D conduction example](../heat-transfer-01/) is a standalone verification exercise.

### M5b geometry and sources

**M5b is planned.** There is no M5b input or result to reproduce yet. The proposed comparison asks how changing the effective fuel–graphite conductance affects fuel temperature and power recovery under the same LF-01 load history as [M5a](M5a/).

The [INL reference report, INL/RPT-24-77914 (April 2024)](https://inldigitallibrary.inl.gov/content/uploads/50/2026/04/Sort_107118.pdf) distinguishes three radii in the generic heat pipe microreactor (gHPMR).

| Quantity | Radius | Source |
|---|---:|---|
| Hole in the graphite monolith | 9.50 mm | Table 2 |
| Outer edge of the compact’s non-fueled zone | 9.00 mm | Table 4 |
| Outer edge of the fueled zone | 8.75 mm | Table 4 |

For concentric parts, the nominal **radial clearance is 0.50 mm** (9.50 − 9.00 mm). The outer 0.25 mm of the compact is solid material. Using the fueled-zone radius would count that layer as part of the gap.

**How to read the model.** The [INL 2D mesh](https://virtualtestbed.inl.gov/microreactors/gHPMR/gHPMR_mesh.html) uses a single fuel ring radius. Section 3 of the report describes how neutronics homogenizes the fuel and gap, while the thermal model omits the explicit fuel gap. Section 5 identifies explicit treatment of this interface as future work for that model.

**Related work.** A [MELCOR study of the separate rHPMR design (p. 3)](https://www.osti.gov/servlets/purl/2583826#page=3) also lists a 0.05 cm fuel compact gap. Agreement on a nominal dimension does not establish an effective conductance for LF-01. M5b will need a documented basis for the conductance range before comparison with M5a. This study makes no claim of priority.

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
