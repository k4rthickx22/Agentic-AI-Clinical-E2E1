import csv
import json
import os
from functools import lru_cache

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")


@lru_cache(maxsize=1)
def load_drugs():
    """Returns list[dict] from drugs.csv -- 156 drug-safety records."""
    path = os.path.join(DATA_DIR, "drugs.csv")
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


@lru_cache(maxsize=1)
def load_treatments():
    """Returns dict keyed by disease name -> treatment info (treatments.json)."""
    path = os.path.join(DATA_DIR, "treatments.json")
    with open(path, encoding="utf-8-sig") as f:
        return json.load(f)


@lru_cache(maxsize=1)
def load_clinical_scope():
    """Returns dict: scope_definitions + per-condition escalation category / red flags."""
    path = os.path.join(DATA_DIR, "clinical_scope.json")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


@lru_cache(maxsize=1)
def load_homecare_conditions():
    """Returns dict of home-care-eligible conditions with discriminating questions."""
    path = os.path.join(DATA_DIR, "homecare_conditions.json")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def drugs_for_disease(disease: str):
    return [d for d in load_drugs() if d.get("disease", "").strip().lower() == disease.strip().lower()]


def scope_for_disease(disease: str):
    scope = load_clinical_scope()
    return scope.get("conditions", {}).get(disease)


def treatment_for_disease(disease: str):
    return load_treatments().get(disease)
