# LF-01 · Power recovery and the tolerance band

**M4c**, **M4d Full** and **M4d Active** differ only in the assumed heat-pipe capacity. Full counts the entire 4 m pipe. Active counts the 1.6 m active section. [Model guide and parameter table](../#model-guide)

**Each heat-pipe capacity case achieved the shortest settling time over part of the tolerance range.** The same three simulated power histories give three different winners when the tolerance half-width changes by just 3 kW.

| Half-width around 30 MWth | M4c (s) | M4d Full (s) | M4d Active (s) |
|---:|---:|---:|---:|
| ±0.240 MW | **35.4** | 48.8 | 46.0 |
| ±0.241 MW | 35.3 | **4.5** | 45.0 |
| ±0.243 MW | 35.2 | 4.5 | **2.0** |

![Settling time versus tolerance, with a close-up of the two M4d overshoot thresholds](LF01_tolerance.webp)

## Why the curves jump

After the ramp ends at 840 s, settling starts at the first 0.1 s sample for which thermal generation remains inside the inclusive band through 3,600 s. A result of zero means the entire remaining trace was already in band.

M4d Full overshoots by about 0.240815 MW and M4d Active by 0.242035 MW. Between those peaks, the Full overshoot fits inside the band while the Active overshoot still delays settling. That gives Full a narrow lead over a **1.22 kW** interval in half-width. At half-widths of about 0.352167 MW and above through 0.50 MW, both M4d cases settle at zero seconds.

[All 491 sampled half-widths](sweep.csv) · [Ranking intervals from the time histories](fastest.csv)

The intervals use the maximum absolute deviation remaining at each sample. Their boundaries can fall between the 1 kW increments in the sweep table.

## Reproduce the comparison

From the repository root, use Python 3 with NumPy and Matplotlib. The independent backward Euler calculation takes the same 0.1 s steps as the reported runs.

```bash
python3 LF-01/tolerance/LF01_sweep.py --reference
diff -u LF-01/tolerance/sweep.csv results/LF01_reference/sweep.csv
```

The published sweep comes from MOOSE CSV postprocessing. The independent calculation matched all 1,473 reported settling times at the displayed precision. A matching table produces no diff output. The raw M4c and M4d histories are omitted. If available, run the script without `--reference` from the directory containing `M4c/M4c_graphite.csv`, `M4d_full/M4d_full.csv` and `M4d_active/M4d_active.csv`.

## Scope

The three cases use the M4a feedback law and fixed fuel and graphite capacities of 4.45 and 9.600977 MJ/K. The assumed heat-pipe capacities are 10 (M4c), 1.335124 (Full) and 0.534049 MJ/K (Active). Full and Active represent different assumed lengths contributing to heat storage. The comparison concerns thermal generation under prescribed removal. The narrow interval depends on the sampled peaks and needs a time-step sensitivity check before physical interpretation.
