#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
command -v moose
python3 verify.py
cases=(trial_0p5 trial_2p0)
out=$(mktemp -d "$PWD/run.XXXXXX")
echo "Outputs in $out"
for c in "${cases[@]}"; do
  cp "$c.i" "$out/"
  (cd "$out" && moose -i "$c.i" --check-input)
done
for c in "${cases[@]}"; do
  echo "Running $c"
  (cd "$out" && moose -i "$c.i" Executioner/num_steps=36000 > "$c.log" 2>&1)
  python3 check.py "$out/$c.csv"
done
