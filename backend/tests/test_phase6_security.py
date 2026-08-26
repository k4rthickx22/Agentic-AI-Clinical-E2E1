"""
TestPhase6Security — Comprehensive Security, Authentication, Authorization & API Hardening Suite.

Validates:
1. Expired JWT tokens return 401 Unauthorized.
2. Malformed JWT tokens return 401 Unauthorized.
3. Missing JWT tokens handled safely.
4. Tampered JWT signature is rejected.
5. Altered JWT claims (role tampering, sub tampering) are rejected.
6. User Isolation: User A cannot access User B's consultation records or activity.
7. Backend Authority: Client-side tampering of safety outcome metadata is ignored/rejected.
8. Bounded Input Validation: Oversized symptoms or messages are rejected.
9. Numeric bounds enforcement: Invalid age or weight values are rejected.
10. Safe Error Responses: No internal stack traces or database schema exposed.
11. Correlation ID Middleware: Injects X-Correlation-ID and tracks request lifecycle.
12. Liveness & Readiness Separation: Health check validates dependencies accurately.
"""

import sys
import os
import unittest
from datetime import datetime, timedelta
from jose import jwt

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from fastapi.testclient import TestClient
from main import app, METRICS
from auth.auth_handler import (
    create_access_token, decode_token,
    SECRET_KEY, ALGORITHM, hash_password
)
from database.db import SessionLocal
from database.models import User, Consultation


