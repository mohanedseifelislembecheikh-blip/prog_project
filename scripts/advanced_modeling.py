"""Leakage-safe advanced model comparison for the T4Vr2-B1 dataset.

This is an exploratory extension to the assignment's Logistic Regression
workflow. All model/threshold selection occurs inside each outer training
fold; the saved outer folds are used only for final evaluation.
"""
from __future__ import annotations

import json
import time
import warnings
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import (ExtraTreesClassifier, GradientBoostingClassifier,
                              HistGradientBoostingClassifier, RandomForestClassifier)
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (average_precision_score, balanced_accuracy_score,
                             brier_score_loss, f1_score, log_loss, precision_score,
                             precision_recall_curve, recall_score, roc_auc_score)
from sklearn.model_selection import RandomizedSearchCV, StratifiedKFold, cross_val_predict
from sklearn.neighbors import KNeighborsClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/processed/dataset_clean.csv"
FOLDS = ROOT / "splits/reference_folds.csv"
OUT = ROOT / "results"
FIGURES = ROOT / "figures/part2"
SEED = 42
INNER_FOLDS = 4
SEARCH_ITERATIONS = 8
FEATURES = ["age", "anaemia", "creatinine_phosphokinase", "diabetes",
            "ejection_fraction", "high_blood_pressure", "platelets",
            "serum_creatinine", "serum_sodium", "sex", "smoking"]
TARGET = "death_event"


def candidates(seed: int):
    """Model families and compact, reproducible parameter search spaces."""
    return {
        "logistic_regression": (
            Pipeline([("scale", StandardScaler()),
                      ("model", LogisticRegression(class_weight="balanced", max_iter=3000,
                                                   solver="liblinear", random_state=seed))]),
            {"model__C": np.logspace(-3, 2, 20),
             "model__l1_ratio": [0.0, 1.0]}),
        "svm_rbf": (
            Pipeline([("scale", StandardScaler()),
                      ("model", SVC(class_weight="balanced", probability=False, random_state=seed))]),
            {"model__C": np.logspace(-2, 2, 20),
             "model__gamma": ["scale", "auto", 0.001, 0.01, 0.1]}),
        "random_forest": (
            RandomForestClassifier(n_estimators=400, class_weight="balanced_subsample",
                                   n_jobs=1, random_state=seed),
            {"max_depth": [None, 3, 5, 8], "min_samples_leaf": [1, 2, 4, 8],
             "max_features": ["sqrt", 0.6, 1.0], "criterion": ["gini", "entropy"]}),
        "extra_trees": (
            ExtraTreesClassifier(n_estimators=400, class_weight="balanced",
                                 n_jobs=1, random_state=seed),
            {"max_depth": [None, 3, 5, 8], "min_samples_leaf": [1, 2, 4, 8],
             "max_features": ["sqrt", 0.6, 1.0], "criterion": ["gini", "entropy"]}),
        "hist_gradient_boosting": (
            HistGradientBoostingClassifier(class_weight="balanced", early_stopping=True,
                                           random_state=seed),
            {"learning_rate": [0.02, 0.04, 0.07, 0.1], "max_iter": [50, 100, 160],
             "max_leaf_nodes": [3, 7, 15], "l2_regularization": [0.0, 0.1, 1.0]}),
        "gradient_boosting": (
            GradientBoostingClassifier(random_state=seed),
            {"learning_rate": [0.02, 0.04, 0.07, 0.1], "n_estimators": [50, 100, 160],
             "max_depth": [1, 2, 3], "min_samples_leaf": [2, 5, 10]}),
        "knn": (
            Pipeline([("scale", StandardScaler()), ("model", KNeighborsClassifier())]),
            {"model__n_neighbors": [5, 7, 9, 13, 17, 21, 27],
             "model__weights": ["uniform", "distance"],
             "model__p": [1, 2]}),
        "mlp": (
            Pipeline([("scale", StandardScaler()),
                      ("model", MLPClassifier(early_stopping=True, max_iter=1200,
                                              random_state=seed))]),
            {"model__hidden_layer_sizes": [(8,), (16,), (32,), (16, 8), (32, 16)],
             "model__alpha": np.logspace(-4, 1, 15),
             "model__learning_rate_init": [0.0005, 0.001, 0.003, 0.01]}),
    }


