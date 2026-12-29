# Case D · Heat transfer across a helium gap in 3D

**Case D** is a local 3D interface study. **M4d** belongs to a separate system model and varies heat-pipe capacity. [M5a](../LF-01/M5a/) uses a gap estimate from Case D. [See the model guide](../LF-01/#model-guide).

**How much do the facing surfaces separate as the graphite heats up?** In the first second of this MOOSE transient, the estimated clearance grew from 200 to **200.529 µm**. The graphite surface was **10.344 K** warmer than the facing steel surface.

## Check the numbers

**Run [check.py](check.py)** with Python 3.9+ and the standard library. If you are already in `case-d/`, use `python3 check.py`. From the repository root, use the command below.

```bash
python3 case-d/check.py
```

The script reads [six surface samples](surfaces.csv) and [three energy samples](energy.csv) transcribed from the run summaries. It recomputes the temperature drops, clearance changes and relative differences from rounded values. The expected last line is `PASS: three balance samples and the 1 s interface summary`.

**Reproducibility scope.** This check covers the published arithmetic. The full thermomechanical input, raw Exodus fields and restart files are absent, so the check cannot repeat the finite-element solve or field integration. The [mesh input](case_C_3d_mesh.i) was transcribed from the original terminal listing and has not been rerun here. Case D reuses the Case C mesh.

| Interface mesh | Temperature at 0.3 s |
|---|---|
| ![Close-up of the steel wall and graphite mesh](figures/interface.webp) | ![Axial temperature view from 600 to 604.5 K](figures/temperature.webp) |
| Gray steel faces red graphite across the narrow gap. Colors identify regions. | The outer graphite reaches 604.5 K while the inner steel wall stays at 600 K. Colors indicate temperature. |

## How the model works

The model resolves one 1.6 m hexagonal graphite cell surrounding a steel heat-pipe wall. The steel outer radius is 10.5 mm and the graphite bore radius is 10.7 mm. The mesh generator removes the bore interior and the gap volume before extrusion. MOOSE couples the facing surfaces using mortar heat transfer on the displaced mesh.

- **Loading.** Starting at 600 K, the outer graphite boundary heats at 15 K/s. The steel inner wall stays at 600 K. The run covers 1 s of the prescribed 10 s ramp.
- **Coupling.** Thermal expansion changes the clearance. Heat crosses the gap by helium conduction. The reported width uses the difference in mean radial displacements. Local minimum clearance remains unknown.
- **Scope.** This local model excludes radiation, heat-pipe fluid flow and reactor kinetics. It does not establish mechanical contact pressure. The [LF-01 study](../LF-01/) is a separate reduced-order calculation.

| Local geometry | Discretization |
|---|---|
| ![Hexagonal graphite prism with a steel liner](figures/geometry.webp) | ![Extruded solid mesh in ParaView](figures/mesh.webp) |

The run reported 13,068 nodes, 3,456 steel and 6,912 graphite HEX8 elements, and 1,152 QUAD4 elements on each mortar surface.

## What the balance check tells us

At 0.3 s, the volume estimate of thermal energy storage was **16,347.60 W**. Summing the weak-form boundary residuals gave **16,348.22 W**. The relative difference stayed below **0.0038%** over the first three steps. The script divides each absolute difference by the magnitude of the weak-form rate.

Direct integration of the boundary temperature gradient gave **14,922.95 W** at 0.3 s, a difference of **8.72%**. The global balance alone cannot establish local flux accuracy. Mesh and time-step refinement remain open checks.

## Solver history

At 0.8 s the run reached the 15-iteration nonlinear limit. Restarting from 0.7 s with the limit raised to 30 and unchanged tolerances gave 16, 18 and 20 iterations for the last three steps. The time step was 0.1 s. The energy comparison ends at 0.3 s and does not cover the restart.
