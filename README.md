# MOOSE simulations and numerical verification

**[Model guide for reviewers · M3 through M5b](LF-01/#model-guide)**

**LF-01** is the load-following test. **M3**, **M4** and **M5** group model variants by the question being tested. For example, M4d Full and M5a use the same heat capacities but different graphite–heat pipe conductances. [M5b Low and High](LF-01/M5b/) vary the fuel–graphite conductance.

**Open a figure** · [M4d Full vs. M5a](LF-01/M5a/LF01_M5a.webp) · [Settling time vs. tolerance](LF-01/tolerance/LF01_tolerance.webp) · [Feedback comparison](LF-01/results/LF01_hour/comparison.webp) · [Case D in ParaView](case-d/)

## Start here

Clone once, then run any row below from the repository root in Bash.

```bash
git clone https://github.com/daniyar-ee/MOOSE-modeling.git
cd MOOSE-modeling
```

| Study | Command from the repository root | Expected result |
|---|---|---|
| [LF-01 · Independent calculation](LF-01/verify.py) | `python3 LF-01/verify.py` | PASS for 15 metrics across three cases |
| [Case D · Published samples](case-d/check.py) | `python3 case-d/check.py` | PASS for three energy samples and the 1 s interface summary |
| [1D conduction · MOOSE](heat-transfer-01/) | `(cd heat-transfer-01 && moose -i ex_1.i)` | Final center temperature of 350 K |

Both Python checks use only the Python 3.9+ standard library. For a fresh LF-01 simulation, [choose a MOOSE input](LF-01/#choose-a-run). Case D currently supports checking the published values only.

## [LF-01 · M5b fuel–graphite sensitivity](LF-01/M5b/)

Peak graphite temperature rise ranged from **4.45 to 13.61 K**. Both MOOSE runs passed the Python comparison at 36,001 samples each. [Inputs, metrics and verification](LF-01/M5b/)

[![M5b Low, M5a and M5b High compared across four thermal outputs](LF-01/M5b/M5b.webp)](LF-01/M5b/M5b.webp)

## [LF-01 · Similar thermal power, different heat-pipe temperatures](LF-01/M5a/)

Reducing the assumed graphite–heat pipe conductance raised the peak heat-pipe temperature change from **19.60 to 57.68 K**. The largest simultaneous power difference was **0.835% of nominal thermal power**. At 600 s, the heat-pipe node accounted for 99.96% of the difference in stored energy changes.

[![M4d Full and M5a have similar power histories but peak heat-pipe temperature changes of 19.60 and 57.68 K](LF-01/M5a/LF01_M5a.webp)](LF-01/M5a/LF01_M5a.webp)

Compare panels A and B. The power curves nearly overlap, while the heat-pipe temperature changes differ by almost a factor of three at their peaks. Panel E shows the corresponding peak changes in stored energy of **106.47 MJ** and **156.03 MJ**.

[View the results](LF-01/M5a/) · [Check both histories with Python and NumPy](LF-01/M5a/#reproduce-the-comparison)

```bash
python3 LF-01/M5a/verify.py
```

## [LF-01 · Which model recovers fastest?](LF-01/tolerance/)

**Each of the three heat-pipe capacity cases had the shortest settling time over a different range of power tolerances.** At ±0.240 MW, M4c settled first. At ±0.241 MW, M4d Full settled first. At ±0.243 MW, M4d Active settled first. Only the evaluation criterion changed across these comparisons.

[![Settling time versus tolerance for M4c, M4d Full and M4d Active, with the two adjacent thresholds enlarged](LF-01/tolerance/LF01_tolerance.webp)](LF-01/tolerance/LF01_tolerance.webp)

Panel B enlarges the shaded interval in panel A. The two abrupt drops occur when the tolerance band first includes each model’s post-ramp overshoot.

[Reproduce the comparison](LF-01/tolerance/) · [Explore all 491 tolerances](LF-01/tolerance/sweep.csv)

## [Case D · Heat transfer across a helium gap](case-d/)

**Run from the repository root** · `python3 case-d/check.py` · The `.i` file in this folder generates the mesh only.

<img align="right" width="200" src="case-d/figures/interface.webp" alt="Steel wall and graphite interface mesh">

As the graphite heats up, how does thermal expansion affect the gap around a steel heat-pipe wall? In this local 3D MOOSE model, the estimated clearance increased by **0.529 µm** in the first second. The facing surfaces differed by **10.344 K** on average.

[View the ParaView results](case-d/) · [Inspect the mesh input](case-d/case_C_3d_mesh.i) · [Check the calculations](case-d/#check-the-numbers)

<br clear="right">

## [LF-01 · Thermal feedback and power recovery](LF-01/)

How does the choice of temperature feedback change the time it takes thermal generation to recover after a load ramp? Three MOOSE cases couple six-group point kinetics to fuel, graphite and heat-pipe temperatures. Under the same prescribed heat removal, the three feedback laws give recovery times of **1,040.9 s, 579.7 s and 30.6 s**. These are sensitivity results for an illustrative model.

[Compare the inputs](LF-01/) · [Inspect the metrics](LF-01/results/LF01_hour/metrics.csv) · [Read the independent solver](LF-01/verify.py)

### Check the results with Python 3.9 or later

```bash
python3 LF-01/verify.py
```

Expected final line: `PASS: 15 reference metrics across three cases`. The check uses only the Python standard library. It independently integrates the equations and compares summary values. For a fresh MOOSE run, see the [reproduction instructions and original run diagnostics](LF-01/#run-from-this-folder).

[![LF-01 thermal power, recovery, reactivity, energy and component temperature histories](LF-01/results/LF01_hour/comparison.webp)](LF-01/results/LF01_hour/comparison.webp)

---

## Project 01 — One-Dimensional Steady-State Heat Conduction

**Run from the repository root** · `(cd heat-transfer-01 && moose -i ex_1.i)` · [Check the output](heat-transfer-01/)

### Objective

Solve and verify a one-dimensional steady-state heat conduction problem with prescribed temperatures at both ends of a rod.

### Mathematical Model

The governing equation for constant thermal conductivity and no internal heat generation is:

**d²T/dx² = 0**

Boundary conditions:

- Left boundary: T(0) = 400 K
- Right boundary: T(1 m) = 300 K

The analytical solution is:

**T(x) = 400 − 100x**, where x is measured in meters and T in kelvin.

### Numerical Implementation

| Parameter | Specification |
|---|---|
| Framework | MOOSE |
| Mesh | 1D generated mesh |
| Elements | 10 |
| Degrees of freedom | 11 |
| Finite element family | FIRST-order LAGRANGE |
| Governing operator | Diffusion |
| Boundary conditions | Dirichlet |
| Executioner | Steady |
| Solver | NEWTON |
| Visualization | ParaView |

The built-in Diffusion kernel is used with a unit diffusion coefficient. Material-specific thermal conductivity is not included in this introductory example.

### Results and Verification

The simulation converged successfully.

At the center of the rod (x = 0.5 m):

- Analytical temperature: **350 K**
- MOOSE-computed temperature: **350 K**

The computed temperature profile is linear, consistent with the analytical solution.

This exercise provides a basic numerical verification case, not validation against experimental data.

### Reproducibility

From the example directory, run:

`moose -i ex_1.i`

The Exodus output can be visualized using ParaView. A PointValue postprocessor evaluates the center temperature.

### Visualization

The temperature profile is obtained using ParaView's Plot Over Line filter.

A Tube filter can also be used to display the 1D solution on a cylindrical surface. This is a visualization technique and **does not constitute a three-dimensional heat conduction simulation**.

### References

1. Incropera et al., *Fundamentals of Heat and Mass Transfer*, 6th edition, 2007.
2. [MOOSE Documentation](https://mooseframework.inl.gov/)
3. [ParaView](https://www.paraview.org/)