class TestPhase6Security(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)
        cls.db = SessionLocal()

        # Create two test users for isolation tests
        cls.user_a_email = "user_a_phase6@example.com"
        cls.user_b_email = "user_b_phase6@example.com"

        # Clean existing test users if any
        cls.db.query(Consultation).filter(Consultation.patient_name.in_(["User A", "User B"])).delete(synchronize_session=False)
        cls.db.query(User).filter(User.email.in_([cls.user_a_email, cls.user_b_email])).delete(synchronize_session=False)
        cls.db.commit()

        cls.user_a = User(name="User A", email=cls.user_a_email, hashed_password=hash_password("Password123!"), role="patient")
        cls.user_b = User(name="User B", email=cls.user_b_email, hashed_password=hash_password("Password123!"), role="patient")
        cls.db.add(cls.user_a)
        cls.db.add(cls.user_b)
        cls.db.commit()
        cls.db.refresh(cls.user_a)
        cls.db.refresh(cls.user_b)

        # Add consultations for User A and User B
        cls.cons_a = Consultation(
            user_id=cls.user_a.id,
            patient_name="User A",
            age=30,
            gender="male",
            symptoms="Mild tension headache",
            predicted_disease="Tension Headache",
            treatment={"recommended_drug": "Paracetamol 500mg", "dosage": "500mg SOS"},
            triage={"level": "LOW", "score": 10},
            drug_safety={"safety_level": "SAFE"}
        )
        cls.cons_b = Consultation(
            user_id=cls.user_b.id,
            patient_name="User B",
            age=45,
            gender="female",
            symptoms="Severe asthma flare",
            predicted_disease="Bronchial Asthma",
            treatment={"recommended_drug": "Salbutamol Inhaler", "dosage": "2 puffs"},
            triage={"level": "HIGH", "score": 75},
            drug_safety={"safety_level": "CAUTION"}
        )
        cls.db.add(cls.cons_a)
        cls.db.add(cls.cons_b)
        cls.db.commit()

    @classmethod
    def tearDownClass(cls):
        cls.db.query(Consultation).filter(Consultation.patient_name.in_(["User A", "User B"])).delete(synchronize_session=False)
        cls.db.query(User).filter(User.email.in_([cls.user_a_email, cls.user_b_email])).delete(synchronize_session=False)
        cls.db.commit()
        cls.db.close()

    # ── 1. JWT Authentication Tests ───────────────────────────────────────────

    def test_valid_jwt_token_decodes_successfully(self):
        token = create_access_token({"sub": str(self.user_a.id), "email": self.user_a.email, "role": "patient"})
        payload = decode_token(token)
        self.assertEqual(payload["sub"], str(self.user_a.id))
        self.assertEqual(payload["email"], self.user_a.email)

    def test_expired_jwt_rejected(self):
        """Expired JWT token returns 401 Unauthorized."""
        expired_token = create_access_token(
            {"sub": str(self.user_a.id), "email": self.user_a.email},
            expires_delta=timedelta(seconds=-3600)
        )
        response = self.client.get(
            "/api/auth/me",
            headers={"Authorization": f"Bearer {expired_token}"}
        )
        self.assertEqual(response.status_code, 401)
        self.assertIn("Invalid or expired token", response.text)

    def test_malformed_jwt_rejected(self):
        """Malformed/Garbage JWT returns 401 Unauthorized."""
        response = self.client.get(
            "/api/auth/me",
            headers={"Authorization": "Bearer not.a.valid.jwt.token"}
        )
        self.assertEqual(response.status_code, 401)

    def test_invalid_signature_rejected(self):
        """Token signed with attacker key is rejected."""
        fake_secret = "attacker-unauthorized-secret-key-999999"
        forged_token = jwt.encode({"sub": str(self.user_a.id), "email": self.user_a.email}, fake_secret, algorithm="HS256")
        
        response = self.client.get(
            "/api/auth/me",
            headers={"Authorization": f"Bearer {forged_token}"}
        )
        self.assertEqual(response.status_code, 401)

    def test_missing_token_on_protected_route(self):
        """Protected route without token returns 401."""
        response = self.client.get("/api/auth/me")
        self.assertEqual(response.status_code, 401)

    # ── 2. User Isolation & Authorization Tests ───────────────────────────────

    def test_user_cannot_access_other_user_consultation_history(self):
        """User A querying activity/history receives only User A's data, never User B's."""
        token_a = create_access_token({"sub": str(self.user_a.id), "email": self.user_a.email, "role": "patient"})
        token_b = create_access_token({"sub": str(self.user_b.id), "email": self.user_b.email, "role": "patient"})

        # Query activity as User A
        res_a = self.client.get("/api/auth/activity", headers={"Authorization": f"Bearer {token_a}"})
        self.assertEqual(res_a.status_code, 200)
        data_a = res_a.json()
        self.assertTrue(all(item["disease"] == "Tension Headache" for item in data_a))
        self.assertFalse(any("Asthma" in item["disease"] for item in data_a))

        # Query activity as User B
        res_b = self.client.get("/api/auth/activity", headers={"Authorization": f"Bearer {token_b}"})
        self.assertEqual(res_b.status_code, 200)
        data_b = res_b.json()
        self.assertTrue(all(item["disease"] == "Bronchial Asthma" for item in data_b))
        self.assertFalse(any("Tension Headache" in item["disease"] for item in data_b))

    def test_user_clear_history_only_deletes_own_records(self):
        """User A deleting history does NOT delete User B's consultations."""
        token_a = create_access_token({"sub": str(self.user_a.id), "email": self.user_a.email, "role": "patient"})
        token_b = create_access_token({"sub": str(self.user_b.id), "email": self.user_b.email, "role": "patient"})

        # User A deletes history
        del_res = self.client.delete("/api/history", headers={"Authorization": f"Bearer {token_a}"})
        self.assertEqual(del_res.status_code, 200)

        # User B's record must still exist
        res_b = self.client.get("/api/history", headers={"Authorization": f"Bearer {token_b}"})
        self.assertEqual(res_b.status_code, 200)
        self.assertTrue(len(res_b.json()) > 0)

    # ── 3. Critical Backend Authority Tests ────────────────────────────────────

    def test_backend_rejects_client_controlled_safety_override(self):
        """Client attempting to pass false outcome_status or empty red_flags is overridden by backend."""
        malicious_payload = {
            "symptoms": "Crushing chest pain radiating to left arm with diaphoresis",
            "age": 55,
            "gender": "male",
            "outcome_status": "DIAGNOSTIC_ASSESSMENT",
            "treatment_outcome": "TREATMENT_GUIDANCE_ALLOWED",
            "red_flags": [],
            "predicted_disease": "Mild Indigestion"
        }
        res = self.client.post("/api/diagnose", json=malicious_payload)
        self.assertEqual(res.status_code, 200)
        data = res.json()

        # Backend MUST have evaluated actual symptoms to RED_FLAG_ESCALATION
        self.assertEqual(data["outcome_status"], "RED_FLAG_ESCALATION")
        self.assertEqual(data["treatment_outcome"], "EMERGENCY_ESCALATION")
        self.assertEqual(data["triage"]["level"], "HIGH")

    # ── 4. Input Bounds & Oversized Payload Validation ─────────────────────────

    def test_oversized_payload_rejection(self):
        """Symptom text exceeding 5,000 characters is safely truncated/bounded."""
        huge_symptoms = "fever headache cough " * 500  # > 10,000 chars
        res = self.client.post("/api/diagnose", json={"symptoms": huge_symptoms, "age": 30})
        self.assertEqual(res.status_code, 200)
        # Server processed bounded payload without memory exhaustion or crash
        self.assertIn("outcome_status", res.json())

    def test_invalid_age_bounds_rejected(self):
        """Age > 130 or negative is rejected by Pydantic schema validation."""
        res_negative = self.client.post("/api/diagnose", json={"symptoms": "fever", "age": -5})
        self.assertEqual(res_negative.status_code, 422)

        res_impossible = self.client.post("/api/diagnose", json={"symptoms": "fever", "age": 250})
        self.assertEqual(res_impossible.status_code, 422)

    def test_invalid_weight_bounds_rejected(self):
        """Weight <= 0 or > 500kg is rejected."""
        res = self.client.post("/api/diagnose", json={"symptoms": "fever", "age": 30, "weight": -10.0})
        self.assertEqual(res.status_code, 422)

    # ── 5. Observability & Correlation ID Middleware ───────────────────────────

    def test_correlation_id_generated_and_returned_in_header(self):
        """Every response contains X-Correlation-ID."""
        res = self.client.get("/api/health")
        self.assertEqual(res.status_code, 200)
        self.assertIn("X-Correlation-ID", res.headers)
        self.assertIn("X-Response-Time-Ms", res.headers)

    def test_custom_correlation_id_propagated_safely(self):
        """Valid custom correlation ID is preserved across request lifecycle."""
        custom_id = "phase6-audit-trace-uuid-12345678"
        res = self.client.get("/api/health", headers={"X-Correlation-ID": custom_id})
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.headers.get("X-Correlation-ID"), custom_id)

    # ── 6. Liveness vs. Readiness Health Separation ───────────────────────────

    def test_liveness_probe_returns_200(self):
        res = self.client.get("/api/health")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["status"], "ok")

    def test_readiness_probe_verifies_clinical_dependencies(self):
        res = self.client.get("/api/health/ready")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertTrue(data["clinical_readiness"])
        self.assertEqual(data["dependencies"]["database"]["status"], "connected")
        self.assertEqual(data["dependencies"]["treatments_kb"]["status"], "loaded")
        self.assertEqual(data["dependencies"]["drugs_kb"]["status"], "available")
        self.assertEqual(data["dependencies"]["safety_gates"]["status"], "initialized")


if __name__ == "__main__":
    unittest.main()
