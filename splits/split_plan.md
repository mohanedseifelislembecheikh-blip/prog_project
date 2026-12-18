# Evaluation and Split Plan

Pair: `T4Vr2-B1` (Vr2 / G2); cohort: 299 patients. This file documents the reference evaluation protocol and the split comparisons used in Part 2.

## Reference protocol and generated fold indices

The assignment specifies stratified 5-fold cross-validation repeated 3 times, with nested validation for hyperparameter tuning. Reproducible outer fold indices were generated with `RepeatedStratifiedKFold(n_splits=5, n_repeats=3, random_state=42)` and saved in `reference_folds.csv`.

The CSV has columns `row_id`, `repeat_id`, `fold_id`, and `partition`. `row_id` is 1-based and refers to the original, unchanged raw CSV row order. For each repeat and fold, every patient is labeled `train` or `test`; each patient is assigned to an outer test fold once per repeat. The inner `StratifiedKFold` (shuffled, seed 42, 5 folds) runs only on each outer-training partition. Outer CV summaries are not independent test-set scores.

## Required split experiments

- Stratified 80/20 hold-out, repeated 10 times (seeds 42-51).
- Stratified 50/50 hold-out, repeated 10 times (seeds 42-51).
- Leave-One-Out is optional and was omitted.

Both hold-outs were executed with the tuned pipelines, retuning only inside each training split. Results are in `results/results.csv`.

## `split_ref` definition

`dataset_clean.csv` includes the required `split_ref` column, defined as the workbook's Split 1: a stratified 80/20 hold-out with seed 42. It is documentation only and is never used for model fitting or evaluation; the evaluation reference is the repeated nested cross-validation stored in `reference_folds.csv`.