def threshold_at_recall(y_true, probability, target_recall=0.80):
    precision, recall, thresholds = precision_recall_curve(y_true, probability)
    if not len(thresholds):
        return 0.5
    valid = np.flatnonzero(recall[:-1] >= target_recall)
    if not len(valid):
        return float(thresholds[np.argmax(recall[:-1])])
    # Among thresholds meeting the recall target, use the one with best precision.
    idx = valid[np.argmax(precision[valid])]
    return float(thresholds[idx])


def f1_threshold(y_true, probability):
    precision, recall, thresholds = precision_recall_curve(y_true, probability)
    if not len(thresholds):
        return 0.5
    f1 = 2 * precision[:-1] * recall[:-1] / np.maximum(precision[:-1] + recall[:-1], 1e-12)
    return float(thresholds[int(np.nanargmax(f1))])


def measure(y_true, prob, threshold):
    pred = (np.asarray(prob) >= threshold).astype(int)
    return {
        "threshold": float(threshold),
        "recall_death": float(recall_score(y_true, pred, zero_division=0)),
        "precision_death": float(precision_score(y_true, pred, zero_division=0)),
        "f1_death": float(f1_score(y_true, pred, zero_division=0)),
        "balanced_accuracy": float(balanced_accuracy_score(y_true, pred)),
        "specificity": float(recall_score(y_true, pred, pos_label=0, zero_division=0)),
        "roc_auc": float(roc_auc_score(y_true, prob)),
        "average_precision": float(average_precision_score(y_true, prob)),
        "brier_score": float(brier_score_loss(y_true, prob)),
        "log_loss": float(log_loss(y_true, np.clip(prob, 1e-7, 1 - 1e-7), labels=[0, 1])),
    }


