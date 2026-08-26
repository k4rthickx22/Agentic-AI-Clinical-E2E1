import os
from dotenv import load_dotenv

load_dotenv()
groq_key = os.getenv("GROQ_API_KEY")
gemini_key = os.getenv("GEMINI_API_KEY")

print("--- Listing Groq Models ---")
try:
    from groq import Groq
    client = Groq(api_key=groq_key)
    models = client.models.list()
    for m in models.data:
        print("  Groq model:", m.id)
except Exception as e:
    print("Groq list failed:", e)

print("\n--- Listing Gemini Models ---")
try:
    import google.generativeai as genai
    genai.configure(api_key=gemini_key)
    for m in genai.list_models():
        if "generateContent" in m.supported_generation_methods:
            print("  Gemini model:", m.name)
except Exception as e:
    print("Gemini list failed:", e)
