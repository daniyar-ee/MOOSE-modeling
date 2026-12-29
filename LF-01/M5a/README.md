# LF-01 · Similar thermal power, different heat-pipe temperatures

**M5a** takes **M4d Full** as its baseline and changes only the graphite–heat pipe conductance. Full counts the entire 4 m pipe length in the heat-capacity estimate. [Model guide and parameter table](../#model-guide)

Over the full hour, the largest simultaneous power difference was **250.6 kW at 700.7 s**, or **0.835%** of nominal thermal power. Yet the peak heat-pipe temperature rise increased from **19.60 to 57.68 K**. Comparing only the two peak power values gives a smaller difference of 33.4 kW with peaks at 886.5 and 897.7 s, respectively.

![Thermal power, component temperature changes, stored energy and feedback reactivity for M4d Full and M5a](LF01_M5a.webp)

[Vector figure (PDF)](LF01_M5a.pdf) · [Full histories (CSV compressed with XZ)](LF01_histories.csv.xz) · [Verification code](verify.py)

## Reproduce the comparison

From the repository root, run the first command with Python 3 and NumPy. The second command also requires Matplotlib and writes the figure to the local `results/` folder.

```bash
python3 LF-01/M5a/verify.py
python3 LF-01/M5a/verify.py --plot
```

Expected verification line: `PASS: 36,001 samples per case and 34 summary checks`.

The script reads the compressed CSV directly. It independently solves the six-group point kinetics and three thermal balances by backward Euler, compares six output histories per case at all 36,001 times, checks the energy balance and reproduces the metrics below. It uses an absolute tolerance of 1e-6 in each column's units for history comparisons. Rounding the exported data raises the reconstructed peak step residual to about 1e-7 MJ. This checks numerical consistency for the same equations and time step. Physical validation remains open.

## What changed

Both cases use the same prescribed heat removal, starting at 30 MW, ramping down to 24 MW over 60–300 s, holding to 600 s and returning to 30 MW over 600–840 s. Only the graphite–heat pipe conductance changes. The figure shows the first 1,200 s of the 3,600 s histories.

| Quantity | M4d Full | M5a |
|---|---:|---:|
| Graphite–heat pipe conductance (MW/K) | 0.50000 | 0.11938 |
| Thermal power range (MWth) | 23.7123–30.2408 | 23.7440–30.2074 |
| Peak fuel temperature rise (K) | 1.707 | 1.690 |
| Peak graphite temperature rise (K) | 7.607 | 7.530 |
| Peak heat-pipe temperature rise (K) | 19.603 | 57.677 |
| Time of peak heat-pipe rise (s) | 323.0 | 345.0 |
| Feedback reactivity range (pcm) | −8.625 to 8.210 | −8.567 to 8.097 |
| Peak stored energy change (MJ) | 106.47 | 156.03 |
| Stored energy change at 600 s (MJ) | 87.532 | 138.635 |
| Integrated absolute power imbalance (MJ) | 245.05 | 340.52 |
| Settling time within ±0.30 MW (s) | 2.1 | 10.8 |
| Within ±0.20 MW (s) | 65.1 | 65.7 |
| Within ±0.15 MW (s) | 77.8 | 83.8 |
| Within ±0.10 MW (s) | 90.7 | 99.0 |

Settling time starts at the end of the return ramp (840 s) and ends when generation enters and remains inside the specified band around 30 MWth through 3,600 s. The [tolerance study](../tolerance/) examines a separate change in heat-pipe capacity.

## Where the additional energy went

At 600 s, the two generation rates differed by only **168 W**, yet the difference in stored energy changes was **51.103 MJ**. Multiplying each node's temperature change by its fixed heat capacity gives the following breakdown.

| Node | Capacity (MJ/K) | M5a minus M4d Full at 600 s (MJ) |
|---|---:|---:|
| Fuel | 4.45 | 0.00643 |
| Graphite | 9.600977 | 0.01215 |
| Heat pipes | 1.335124 | 51.08466 |

The heat-pipe node accounts for **99.96% of the difference between the cases at this instant**. The feedback law uses only fuel and graphite temperature changes. Those two temperatures remained close across cases even as the heat-pipe responses separated.

Over the full hour, the integrated absolute difference between generation and prescribed heat removal increased by 39.0%. This metric sums the magnitude of the imbalance at the end of each 0.1 s step times the step duration. It counts both heat storage and release. It does not measure unmet electrical demand.

## Interpretation and limits

M5a uses an estimate for 876 identical helium gaps based on the [local Case D model](../../case-d/) near 600 K as a proxy for the entire graphite–heat pipe link. The model holds this conductance constant. Additional solid resistances, heat-pipe fluid dynamics and power conversion remain outside the comparison. The three temperature columns report changes from each node's initial state. They cannot establish absolute wall temperatures or operating margins.

The CSV is a combined export from the two MOOSE runs. Power is in MWth, temperature changes in K, stored energy changes in MJ and feedback reactivity in pcm. The last two quantities are derived from the temperature histories. The script reproduces this comparison without a MOOSE installation.
