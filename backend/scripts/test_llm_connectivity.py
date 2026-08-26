import os
import json
from dotenv import load_dotenv

load_dotenv()
groq_key = os.getenv("GROQ_API_KEY")
gemini_key = os.getenv("GEMINI_API_KEY")

print("--- Testing Gemini 2.5 Flash ---")
try:
    import google.generativeai as genai
    genai.configure(api_key=gemini_key)
    model = genai.GenerativeModel("gemini-2.5-flash")
    g_res = model.generate_content('You are a senior physician. Output JSON: {"predicted_disease": "Common Cold", "confidence": 0.95}')
    print("Gemini Output:", g_res.text.strip())
except Exception as e:
    print("Gemini failed:", e)

print("\n--- Testing Groq (openai/gpt-oss-120b) ---")
try:
    from groq import Groq
    client = Groq(api_key=groq_key)
    res = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[{"role": "user", "content": 'Output JSON: {"status": "ok", "doctor": "AI Clinical Senior Physician"}'}],
        response_format={"type": "json_object"}
    )
    print("Groq Output:", res.choices[0].message.content.strip())
except Exception as e:
    print("Groq failed:", e)
