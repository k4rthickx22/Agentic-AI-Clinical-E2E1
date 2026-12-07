"""
Trains the disease classification model described in the project paper:
- Sublinear TF-IDF (unigrams+bigrams+trigrams)
- Class-balanced multiclass Logistic Regression (L-BFGS, C=5.0)
- 5-fold stratified cross-validation report
- Baseline comparison: Multinomial NB, Random Forest, Linear SVM

Run:
    python -m app.ml.train_classifier
Outputs:
    app/models_store/classifier.joblib   (dict: vectorizer + model + label list)
    app/models_store/metrics.json        (CV metrics for all 4 models, for the report/PPT)
"""
import json
import os
import time

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import LinearSVC
from sklearn.metrics import precision_recall_fscore_support, accuracy_score

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "patient_training_deep.csv")
HOMECARE_DATA_PATH = os.path.join(BASE_DIR, "data", "homecare_training.csv")
MODEL_DIR = os.path.join(BASE_DIR, "models_store")
os.makedirs(MODEL_DIR, exist_ok=True)


def load_data():
    df_main = pd.read_csv(DATA_PATH)

    # homecare_training.csv has the same core columns (symptoms, disease,
    # icd10_code, data_source) plus a condition_id we don't need -- merge
    # it in so the classifier gets more training examples for these
    # 15 common, home-manageable conditions instead of leaving this file
    # unused.
    frames = [df_main]
    if os.path.exists(HOMECARE_DATA_PATH):
        df_homecare = pd.read_csv(HOMECARE_DATA_PATH)
        shared_cols = [c for c in ["symptoms", "disease", "icd10_code", "data_source"] if c in df_homecare.columns]
        frames.append(df_homecare[shared_cols])

    df = pd.concat(frames, ignore_index=True)
    df = df.dropna(subset=["symptoms", "disease"])
    df = df.drop_duplicates(subset=["symptoms", "disease"])
    df["symptoms"] = df["symptoms"].astype(str).str.lower().str.strip()
    # keep an icd10 lookup for later use
    icd_map = (
        df.dropna(subset=["icd10_code"])
        .drop_duplicates(subset=["disease"])
        .set_index("disease")["icd10_code"]
        .to_dict()
        if "icd10_code" in df.columns
        else {}
    )
    return df, icd_map


def build_vectorizer():
    return TfidfVectorizer(
        sublinear_tf=True,
        ngram_range=(1, 3),
        min_df=1,
        max_features=20000,
    )


def evaluate_model(name, model, X, y, is_linear_svc=False):
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    preds = cross_val_predict(model, X, y, cv=skf, n_jobs=-1)
    precision, recall, f1, _ = precision_recall_fscore_support(
        y, preds, average="weighted", zero_division=0
    )
    acc = accuracy_score(y, preds)
    return {
        "model": name,
        "precision": round(precision * 100, 1),
        "recall": round(recall * 100, 1),
        "f1_score": round(f1 * 100, 1),
        "accuracy": round(acc * 100, 1),
    }


def main():
    print("Loading data...")
    df, icd_map = load_data()
    print(f"{len(df)} records, {df['disease'].nunique()} disease classes")

    vectorizer = build_vectorizer()
    X = vectorizer.fit_transform(df["symptoms"])
    y = df["disease"].values

    results = []

    print("Evaluating Multinomial Naive Bayes...")
    results.append(evaluate_model("Multinomial Naive Bayes", MultinomialNB(), X, y))

    print("Evaluating Random Forest...")
    results.append(
        evaluate_model(
            "Random Forest",
            RandomForestClassifier(n_estimators=200, class_weight="balanced", random_state=42, n_jobs=-1),
            X,
            y,
        )
    )

    print("Evaluating Linear SVM...")
    results.append(
        evaluate_model("Linear SVM", LinearSVC(class_weight="balanced", C=1.0, max_iter=5000), X, y)
    )

    print("Evaluating TF-IDF + Class-Balanced Logistic Regression...")
    final_model = LogisticRegression(
        class_weight="balanced",
        C=5.0,
        solver="lbfgs",
        max_iter=2000,
    )
    results.append(
        evaluate_model("TF-IDF + Class-Balanced Logistic Regression", final_model, X, y)
    )

    print("\n=== Cross-validated performance (5-fold) ===")
    for r in results:
        print(f"{r['model']:45s} P={r['precision']}  R={r['recall']}  F1={r['f1_score']}  Acc={r['accuracy']}")

    # Fit final model on ALL data for production use
    print("\nFitting final production model on full dataset...")
    t0 = time.time()
    final_model.fit(X, y)
    fit_time_ms = round((time.time() - t0) * 1000, 1)

    labels = sorted(final_model.classes_.tolist())

    artifact = {
        "vectorizer": vectorizer,
        "model": final_model,
        "labels": labels,
        "icd_map": icd_map,
        "trained_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "n_records": len(df),
        "n_classes": int(df["disease"].nunique()),
    }
    joblib.dump(artifact, os.path.join(MODEL_DIR, "classifier.joblib"))

    with open(os.path.join(MODEL_DIR, "metrics.json"), "w") as f:
        json.dump(
            {
                "baseline_comparison": results,
                "n_records": len(df),
                "n_classes": int(df["disease"].nunique()),
                "fit_time_ms": fit_time_ms,
                "vectorizer_config": {
                    "sublinear_tf": True,
                    "ngram_range": [1, 3],
                },
                "model_config": {
                    "solver": "lbfgs",
                    "C": 5.0,
                    "class_weight": "balanced",
                },
            },
            f,
            indent=2,
        )

    print(f"\nSaved model  -> {os.path.join(MODEL_DIR, 'classifier.joblib')}")
    print(f"Saved metrics -> {os.path.join(MODEL_DIR, 'metrics.json')}")


if __name__ == "__main__":
    main()
