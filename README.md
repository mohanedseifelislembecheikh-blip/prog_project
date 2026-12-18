# T4Vr2-B1 Heart Failure Clinical Records

Pair **T4Vr2-B1** | Assignment **Vr2 / G2** (binary classification) | Target `death_event`.
Team: Becheikh Mohaned, Zadel Adam, Bakir Mahdi Adel.
All project narrative is in English. The dataset is for teaching only and has no clinical value.

## Reproduce

1. Use Python 3.12 and install pinned versions: `python -m pip install -r requirements.txt`.
2. From the repository root (the directory containing this README), open `notebooks/T4Vr2-B1_01_part1_data_preparation.ipynb` in Jupyter and choose **Run All**.
   It writes `data/processed/dataset_clean.csv` (299 x 13, including `split_ref`) and `splits/reference_folds.csv`.
3. Open `notebooks/T4Vr2-B1_02_part2_modeling.ipynb` from the same project root and choose **Run All**.
   It reads the cleaned CSV and fold indices and writes `results/results.csv`, `results/tuning_cv_results.csv`, `results/metrics_summary.csv` and figures under `figures/part2/`.
4. For the optional advanced comparison, run `python scripts/advanced_modeling.py` or open `notebooks/T4Vr2-B1_03_advanced_modeling.ipynb` from this project root.

The Part 1 and Part 2 notebooks execute end-to-end. Source provenance, UCI DOI, CC BY 4.0 license, citation, download date and SHA-256 are in `data/raw/SOURCE.txt`.

## Protocol

- Assigned model: Logistic Regression. Baseline: `DummyClassifier(strategy="most_frequent")`.
- Inputs are the 11 approved features; `time` is excluded and the target is `death_event`.
- Reference: saved stratified 5-fold outer folds repeated 3 times (15 outer evaluations). Nested tuning uses shuffled 5-fold `StratifiedKFold` with seed 42 inside each outer training partition. The workbook does not specify the inner-fold count, so five folds is a documented implementation choice.
- Tuning grid `C={0.01, 0.1, 1, 10}` and `penalty={l1, l2}`; fixed `solver="liblinear"`, `class_weight="balanced"`, `max_iter=1000`. Average precision selects configurations and operationalises the reported PR-AUC.
- Scaled and unscaled pipelines are compared; stratified 80/20 and 50/50 hold-outs are run for seeds 42–51, retuning only inside each training split. The specified optional ablation removes `serum_creatinine` and `ejection_fraction`. Optional Leave-One-Out is omitted.
- `dataset_clean.csv` includes the required `split_ref` column, defined as the workbook's Split 1 (stratified 80/20 hold-out, seed 42). It is documentation only and is never used for model fitting or evaluation; the evaluation reference is the repeated nested cross-validation. Outer repeated-CV results are not independent test-set scores.
- The project prompt prohibits SMOTE, so the workbook's SMOTE comparison is not run.

## Advanced model extension

The assignment Logistic Regression analysis remains the required reference. An
optional exploratory extension compares Logistic Regression, RBF SVM, Random
Forest, Extra Trees, histogram gradient boosting, gradient boosting, KNN, and a
small multilayer perceptron. Run it from this project root with:

```bash
python scripts/advanced_modeling.py
```

The extension reuses the saved 3 × 5 outer folds. Each model's hyperparameters
are selected with randomized inner cross-validation using average precision.
Probability calibration and F1/80%-recall decision thresholds are fit using
training rows only; untouched outer folds are used for evaluation. Outputs are
written to `results/advanced_nested_cv_results.csv`,
`results/advanced_nested_cv_summary.csv`,
`results/advanced_oof_predictions.csv`, and the permutation-importance files.
The comparison chart is `figures/part2/advanced_model_comparison.png`.

These are exploratory estimates from only 299 records. Repeated outer folds
overlap, so their standard deviations are descriptive rather than independent
confidence intervals. Model search can select unstable patterns in a small
dataset; no result is a clinical prediction claim. `time` remains excluded,
and the extension does not use SMOTE or any information from the outer test
folds to select models or thresholds.

In the recorded run, Gradient Boosting had the highest mean outer-fold average
precision (0.678; fold SD 0.107), compared with 0.638 (0.090) for Logistic
Regression in the same extension. The fold range was wide, and model-family
selection adds optimism; treat this as a hypothesis for further validation,
not proof that Gradient Boosting is superior.

## Deliverables

- Final report (Word and PDF, with cover page, auto table of contents, executive summary, styled tables, numbered figures and callout boxes): `reports/T4Vr2-B1_report_Becheikh_Zadel_Bakir.docx` and its PDF export.
- Presentation (13 slides, 16:9, native charts, speaker notes on every slide): `presentations/final/T4Vr2-B1_presentation_Becheikh_Zadel_Bakir.pptx` and its PDF export.
- Executed notebooks: `notebooks/T4Vr2-B1_01_part1_data_preparation.ipynb`, `notebooks/T4Vr2-B1_02_part2_modeling.ipynb`.
- Part 1 milestone report: `reports/part1_report.md` and `reports/part1_report.pdf`.
- Data and results: `data/processed/dataset_clean.csv`, `results/results.csv` (required columns), `results/tuning_cv_results.csv`, `results/metrics_summary.csv`.
- Figures: `figures/` and `figures/part2/`.
- Advanced model comparison: `notebooks/T4Vr2-B1_03_advanced_modeling.ipynb`, `scripts/advanced_modeling.py`, plus the advanced result files listed above.

## Open items before submission

- **Group comparison (pending).** Only the peer `T4Vr2-B5` (Decision Tree) result file was received. Report section 6.1 and presentation slide 7 must be completed with `T4Vr2-B2` (KNN), `T4Vr2-B3` (SVM), `T4Vr2-B4` (Random Forest) and `T4Vr2-B6` (MLP).
- Instructor questions: (1) screenshot `G1` vs workbook `G2`; (2) report length 3–4 pages (workbook) vs 10 pages (general PDF); (3) whether SMOTE is required despite the prompt's prohibition.
