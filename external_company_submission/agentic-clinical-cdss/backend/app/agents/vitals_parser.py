"""
Parses a reported body temperature out of free-text symptom descriptions,
handling several common phrasings and both °F/°C, so a specific numeric
reading (e.g. "104 F", "39.5 C", "degree 110", "the degree is 110",
"temperature reads 104") is treated as a much stronger signal than the
generic phrase "high fever".

Returns the highest temperature mentioned, normalized to Fahrenheit.
"""
import re
from typing import Optional

_F_PATTERN = re.compile(r"(\d{2,3}(?:\.\d+)?)\s*°?\s*f\b", re.IGNORECASE)
_C_PATTERN = re.compile(r"(\d{2,3}(?:\.\d+)?)\s*°?\s*c\b", re.IGNORECASE)
_DEGREE_AFTER = re.compile(r"(\d{2,3}(?:\.\d+)?)\s*degrees?\b", re.IGNORECASE)

# Connector words that can appear between "degree(s)"/"temperature"/"fever"
# and the actual number, based on how people naturally phrase this:
# "degree is 110", "degree was 110", "degree of 110", "degree 110",
# "temperature reads 104", "temperature reached 104", "fever hit 103".
_CONNECTOR = r"(?:is|was|are|were|of|at|reads?|reached|hit|around|about)?\s*"

_DEGREE_BEFORE = re.compile(r"degrees?\s*" + _CONNECTOR + r"(\d{2,3}(?:\.\d+)?)", re.IGNORECASE)
_TEMP_WORD = re.compile(r"(?:temperature|fever)\s*" + _CONNECTOR + r"(\d{2,3}(?:\.\d+)?)", re.IGNORECASE)


def parse_max_temperature_f(text: str) -> Optional[float]:
    readings = []

    for m in _F_PATTERN.finditer(text):
        readings.append(float(m.group(1)))

    for m in _C_PATTERN.finditer(text):
        c = float(m.group(1))
        readings.append(c * 9 / 5 + 32)

    # Ambiguous-unit patterns ("110 degree", "degree is 110", "temperature reads 104"):
    # body temperatures in Celsius are always < 50, in Fahrenheit always > 50.
    for pattern in (_DEGREE_AFTER, _DEGREE_BEFORE, _TEMP_WORD):
        for m in pattern.finditer(text):
            v = float(m.group(1))
            readings.append(v * 9 / 5 + 32 if v < 50 else v)

    if not readings:
        return None
    return max(readings)
