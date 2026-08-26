import os
import json
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()
gemini_key = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=gemini_key)

for m in ["gemini-3.6-flash", "gemini-3.5-flash", "gemini-3.1-flash-lite", "gemini-flash-latest"]:
    try:
        model = genai.GenerativeModel(m)
        g_res = model.generate_content('You are a senior physician. Output JSON: {"predicted_disease": "Common Cold", "confidence": 0.95}')
        print(f"Gemini model '{m}' SUCCESS:\n", g_res.text.strip())
        break
    except Exception as e:
        print(f"Gemini model '{m}' failed:", e)
