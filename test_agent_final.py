#!/usr/bin/env python3
"""
Test the updated model with tool calling.
"""
import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.tools import tool

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    print("ERROR: GROQ_API_KEY not found!")
    exit(1)

# Test tool
@tool
def test_tool(text: str) -> str:
    """Test tool."""
    return f"Test response: {text}"

tools = [test_tool]

# Create LLM with new model
llm = ChatGroq(
    model="qwen/qwen3.8-27b",
    temperature=0,
    max_tokens=250,
    api_key=api_key,
    timeout=30
)

# Create prompt
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful agent. Use tools when needed."),
    ("human", "{input}"),
    MessagesPlaceholder(variable_name="agent_scratchpad")
])

# Create agent
agent = create_tool_calling_agent(llm, tools, prompt)
agent_executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True,
    max_iterations=5,
    handle_parsing_errors=True
)

print("Testing Agent with qwen/qwen3.8-27b model...")
print("=" * 60)

try:
    result = agent_executor.invoke({"input": "Use test_tool with 'hello'"})
    print("\n✓ AGENT TEST PASSED")
    print(f"Result: {result['output']}")
except Exception as e:
    print(f"\n✗ AGENT TEST FAILED")
    print(f"Error: {e}")
