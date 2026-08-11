import requests
import sys
import time

BASE_URL = "http://127.0.0.1:8000/api"

def log(test_name, success, detail=""):
    status = "PASS" if success else "FAIL"
    print(f"[{status}] {test_name}: {detail}")

def run_tests():
    print("--- STARTING BACKEND QA AUTOMATION SUITE ---")
    all_passed = True

    # 1. Health check
    try:
        r = requests.get(f"{BASE_URL}/health")
        if r.status_code == 200 and r.json().get("status") == "ok":
            log("Health Check", True, f"Response: {r.json()}")
        else:
            log("Health Check", False, f"Status: {r.status_code}, Body: {r.text}")
            all_passed = False
    except Exception as e:
        log("Health Check", False, str(e))
        return False

    # 2. Registration (random test user)
    timestamp = int(time.time())
    test_email = f"qa_test_{timestamp}@example.com"
    test_pass = "TestPassword123!"
    test_name = "QA Automation Tester"

    token = None
    try:
        payload = {"name": test_name, "email": test_email, "password": test_pass}
        r = requests.post(f"{BASE_URL}/auth/register", json=payload)
        if r.status_code == 200 and "access_token" in r.json():
            token = r.json()["access_token"]
            log("User Registration", True, f"Created user {test_email}")
        else:
            log("User Registration", False, f"Status: {r.status_code}, Body: {r.text}")
            all_passed = False
    except Exception as e:
        log("User Registration", False, str(e))
        all_passed = False

    # 2b. Duplicate Registration (Should fail gracefully with 400)
    try:
        payload = {"name": test_name, "email": test_email, "password": test_pass}
        r = requests.post(f"{BASE_URL}/auth/register", json=payload)
        if r.status_code == 400:
            log("Duplicate Registration Check", True, "Correctly rejected duplicate email")
        else:
            log("Duplicate Registration Check", False, f"Unexpected status: {r.status_code}")
            all_passed = False
    except Exception as e:
        log("Duplicate Registration Check", False, str(e))

    # 3. User Login
    try:
        payload = {"email": test_email, "password": test_pass}
        r = requests.post(f"{BASE_URL}/auth/login", json=payload)
        if r.status_code == 200 and "access_token" in r.json():
            token = r.json()["access_token"]
            log("User Login", True, "Successfully logged in and received Bearer JWT")
        else:
            log("User Login", False, f"Status: {r.status_code}, Body: {r.text}")
            all_passed = False
    except Exception as e:
        log("User Login", False, str(e))
        all_passed = False

    # 3b. Invalid Password Login
    try:
        payload = {"email": test_email, "password": "wrongpassword"}
        r = requests.post(f"{BASE_URL}/auth/login", json=payload)
        if r.status_code == 401:
            log("Invalid Password Check", True, "Correctly rejected wrong password with HTTP 401")
        else:
            log("Invalid Password Check", False, f"Unexpected status: {r.status_code}")
            all_passed = False
    except Exception as e:
        log("Invalid Password Check", False, str(e))

    headers = {"Authorization": f"Bearer {token}"} if token else {}

    # 4. Get Current User Profile (/api/auth/me)
    if token:
        try:
            r = requests.get(f"{BASE_URL}/auth/me", headers=headers)
            if r.status_code == 200 and r.json().get("email") == test_email:
                log("Fetch /auth/me", True, f"User info: {r.json().get('name')}")
            else:
                log("Fetch /auth/me", False, f"Status: {r.status_code}, Body: {r.text}")
                all_passed = False
        except Exception as e:
            log("Fetch /auth/me", False, str(e))
            all_passed = False

    # 5. Update Profile
    if token:
        try:
            updated_name = "QA Automation Tester (Updated)"
            r = requests.put(f"{BASE_URL}/auth/profile/update", json={"name": updated_name}, headers=headers)
            if r.status_code == 200:
                log("Update Profile", True, f"Updated name to '{updated_name}'")
            else:
                log("Update Profile", False, f"Status: {r.status_code}, Body: {r.text}")
                all_passed = False
        except Exception as e:
            log("Update Profile", False, str(e))
            all_passed = False

    # 6. Diagnosis Endpoint (/api/diagnose)
    if token:
        try:
            diag_payload = {
                "name": "Test Patient",
                "age": 45,
                "gender": "male",
                "symptoms": "severe chest pressure, shortness of breath, left arm radiation, sweating",
                "allergies": "penicillin",
                "conditions": "hypertension"
            }
            r = requests.post(f"{BASE_URL}/diagnose", json=diag_payload, headers=headers)
            if r.status_code == 200:
                data = r.json()
                disease = data.get("treatment", {}).get("predicted_disease") or data.get("predicted_disease")
                triage = data.get("triage", {}).get("level") or data.get("triage_level")
                drug = data.get("treatment", {}).get("recommended_drug") or data.get("recommended_drug")
                log("Clinical Diagnosis Multi-Agent API", True, f"Predicted Disease: '{disease}', Triage: '{triage}', Recommended Drug: '{drug}'")
            else:
                log("Clinical Diagnosis Multi-Agent API", False, f"Status: {r.status_code}, Body: {r.text}")
                all_passed = False
        except Exception as e:
            log("Clinical Diagnosis Multi-Agent API", False, str(e))
            all_passed = False

    # 7. User Activity / History (/api/auth/activity)
    if token:
        try:
            r = requests.get(f"{BASE_URL}/auth/activity", headers=headers)
            if r.status_code == 200 and isinstance(r.json(), list):
                log("Fetch User Activity/History", True, f"Records returned: {len(r.json())}")
            else:
                log("Fetch User Activity/History", False, f"Status: {r.status_code}, Body: {r.text}")
                all_passed = False
        except Exception as e:
            log("Fetch User Activity/History", False, str(e))

    # 8. AI Chat endpoint (/api/chat)
    if token:
        try:
            chat_payload = {
                "message": "What should I do if I have high blood pressure?",
                "history": [],
                "language": "en"
            }
            r = requests.post(f"{BASE_URL}/chat", json=chat_payload, headers=headers)
            if r.status_code == 200 and "reply" in r.json():
                reply_snippet = r.json()['reply'][:60].encode('ascii', errors='ignore').decode('ascii')
                log("AI Medical Chat API", True, f"Reply received: '{reply_snippet}...'")
            else:
                log("AI Medical Chat API", False, f"Status: {r.status_code}, Body: {r.text}")
                all_passed = False
        except Exception as e:
            log("AI Medical Chat API", False, str(e))

    # 9. Diagnosis Explanation API (/api/diagnose/explain)
    if token:
        try:
            exp_payload = {
                "disease": "Hypertension",
                "symptoms": "headache, dizziness",
                "age": 50,
                "gender": "male",
                "conditions": "none",
                "allergies": "none",
                "language": "en"
            }
            r = requests.post(f"{BASE_URL}/diagnose/explain", json=exp_payload, headers=headers)
            if r.status_code == 200:
                log("Diagnosis Explanation API", True, "Explanation generated successfully")
            else:
                log("Diagnosis Explanation API", False, f"Status: {r.status_code}, Body: {r.text}")
                all_passed = False
        except Exception as e:
            log("Diagnosis Explanation API", False, str(e))

    print(f"\n--- API SUITE FINISHED. ALL PASSED: {all_passed} ---")
    return all_passed

if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
