# MOOSE simulations and numerical verification

| Study | What you can check |
|---|---|
| [Case D · 3D thermomechanics](case-d/) | Inspect the interface mesh and ParaView views. Recalculate temperature drops and energy differences from selected outputs. |
| [LF-01 · Load following](LF-01/) | Run the MOOSE inputs or independently reproduce 15 reference metrics with Python. |
| [1D conduction](heat-transfer-01/) | Compare the calculated rod temperature with the analytical solution. |

## [Case D · Heat transfer across a helium gap](case-d/)

<img align="right" width="200" src="case-d/figures/interface.webp" alt="Steel wall and graphite interface mesh">

As the graphite heats up, how does thermal expansion affect the gap around a steel heat-pipe wall? In this local 3D MOOSE model, the estimated clearance increased by **0.529 µm** in the first second. The facing surfaces differed by **10.344 K** on average.

[View the ParaView results](case-d/) · [Inspect the mesh input](case-d/case_C_3d_mesh.i) · [Check the calculations](case-d/#check-the-numbers)

<br clear="right">

## [LF-01 · Thermal feedback and power recovery](LF-01/)

How does the choice of temperature feedback change the time it takes thermal generation to recover after a load ramp? Three MOOSE cases couple six-group point kinetics to fuel, graphite and heat-pipe temperatures. Under the same prescribed heat removal, the three feedback laws give recovery times of **1,040.9 s, 579.7 s and 30.6 s**. These are sensitivity results for an illustrative model.

[Compare the inputs](LF-01/) · [Inspect the metrics](LF-01/results/LF01_hour/metrics.csv) · [Read the independent solver](LF-01/verify.py)

### Check the results with Python 3.9 or later

```bash
git clone https://github.com/daniyar-ee/MOOSE-modeling.git
cd MOOSE-modeling
python3 LF-01/verify.py
```

Expected final line: `PASS: 15 reference metrics across three cases`. The check uses only the Python standard library. It independently integrates the equations and compares summary values. For a fresh MOOSE run, see the [reproduction instructions and original run diagnostics](LF-01/#run-from-this-folder).

![LF-01 thermal power, recovery, reactivity, energy and component temperature histories](LF-01/results/LF01_hour/comparison.webp)

---

## Project 01 — One-Dimensional Steady-State Heat Conduction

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
