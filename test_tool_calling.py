#!/usr/bin/env python3
"""
Test which available Groq models support tool calling.
"""
import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.tools import tool

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    print("ERROR: GROQ_API_KEY not found!")
    exit(1)

# Simple test tool
@tool
def test_tool(query: str) -> str:
    """Test tool for function calling."""
    return f"Tested: {query}"

# Models to test for tool calling support
models_to_test = [
    "openai/gpt-oss-120b",
    "openai/gpt-oss-20b",
    "qwen/qwen3.8-27b",
    "qwen/qwen3.6-27b",
    "allam-2-7b",
]

print("Testing Groq models for tool calling support...\n")
print("=" * 60)

for model_name in models_to_test:
    try:
        print(f"\nTesting: {model_name}...", end=" ", flush=True)
        
        llm = ChatGroq(
            model=model_name,
            temperature=0,
            max_tokens=100,
            api_key=api_key,
            timeout=10
        )
        
        # Test bind_tools
        llm_with_tools = llm.bind_tools([test_tool])
        
        # Try to invoke with tool request
        response = llm_with_tools.invoke("Use the test_tool with 'hello'")
        
        print("✓ SUPPORTS TOOL CALLING")
        
    except Exception as e:
        error_msg = str(e).lower()
        if "tool calling" in error_msg or "tool" in error_msg:
            print(f"✗ NO tool calling support")
        else:
            print(f"✗ ERROR: {str(e)[:50]}")

print("\n" + "=" * 60)
