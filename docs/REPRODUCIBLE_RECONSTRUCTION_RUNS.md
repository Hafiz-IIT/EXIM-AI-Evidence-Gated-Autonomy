# Reproducible reconstruction run modes

The full v0.4 reconstruction uses the pinned 1,400-case synthetic benchmark, 30 Monte Carlo seeds and the full sensitivity grid. Run it locally with `python scripts/run_reconstruction_v2.py` after `python scripts/generate_benchmark_v04.py` and `python scripts/verify_benchmark_v04.py`.

CI uses `EGA_SMOKE=1 python scripts/run_reconstruction_v2.py`: 2 seeds and a reduced sensitivity grid. Smoke outputs are isolated under `results/reconstruction_v2/smoke/` and must not be cited as the full experiment. The full mode writes to `results/reconstruction_v2/`.

Both modes are synthetic reconstructions on benchmark v0.4, not historical experiment reproduction, real customs data, real model evaluations, or production safety evidence. The manifest records run mode, seed count, source commit and output hashes.
