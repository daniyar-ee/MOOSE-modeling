# 1D steady heat conduction

**Run [ex_1.i](ex_1.i)** from `heat-transfer-01/` with MOOSE on your PATH.

```bash
moose -i ex_1.i
```

From the repository root, use `(cd heat-transfer-01 && moose -i ex_1.i)` instead.

Check the final `center_temperature` in the CSV output. The linear profile from 400 K to 300 K gives **350 K at x = 0.5 m**. The initial guess is also 350 K, so inspect the converged profile in the Exodus output with ParaView to check both endpoints and the slope.

[Model and analytical solution](../#mathematical-model)
