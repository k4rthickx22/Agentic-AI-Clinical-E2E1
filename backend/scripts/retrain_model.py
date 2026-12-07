"""
Retrains the disease_model.pkl with the enriched patient_training_deep.csv
using CalibratedClassifierCV and TF-IDF n-grams for well-calibrated probabilities.
"""
import os
import csv
import joblib
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.calibration import CalibratedClassifierCV
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
CSV_PATH = os.path.join(BASE_DIR, "data", "patient_training_deep.csv")
MODEL_PATH = os.path.join(BASE_DIR, "models", "disease_model.pkl")

HOMECARE_CSV_PATH = os.path.join(BASE_DIR, "data", "homecare_training.csv")

# Load data from both patient_training_deep.csv and homecare_training.csv
symptoms_list, disease_list = [], []
with open(CSV_PATH, newline='', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        s = row.get('symptoms', '').strip()
        d = row.get('disease', '').strip()
        if s and d:
            symptoms_list.append(s)
            disease_list.append(d)

if os.path.exists(HOMECARE_CSV_PATH):
    with open(HOMECARE_CSV_PATH, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            s = row.get('symptoms', '').strip()
            d = row.get('disease', '').strip()
            if s and d:
                symptoms_list.append(s)
                disease_list.append(d)

print(f"Total training samples: {len(symptoms_list)}")
print(f"Unique diseases: {len(set(disease_list))}")

# Stratified Train/Test Split
X_train, X_test, y_train, y_test = train_test_split(
    symptoms_list, disease_list, test_size=0.15, random_state=42, stratify=disease_list
)

# Pipeline: Sublinear TF-IDF + Calibrated Logistic Regression
base_clf = LogisticRegression(
    max_iter=3000,
    C=6.0,
    solver='lbfgs',
    class_weight='balanced',
    random_state=42
)

pipeline = Pipeline([
    ('tfidf', TfidfVectorizer(
        ngram_range=(1, 3),
        min_df=1,
        max_df=0.95,
        sublinear_tf=True,
        analyzer='word'
    )),
    ('clf', CalibratedClassifierCV(estimator=base_clf, method='sigmoid', cv=3))
])

pipeline.fit(X_train, y_train)

# Evaluate on split
y_pred = pipeline.predict(X_test)
acc = accuracy_score(y_test, y_pred)
print(f"\n[OK] Model Test Accuracy: {acc*100:.2f}%")

# Retrain on full dataset and save
pipeline.fit(symptoms_list, disease_list)
joblib.dump(pipeline, MODEL_PATH)
print(f"[OK] Full production model saved to: {MODEL_PATH}")

homecare_model_path = os.path.join(BASE_DIR, "models", "homecare_model.pkl")
joblib.dump(pipeline, homecare_model_path)
print(f"[OK] Homecare production model saved to: {homecare_model_path}")

# Test probe queries
tests = [
    "knee pain and stiffness climbing stairs",
    "sharp lower back pain difficulty bending",
    "twisted ankle sudden swelling acute pain",
    "burning retrosternal heartburn after food",
    "red eye with yellowish gooey crusting morning",
    "spinning dizziness nausea when turning head",
    "burning sensation during urination pelvic ache",
    "high fever retro-orbital pain rash joint ache",
    "i was playing with fire and i accidentally burnt my fingers"
]
for t in tests:
    proba = pipeline.predict_proba([t])[0]
    classes = pipeline.classes_
    top = sorted(zip(classes, proba), key=lambda x: -x[1])[:3]
    print(f"'{t[:40]}...' -> {[(d, f'{round(p*100,1)}%') for d,p in top]}")

