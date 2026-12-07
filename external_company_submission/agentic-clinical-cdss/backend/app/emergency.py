"""
Static emergency-contact information surfaced alongside every consultation
result (more prominently when severity is HIGH or the triage stage
escalates). This is informational only -- it never blocks or replaces
the deterministic safety/treatment pipeline.
"""
import os
from dotenv import load_dotenv

load_dotenv()

# India defaults; override via .env for other regions.
AMBULANCE_NUMBER = os.getenv("EMERGENCY_AMBULANCE_NUMBER", "108")
NATIONAL_EMERGENCY_NUMBER = os.getenv("EMERGENCY_NATIONAL_NUMBER", "112")
POISON_CONTROL_NUMBER = os.getenv("EMERGENCY_POISON_CONTROL_NUMBER", "1800-11-6117")


def get_emergency_contacts() -> dict:
    return {
        "ambulance_number": AMBULANCE_NUMBER,
        "national_emergency_number": NATIONAL_EMERGENCY_NUMBER,
        "poison_control_number": POISON_CONTROL_NUMBER,
        "nearby_hospitals_search_url": "https://www.google.com/maps/search/hospitals+near+me",
        "note": "These are general emergency contacts. In a life-threatening emergency, call your local emergency number immediately.",
    }
