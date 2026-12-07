import sqlite3
import json

conn = sqlite3.connect("clinic.db")
cursor = conn.cursor()
cursor.execute("SELECT id, patient_name, age, gender, symptoms, predicted_disease, treatment, triage, created_at FROM consultations ORDER BY id DESC LIMIT 5")
rows = cursor.fetchall()

for row in rows:
    print(f"ID: {row[0]}")
    print(f"Time: {row[8]}")
    print(f"Patient: {row[1]} | Age: {row[2]} | Gender: {row[3]}")
    print(f"Symptoms: {row[4]}")
    print(f"Disease: {row[5]}")
    try:
        triage = json.loads(row[7])
        print(f"Triage: {triage.get('level')} (score: {triage.get('score')})")
    except:
        print(f"Triage Raw: {row[7]}")
    try:
        treatment = json.loads(row[6])
        print(f"Recommended Drug: {treatment.get('recommended_drug')}")
    except:
        pass
    print("-" * 50)
conn.close()
