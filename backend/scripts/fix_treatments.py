"""Fix corrupted duration/dosage values in treatments.json."""
import json
import os

filepath = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "treatments.json")

with open(filepath, "r", encoding="utf-8") as f:
    content = f.read()

# The original file was written with proper en-dashes (–) but the encoding
# corruption stripped them, turning "3–5" into "35", "5–7" into "57", etc.
# We fix these by pattern-matching the known corrupted values.

replacements = [
    # Duration fixes (exact JSON string matches)
    ('"35 days"', '"3\u20135 days"'),
    ('"57 days"', '"5\u20137 days"'),
    ('"57 days (complete full antibiotic course)"', '"5\u20137 days (complete full antibiotic course)"'),
    ('"710 days"', '"7\u201310 days"'),
    ('"714 days (full course mandatory)"', '"7\u201314 days (full course mandatory)"'),
    ('"57 days with strict medical monitoring"', '"5\u20137 days with strict medical monitoring"'),
    ('"57 days (full antibiotic course must be completed)"', '"5\u20137 days (full antibiotic course must be completed)"'),
    ('"710 days antibiotic course"', '"7\u201310 days antibiotic course"'),
    ('"57 days acute', '"5\u20137 days acute'),
    ('"13 days (limit analgesic', '"1\u20133 days (limit analgesic'),
    ('"1530 min', '"15\u201330 min'),
    # Complex ones with pipe chars
    ('36 months (until iron stores replenish', '3\u20136 months (until iron stores replenish'),
    ('48 weeks (H. pylori', '4\u20138 weeks (H. pylori'),
    ('612 months preventive', '6\u201312 months preventive'),
    ('37 days (uncomplicated UTI)', '3\u20137 days (uncomplicated UTI)'),
    ('1014 days for complicated UTI', '10\u201314 days for complicated UTI'),
    ('1218 months antithyroid', '12\u201318 months antithyroid'),
    ('35 days (viral)', '3\u20135 days (viral)'),
    ('57 days (bacterial', '5\u20137 days (bacterial'),
    # Dosage fixes
    ('every 68 hours', 'every 6\u20138 hours'),
    ('every 46 hours', 'every 4\u20136 hours'),
    ('2550mcg once daily', '25\u201350mcg once daily'),
    ('every 68 weeks', 'every 6\u20138 weeks'),
    ('1030mg daily', '10\u201330mg daily'),
    ('Ciprofloxacin 500mg twice daily for 714 days', 'Ciprofloxacin 500mg twice daily for 7\u201314 days'),
    ('1020 units', '10\u201320 units'),
    ('510 units', '5\u201310 units'),
    ('510% body weight', '5\u201310% body weight'),
    ('48 times daily', '4\u20138 times daily'),
    # Lifestyle text fixes
    ('810 glasses', '8\u201310 glasses'),
    ('23 days', '2\u20133 days'),
    ('23 litres', '2\u20133 litres'),
    ('23 hours', '2\u20133 hours'),
    ('23 times daily', '2\u20133 times daily'),
    ('78 hours', '7\u20138 hours'),
    ('1014 days', '10\u201314 days'),
    ('5.76.4%', '5.7\u20136.4%'),
    ('100125 mg/dL', '100\u2013125 mg/dL'),
    # Fix corrupted special characters (em dash used as separator became \u201c etc)
    ('\u201c', '\u2013'),
]

for old, new in replacements:
    content = content.replace(old, new)

# Validate JSON
data = json.loads(content)

# Write back
with open(filepath, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2, ensure_ascii=False)

print(f"Fixed treatments.json \u2014 {len(data)} disease entries")
for disease, info in data.items():
    d = info.get("duration", "")
    if d:
        print(f"  {disease}: {d[:90]}")
