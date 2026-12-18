# Heart Failure Clinical Records

## Part 1 | Data Preparation and Exploratory Analysis

**Pair:** T4Vr2-B1 | **Assignment:** Vr2 / G2, binary classification
**Team:** Becheikh Mohaned, Zadel Adam, Bakir Mahdi Adel
**Date:** 18 November 2026

> Educational use only. The dataset has no clinical value.

## Abstract

This milestone documents provenance, exploratory analysis, conservative data preparation, and the evaluation plan for the UCI Heart Failure Clinical Records dataset. The downloaded source contains 299 patient records and 13 columns, including a binary outcome. No missing cells or exact duplicate rows were observed. The outcome comprises 203 records without a death event and 96 with a death event. The follow-up duration variable, `time`, is excluded from permitted model inputs because it is linked to outcome observation. No model is trained and no predictive performance is reported.

## 1. Study aim and source

The later project will examine binary classification of `death_event` from the 11 variables allowed by the pair-specific assignment. The assigned model is Logistic Regression; the later baseline is `DummyClassifier(strategy="most_frequent")`. This document covers data preparation only.

The source is [UCI Machine Learning Repository, Heart Failure Clinical Records](https://archive.ics.uci.edu/dataset/519) (2020), DOI [10.24432/C5Z89R](https://doi.org/10.24432/C5Z89R), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). It was downloaded on 18 November 2026. The unchanged CSV, original filename, citation, and SHA-256 checksum are in `data/raw/`.

## 2. Exploratory data analysis

Each of the 13 source columns has 299 non-null values. There are no missing cells and no exact duplicate rows. The original data types comprise 10 integer and 3 floating-point columns. Binary indicators and the target are coded 0/1.

| Outcome | Records | Percentage |
|---|---:|---:|
| No death event recorded (0) | 203 | 67.9% |
| Death event recorded (1) | 96 | 32.1% |
| Total | 299 | 100.0% |

The cohort is imbalanced: the no-death class is approximately twice as frequent as the death class. This motivates evaluating both classes in the later phase. It is not a predictive result.

![Observed outcome counts](../figures/target_distribution.png)

### Numeric summaries

| Variable | Median | IQR (25th–75th percentile) | Mean | Observed range |
|---|---:|---:|---:|---:|
| Age (years) | 60.0 | 51.0–70.0 | 60.8 | 40.0–95.0 |
| CPK (mcg/L) | 250.0 | 116.5–582.0 | 581.8 | 23.0–7,861.0 |
| Ejection fraction (%) | 38.0 | 30.0–45.0 | 38.1 | 14.0–80.0 |
| Platelets (kiloplatelets/mL) | 262,000.0 | 212,500.0–303,500.0 | 263,358.0 | 25,100.0–850,000.0 |
| Serum creatinine (mg/dL) | 1.1 | 0.9–1.4 | 1.4 | 0.5–9.4 |
| Serum sodium (mEq/L) | 137.0 | 134.0–140.0 | 136.6 | 113.0–148.0 |
| Follow-up time (days) | 115.0 | 73.0–203.0 | 130.3 | 4.0–285.0 |

Age has a median of 60 years (range 40–95); ejection fraction has a median of 38% (range 14–80%). CPK and serum creatinine have means above their medians, consistent with long upper tails. These are sample descriptions, not clinical thresholds or outcome effects.

![Distributions of numeric fields](../figures/numeric_distributions.png)

Pearson correlations among permitted inputs and the outcome show the largest absolute feature–outcome associations for serum creatinine (r = 0.29), ejection fraction (r = −0.27), and age (r = 0.25). Correlation is descriptive, does not imply causation, and is not used for feature selection.

![Exploratory correlation matrix](../figures/correlation_matrix.png)

## 3. Variable contract and preparation

| Role | Columns / definition |
|---|---|
| Permitted inputs (X) | `age`, `anaemia`, `creatinine_phosphokinase`, `diabetes`, `ejection_fraction`, `high_blood_pressure`, `platelets`, `serum_creatinine`, `serum_sodium`, `sex`, `smoking` |
| Target (y) | `death_event`; 1 = death recorded during follow-up, 0 = no death recorded during follow-up |
| Excluded from X | `time`; follow-up duration (days), linked to outcome observation |
| Processed table | 299 rows × 12 columns (11 inputs + 1 target) |

UCI documents the following meanings and units: age (years); CPK level (mcg/L); ejection fraction (%); platelets (kiloplatelets/mL); serum creatinine (mg/dL); serum sodium (mEq/L); and follow-up duration (days). Anaemia, diabetes, high-blood-pressure, sex, smoking, and outcome are binary fields with no measurement unit specified. UCI describes sex as woman/man; no 0/1 code mapping is inferred here.

The processed table preserves all rows, renames `DEATH_EVENT` to `death_event`, and omits `time`. No imputation, row deletion, unit conversion, transformation, scaling, SMOTE, or feature selection was applied. Plotted extreme values are retained; an IQR rule alone was not considered sufficient justification for deletion. Notebook assertions check the row count, permitted input list, target coding, and exclusion of `time`.

## 4. Evaluation plan, limitations, and open questions

The pair-specific reference is stratified 5-fold cross-validation repeated 3 times, with nested validation for tuning. In a later implementation, outer folds estimate evaluation results; inner stratified CV operates only on each outer-training partition. The outer held-out fold must not guide tuning. Candidate seed: 42. The inner-fold count and exact repeated-CV implementation require course confirmation.

| Experiment | Pair-specific requirement | Part 1 status |
|---|---|---|
| Reference | Stratified 5 folds × 3 repeats; nested tuning | Documented only |
| Split 1 | Stratified 80/20 hold-out, repeated 10 times | Documented only |
| Split 2 | Stratified 50/50 hold-out, repeated 10 times | Documented only |
| Optional | Leave-One-Out | Documented only |
| Reproducibility | Candidate hold-out seeds 42–51 | Proposed; no split generated |

Cross-validation estimates are not independent final test-set results. Reproducible outer reference fold indices were generated and saved in `splits/reference_folds.csv`; no hold-out indices, models, tuning runs, or predictive metrics were generated in this milestone.

The cohort is small (n = 299), so a few observations may affect estimates. These records reflect a particular study and follow-up process and should not automatically be generalized to other populations. Observational associations do not establish causality. The dataset is for educational purposes only and has no clinical value.

### Questions for the instructor

1. The team screenshot shows G1, while the assignment row specifies Vr2 / G2. Is G1 a student-team label?
2. Is a fixed `split_ref` required? The general PDF requests train/test labels, while the pair-specific reference is repeated CV and specifies no fixed hold-out.
3. What inner-fold count and repeated-CV implementation should be used for nested tuning?
4. Which final report length applies: 3–4 pages in the pair sheet or 10 pages in the general PDF? This is a Part 1 milestone report, not the final report.

### References

UCI Machine Learning Repository. (2020). *Heart Failure Clinical Records* [Dataset]. https://doi.org/10.24432/C5Z89R. License: CC BY 4.0.

Chicco, D., & Jurman, G. (2020). Machine learning can predict survival of patients with heart failure from serum creatinine and ejection fraction alone. *BMC Medical Informatics and Decision Making, 20*, 16. https://doi.org/10.1186/s12911-020-1023-5.
