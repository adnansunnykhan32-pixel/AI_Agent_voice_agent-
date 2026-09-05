#!/usr/bin/env python3
"""
Test script to identify active Groq models.
"""
import os
import sys
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    print("ERROR: GROQ_API_KEY not found in .env file!")
    sys.exit(1)

print("Testing Groq Models...")
print("=" * 60)

from langchain_groq import ChatGroq

# Test multiple models (2026 active models)
models_to_test = [
    "llama-3.2-90b-vision-preview",
    "llama-3.2-11b-vision-instant",
    "qwen/qwen-32b-preview-turbo",
    "gemma-7b-it",
    "groq/llama-3.1-70b-instruct",
]

for model_name in models_to_test:
    try:
        print(f"\nTesting: {model_name}...", end=" ", flush=True)
        llm = ChatGroq(
            model=model_name,
            temperature=0,
            max_tokens=50,
            api_key=api_key
        )
        response = llm.invoke("Reply with 'OK'")
        print("✓ ACTIVE")
        
    except Exception as e:
        error_str = str(e)
        print(f"✗ FAILED")
        print(f"  Error: {error_str[:100]}")

print("\n" + "=" * 60)
