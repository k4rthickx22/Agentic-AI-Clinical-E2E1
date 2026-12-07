"""
Loads the trained TF-IDF + Logistic Regression artifact and exposes a
simple predict() function returning the top-k candidate diseases with
confidence (P_max) as used by the confidence-based LLM fallback gate
(threshold tau = 0.35).
"""
import os
import joblib
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, "models_store", "classifier.joblib")

CONFIDENCE_THRESHOLD = 0.35


class DiseaseClassifier:
    def __init__(self):
        self.loaded = False
        self.vectorizer = None
        self.model = None
        self.labels = []
        self.icd_map = {}
        self._try_load()

    def _try_load(self):
        if os.path.exists(MODEL_PATH):
            artifact = joblib.load(MODEL_PATH)
            self.vectorizer = artifact["vectorizer"]
            self.model = artifact["model"]
            self.labels = artifact["labels"]
            self.icd_map = artifact.get("icd_map", {})
            self.loaded = True

    def is_ready(self) -> bool:
        return self.loaded

    def predict(self, symptom_text: str, top_k: int = 3):
        """
        Returns:
            {
              "top_prediction": str,
              "confidence": float,        # P_max
              "candidates": [(disease, prob), ...] top_k,
              "icd10_code": str | None,
              "needs_llm_fallback": bool
            }
        """
        if not self.loaded:
            raise RuntimeError(
                "Classifier not trained yet. Run: python -m app.ml.train_classifier"
            )

        text = (symptom_text or "").lower().strip()
        X = self.vectorizer.transform([text])
        probs = self.model.predict_proba(X)[0]
        classes = self.model.classes_

        order = np.argsort(probs)[::-1][:top_k]
        candidates = [(classes[i], round(float(probs[i]), 4)) for i in order]

        top_disease, top_conf = candidates[0]

        return {
            "top_prediction": top_disease,
            "confidence": top_conf,
            "candidates": candidates,
            "icd10_code": self.icd_map.get(top_disease),
            "needs_llm_fallback": top_conf < CONFIDENCE_THRESHOLD,
        }


# Singleton instance used across the app
disease_classifier = DiseaseClassifier()
