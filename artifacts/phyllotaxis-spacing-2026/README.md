# Synthetic phyllotaxis spacing example

This is a reproducible mathematical illustration, not data from flowers or a biological model. It compares nearest-neighbour spacing for three specified angles and 200 idealized points. The code uses Python 3 standard library only; run from this directory:

```sh
python spacing.py
python -m unittest test_spacing.py
```

The reported values depend on the chosen radius formula, scale, angle set, point count and floating-point arithmetic. They do not prove any angle globally optimal or establish how plants grow. The paper and findings are in `../../papers/flower-patterns-synthetic-spacing-2026.md`.

Original author-owned code is MIT under the repository `LICENSE.md`; the paper uses CC BY 4.0. Prior work and datasets retain their own terms.
