# LF-01 · M4a feedback

**M4** is the family of feedback and heat-capacity studies. This folder contains **M4a**, which changes the feedback coefficients while retaining the M3 heat capacities. [See how M4b, M4c and M4d build on it](../#model-guide).

Run each command from `LF-01/M4/` using a MOOSE executable with scalar ODE support. Each run can overwrite its local CSV.

## [M4a](M4a_feedback.i)

```bash
moose -i M4a_feedback.i Executioner/num_steps=36000
```

Look for `M4a_feedback.csv`. The reference peak is 30.210 MWth and recovery takes 30.6 s after the ramp ends.

The step cap addresses an extra end step and awaits a fresh MOOSE test. See the [complete workflow](../#run-from-this-folder) and [original diagnostics](../#numerical-checks-and-scope).

For a Python-only check of all three reference cases, run `python3 ../verify.py` from here. This uses the saved reference metrics independently of local MOOSE outputs.
