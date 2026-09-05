#!/usr/bin/env python3
"""
Query Groq API to list available models.
"""
import os
import requests
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    print("ERROR: GROQ_API_KEY not found!")
    exit(1)

print("Fetching available Groq models from API...\n")

try:
    # Query Groq API for available models
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    response = requests.get(
        "https://api.groq.com/openai/v1/models",
        headers=headers,
        timeout=10
    )
    
    if response.status_code == 200:
        models = response.json().get("data", [])
        print(f"Found {len(models)} available models:\n")
        
        for model in models:
            model_id = model.get("id", "unknown")
            print(f"  ✓ {model_id}")
        
    else:
        print(f"API Error ({response.status_code}): {response.text}")
        
except Exception as e:
    print(f"Error fetching models: {e}")
    print("\nTrying alternative approach with LangChain test...")
    
    # Fallback: test some common model patterns
    from langchain_groq import ChatGroq
    
    common_patterns = [
        "llama-3.2-70b",
        "llama-3.2-90b",
        "llama-3.3-70b",
        "mixtral-8x7b",
        "qwen2-72b",
    ]
    
    print("\nTesting common model patterns:")
    for pattern in common_patterns:
        try:
            print(f"\n  Testing: {pattern}... ", end="", flush=True)
            llm = ChatGroq(model=pattern, temperature=0, max_tokens=10, api_key=api_key, timeout=5)
            llm.invoke("OK")
            print("✓ WORKS")
        except Exception as e:
            error = str(e)[:80]
            print(f"✗ ({error}...)")
