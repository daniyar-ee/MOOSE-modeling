# LF-01 · M3 feedback cases

**M3** compares temperature feedback in a three-node model. Mean uses the average temperature change of fuel, graphite and heat pipes. Fuel uses only the fuel temperature change. Both inputs extend the final hold to 3,600 s. [Full model guide](../#model-guide)

Run each command from `LF-01/M3_extended/` using a MOOSE executable with scalar ODE support. Each run can overwrite its local CSV.

## [M3 Mean](M3_mean.i)

```bash
moose -i M3_mean.i Executioner/num_steps=36000
```

Look for `M3_mean.csv`. The reference peak is 32.885 MWth and recovery takes 1040.9 s after the ramp ends.

## [M3 Fuel](M3_fuel.i)

```bash
moose -i M3_fuel.i Executioner/num_steps=36000
```

Look for `M3_fuel.csv`. The reference peak is 32.177 MWth and recovery takes 579.7 s after the ramp ends.

The step cap addresses an extra end step and awaits a fresh MOOSE test. See the [complete workflow](../#run-from-this-folder) and [original diagnostics](../#numerical-checks-and-scope).

For a Python-only check of all three reference cases, run `python3 ../verify.py` from here. This uses the saved reference metrics independently of local MOOSE outputs.
