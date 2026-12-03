# Blood-stage retraining evidence

On 27 October 2026 all 12 blood-stage fits (RGB at learning rates 0.001 and 0.01, grayscale and RGB + occlusion at 0.01; seeds 0–2) were retrained from the prepared training inputs on a Colab Tesla T4, with checkpoints selected on validation data. The training log runs from 23:16:58 to 23:21:38 UTC. The run then executed the default analysis on the saved predictions.

- `summary.json`: run completion and confirmation that saved artifacts were not modified.
- `rgb_*.json`, `gray_*.json`, `rgb_occlusion_*.json`: per-fit receipts with full-precision validation loss and model SHA-256.
- `validation_comparison.json`: reproduced versus saved validation losses (all 12 identical).
- `execution_log.txt`, `reproduction_training_log_*.txt`: raw logs, unedited (they use the notebook's earlier file name).

The model binaries are kept outside the repository. The training cell does not touch the test split.

## Final run, 3 December 2026 (`final_run_20261203/`)

The integrated course notebook was run end to end on a Colab Tesla T4. It refitted all 12 blood-stage heads from scratch (training log 08:17:49 UTC onward) and recomputed the 512 validation and test CNN scores on the GPU.

- `rgb_*.json`, `gray_*.json`, `rgb_occlusion_*.json`: per-fit receipts, all with `"device": "cuda"`.
- `validation_comparison.json`: refitted versus saved validation losses. The largest absolute difference is 4.4e-08 (a newer torch/CUDA build than the October run, so not bit-identical).
- `summary.json`: run summary, including the GPU re-inference check (largest score difference 2.4e-06, identical predicted labels).
- `reproduction_training_log_*.txt`: raw training log, unedited.

The reported results still use the saved models; this run is a reproduction check.