def main():
    OUT.mkdir(exist_ok=True)
    FIGURES.mkdir(parents=True, exist_ok=True)
    data = pd.read_csv(DATA)
    assert data.shape == (299, 13)
    assert data.columns.tolist() == FEATURES + [TARGET, "split_ref"]
    assert "time" not in FEATURES and TARGET not in FEATURES
    X, y = data[FEATURES].copy(), data[TARGET].astype(int)
    folds = pd.read_csv(FOLDS)
    outer = []
    for (rep, fold), part in folds.groupby(["repeat_id", "fold_id"], sort=True):
        tr = part.loc[part.partition.eq("train"), "row_id"].to_numpy() - 1
        te = part.loc[part.partition.eq("test"), "row_id"].to_numpy() - 1
        assert not np.intersect1d(tr, te).size and len(tr) + len(te) == len(y)
        outer.append((int(rep), int(fold), tr, te))
    assert len(outer) == 15

    records, predictions, importances = [], [], []
    for name, (base, space) in candidates(SEED).items():
        print(f"\n=== {name} ===", flush=True)
        for rep, fold, tr, te in outer:
            split_id = f"repeat_{rep}_fold_{fold}"
            x_train, x_test = X.iloc[tr], X.iloc[te]
            y_train, y_test = y.iloc[tr], y.iloc[te]
            inner = StratifiedKFold(n_splits=INNER_FOLDS, shuffle=True,
                                    random_state=SEED + rep * 100 + fold)
            search = RandomizedSearchCV(
                clone(base), space, n_iter=SEARCH_ITERATIONS, scoring="average_precision",
                cv=inner, refit=True, random_state=SEED + rep * 100 + fold,
                n_jobs=-1, return_train_score=False, error_score="raise")
            start = time.perf_counter()
            with warnings.catch_warnings():
                warnings.filterwarnings("ignore", category=UserWarning)
                warnings.filterwarnings("ignore", category=RuntimeWarning)
                search.fit(x_train, y_train)
            fit_seconds = time.perf_counter() - start
            # Cross-fit calibration and thresholds inside the outer training set.
            # The untouched outer fold is only used after all choices are frozen.
            threshold_cv = StratifiedKFold(n_splits=INNER_FOLDS, shuffle=True,
                                           random_state=SEED + rep * 100 + fold + 5000)
            calibrated = CalibratedClassifierCV(
                estimator=clone(search.best_estimator_), method="sigmoid",
                cv=StratifiedKFold(n_splits=3, shuffle=True,
                                   random_state=SEED + rep * 100 + fold),
                ensemble=True)
            oof_prob = cross_val_predict(calibrated, x_train, y_train, cv=threshold_cv,
                                         method="predict_proba", n_jobs=1)[:, 1]
            threshold_f1 = f1_threshold(y_train, oof_prob)
            threshold_recall80 = threshold_at_recall(y_train, oof_prob, 0.80)
            calibrated.fit(x_train, y_train)
            prob = calibrated.predict_proba(x_test)[:, 1]
            model_metrics = {"threshold_0_50": measure(y_test, prob, 0.5),
                             "threshold_train_oof_f1": measure(y_test, prob, threshold_f1),
                             "threshold_train_oof_recall80": measure(y_test, prob, threshold_recall80)}
            records.append({"model": name, "split_id": split_id, "repeat_id": rep,
                            "fold_id": fold, "train_rows": len(tr), "test_rows": len(te),
                            "inner_best_average_precision": float(search.best_score_),
                            "best_params": json.dumps(search.best_params_, sort_keys=True),
                            "fit_and_search_seconds": fit_seconds,
                            "metrics": json.dumps(model_metrics, sort_keys=True)})
            predictions.extend({"model": name, "split_id": split_id, "row_id": int(row_id + 1),
                                "y_true": int(actual), "probability_calibrated": float(p),
                                "threshold_oof_f1": threshold_f1,
                                "threshold_oof_recall80": threshold_recall80}
                               for row_id, actual, p in zip(te, y_test, prob))
            pi = permutation_importance(calibrated, x_test, y_test,
                                       scoring="average_precision", n_repeats=5,
                                       random_state=SEED + rep * 100 + fold, n_jobs=1)
            importances.extend({"model": name, "split_id": split_id, "feature": feature,
                                "importance_mean": float(mean), "importance_std": float(std)}
                               for feature, mean, std in zip(FEATURES, pi.importances_mean,
                                                             pi.importances_std))
            print(f"{split_id}: nested AP={search.best_score_:.3f}, test AP="
                  f"{average_precision_score(y_test, prob):.3f}", flush=True)

    results = pd.DataFrame(records)
    results.to_csv(OUT / "advanced_nested_cv_results.csv", index=False)
    pd.DataFrame(predictions).to_csv(OUT / "advanced_oof_predictions.csv", index=False)
    importance = pd.DataFrame(importances)
    importance.to_csv(OUT / "advanced_permutation_importance.csv", index=False)

    metric_names = ["recall_death", "precision_death", "f1_death", "balanced_accuracy",
                    "specificity", "roc_auc", "average_precision", "brier_score", "log_loss"]
    summary_rows = []
    for model, group in results.groupby("model", sort=False):
        for threshold_name in ("threshold_0_50", "threshold_train_oof_f1",
                               "threshold_train_oof_recall80"):
            vals = pd.DataFrame([json.loads(item)[threshold_name]
                                 for item in group.metrics])
            for metric in metric_names:
                summary_rows.append({"model": model, "threshold_policy": threshold_name,
                                     "metric": metric, "mean": vals[metric].mean(),
                                     "std_across_15_outer_folds": vals[metric].std(ddof=1),
                                     "min_fold": vals[metric].min(), "max_fold": vals[metric].max(),
                                     "outer_fold_count": len(vals)})
    summary = pd.DataFrame(summary_rows)
    summary.to_csv(OUT / "advanced_nested_cv_summary.csv", index=False)
    importance_summary = (importance.groupby(["model", "feature"]).importance_mean
                          .agg(["mean", "std"]).reset_index()
                          .sort_values(["model", "mean"], ascending=[True, False]))
    importance_summary.to_csv(OUT / "advanced_permutation_importance_summary.csv", index=False)

    # Compact visual summary for AP and recall; fold spread is reported in tables.
    plot = summary[summary.metric.isin(["average_precision", "recall_death"])].copy()
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    for ax, metric in zip(axes, ["average_precision", "recall_death"]):
        view = plot[(plot.metric == metric) & (plot.threshold_policy == "threshold_train_oof_f1")]
        view = view.sort_values("mean")
        ax.barh(view.model, view["mean"], xerr=view["std_across_15_outer_folds"],
                color="#1F4E79", alpha=.9, capsize=3)
        ax.set_title(metric.replace("_", " ").title() + " (mean ± fold SD)")
        ax.set_xlim(left=0)
        ax.grid(axis="x", alpha=.2)
    fig.suptitle("Advanced models: repeated nested CV (15 overlapping outer folds)")
    fig.tight_layout()
    fig.savefig(FIGURES / "advanced_model_comparison.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
    print("Saved advanced nested results, summaries, predictions, importances, and figure.")
if __name__ == "__main__":
    main()
