"""
Test script to identify active Groq models and their availability.
"""
import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    print("ERROR: GROQ_API_KEY not found in .env file!")
    exit(1)

# List of commonly available Groq models to test
models_to_test = [
    "llama-3.3-70b-versatile",
    "llama-3.1-70b-versatile",
    "llama-3.1-8b-instant",
    "mixtral-8x7b-32768",
    "qwen/qwen2-7b-instruct",
]

print("Testing Groq Model Availability...\n" + "="*50)

active_models = []

for model in models_to_test:
    try:
        print(f"\nTesting model: {model}")
        llm = ChatGroq(
            model=model,
            temperature=0,
            max_tokens=50,
            api_key=api_key,
            timeout=5
        )
        
        # Simple test invocation
        response = llm.invoke("Reply with just 'OK'")
        print(f"✓ {model}: ACTIVE")
        active_models.append(model)
        
    except Exception as e:
        error_msg = str(e).lower()
        if "404" in error_msg or "not found" in error_msg:
            print(f"✗ {model}: NOT FOUND (404)")
        elif "400" in error_msg or "decommissioned" in error_msg:
            print(f"✗ {model}: DECOMMISSIONED (400)")
        elif "429" in error_msg or "rate limit" in error_msg:
            print(f"⚠ {model}: RATE LIMITED (429) - but model exists")
            active_models.append(model + " [rate-limited]")
        else:
            print(f"✗ {model}: ERROR - {str(e)[:60]}")

print("\n" + "="*50)
print(f"\nActive Models Found: {len([m for m in active_models if '[rate-limited]' not in m])}")
for model in active_models:
    print(f"  - {model}")

if active_models:
    best_model = [m for m in active_models if "[rate-limited]" not in m][0]
    print(f"\n✓ RECOMMENDED MODEL: {best_model}")
