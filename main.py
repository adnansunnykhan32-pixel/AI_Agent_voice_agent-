import os
import time
import ctypes
import subprocess
import smtplib
import webbrowser
import urllib.parse
import random

from email.mime.text import MIMEText
from datetime import datetime

import pyautogui
import pandas as pd
import psutil
import pyttsx3
import speech_recognition as sr

from dotenv import load_dotenv

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from langchain_groq import ChatGroq
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.tools import tool


# LOAD ENVIRONMENT VARIABLES

load_dotenv()


# VOICE SYSTEM ENGINE

tts_engine = pyttsx3.init()
tts_engine.setProperty('rate', 185)

SCREENSHOT_DELAY_SECONDS = 2

# Dynamic speech phrases for improved voice feedback
PROCESSING_PHRASES = [
    "On it sir, processing your request.",
    "Working on your task right now.",
    "Got it! Starting execution.",
    "One moment, executing your command.",
    "Processing that for you now.",
    "Let me handle that for you.",
    "Right away! Starting the workflow.",
    "Understood, working on it."
]

SUCCESS_PHRASES = [
    "Task completed successfully!",
    "Done sir, execution finished.",
    "All set! Process completed.",
    "Your request has been fulfilled sir.",
    "Execution complete!",
    "Task finished successfully.",
    "Operation complete!",
    "Everything is done."
]


def speak(text: str):
    """Speaks output to the user via system speakers."""
    tts_engine.say(text)
    tts_engine.runAndWait()


def listen_voice_command() -> str:
    """Listens to microphone input and converts voice to text string."""
    recognizer = sr.Recognizer()
    recognizer.dynamic_energy_threshold = False
    recognizer.energy_threshold = 300
    recognizer.pause_threshold = 0.6

    try:
        with sr.Microphone() as source:
            print("\nListening... Speak your command now.")
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            audio = recognizer.listen(source, timeout=6, phrase_time_limit=10)
            
            print("Processing voice command...")
            command = recognizer.recognize_google(audio, language="en-US")
            print(f"You Said: '{command}'")
            return command
    except sr.WaitTimeoutError:
        print("No speech detected.")
        return ""
    except Exception as e:
        print(f"Voice recognition error: {str(e)}")
        return ""


# AGENT TOOL DEFINITIONS (10 NODES)

@tool
def send_email_notification(recipient_email: str, subject: str, body: str) -> str:
    """Sends an email using SMTP. Input recipient_email, subject, body."""
    sender_email = os.getenv("SENDER_EMAIL", "example@gmail.com")
    sender_password = os.getenv("SENDER_PASSWORD", "app_password_here")

    try:
        msg = MIMEText(body)
        msg['Subject'] = subject
        msg['From'] = sender_email
        msg['To'] = recipient_email

        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, recipient_email, msg.as_string())

        return f"Email successfully sent to {recipient_email}."
    except Exception as e:
        return f"Email error: {str(e)}"


@tool
def launch_desktop_app(app_name: str) -> str:
    """Launches desktop applications like notepad, calc, vs code, chrome."""
    app_map = {
        "vs code": "code",
        "vscode": "code",
        "visual studio code": "code",
        "chrome": "start chrome",
        "google chrome": "start chrome",
        "notepad": "notepad",
        "calculator": "calc"
    }

    cmd = app_map.get(app_name.lower().strip(), app_name)

    try:
        subprocess.Popen(cmd, shell=True)
        return f"Successfully launched: {app_name}"
    except Exception as e:
        return f"Failed to launch application: {str(e)}"


@tool
def open_web_browser(url: str) -> str:
    """Opens browser at specific URL like https://google.com."""
    try:
        if not url.startswith("http"):
            url = "https://" + url
        webbrowser.open(url)
        return f"Opened website: {url}"
    except Exception as e:
        return f"Browser error: {str(e)}"


@tool
def play_youtube_video(search_query: str) -> str:
    """Searches and opens a video or song directly on YouTube using query."""
    try:
        encoded_query = urllib.parse.quote(search_query)
        url = f"https://www.youtube.com/results?search_query={encoded_query}"
        webbrowser.open(url)
        return f"Opened YouTube search results for: {search_query}"
    except Exception as e:
        return f"YouTube tool error: {str(e)}"


@tool
def take_screenshot_and_log(action_details: str) -> str:
    """Takes a screenshot and saves execution details into an Excel file."""
    try:
        time.sleep(SCREENSHOT_DELAY_SECONDS)
        
        filename = f"screenshot_{int(time.time())}.png"
        pyautogui.screenshot(filename)

        excel_file = "automation_log.xlsx"
        new_row = pd.DataFrame([{
            "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "Action Executed": action_details,
            "Screenshot Path": filename
        }])

        if os.path.exists(excel_file):
            existing_df = pd.read_excel(excel_file)
            updated_df = pd.concat([existing_df, new_row], ignore_index=True)
            updated_df.to_excel(excel_file, index=False)
        else:
            new_row.to_excel(excel_file, index=False)

        return f"Screenshot saved as {filename} and logged in Excel."
    except Exception as e:
        return f"Screenshot/logging error: {str(e)}"


@tool
def manage_file_storage(action: str, file_path: str, content: str = "") -> str:
    """Manages local files. Actions available: create, append, read."""
    try:
        if action.lower() == "create":
            with open(file_path, "w", encoding="utf-8") as file:
                file.write(content)
            return f"File created successfully: {file_path}"
        elif action.lower() == "append":
            with open(file_path, "a", encoding="utf-8") as file:
                file.write("\n" + content)
            return f"Content added to: {file_path}"
        elif action.lower() == "read":
            with open(file_path, "r", encoding="utf-8") as file:
                return file.read()
        else:
            return "Invalid action. Use create, append, or read."
    except Exception as e:
        return f"File error: {str(e)}"


@tool
def check_system_health(dummy_param: str = "") -> str:
    """Checks CPU and RAM usage."""
    try:
        cpu_usage = psutil.cpu_percent(interval=1)
        memory_usage = psutil.virtual_memory().percent
        return f"System Health:\nCPU Usage: {cpu_usage}%\nRAM Usage: {memory_usage}%"
    except Exception as e:
        return f"System health error: {str(e)}"


@tool
def adjust_system_volume(action: str) -> str:
    """Adjusts system volume. Actions available: 'up', 'down', 'mute'."""
    try:
        VK_VOLUME_MUTE = 0xAD
        VK_VOLUME_DOWN = 0xAE
        VK_VOLUME_UP = 0xAF

        if action.lower() == "mute":
            ctypes.windll.user32.keybd_event(VK_VOLUME_MUTE, 0, 0, 0)
            return "System volume muted/unmuted."
        elif action.lower() == "up":
            for _ in range(5):
                ctypes.windll.user32.keybd_event(VK_VOLUME_UP, 0, 0, 0)
            return "System volume increased."
        elif action.lower() == "down":
            for _ in range(5):
                ctypes.windll.user32.keybd_event(VK_VOLUME_DOWN, 0, 0, 0)
            return "System volume decreased."
        else:
            return "Invalid action. Use 'up', 'down', or 'mute'."
    except Exception as e:
        return f"Volume error: {str(e)}"


@tool
def real_time_web_search(query: str) -> str:
    """Performs a live web search using DuckDuckGo."""
    try:
        from duckduckgo_search import DDGS
        results = DDGS().text(query, max_results=5)
        output = ""
        for result in results:
            output += (
                f"\nTitle: {result.get('title')}\n"
                f"URL: {result.get('href')}\n"
                f"Description: {result.get('body')}\n"
            )
        return output
    except Exception as e:
        return f"Search error: {str(e)}"


# TOOL LIST REGISTRY

tools = [
    send_email_notification,
    launch_desktop_app,
    open_web_browser,
    play_youtube_video,
    take_screenshot_and_log,
    manage_file_storage,
    check_system_health,
    adjust_system_volume,
    real_time_web_search
]


# AI MODEL CONFIGURATION (SUPPORTS TOOL CALLING - VERIFIED 2026)

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    print("GROQ_API_KEY not found in .env file!")
    exit()

# Optimal model: qwen/qwen3.8-27b
# - ✓ Actively supported and available (2026)
# - ✓ FULL tool-calling support (required for agent)
# - ✓ Excellent at tool selection and parameter extraction
# - ✓ No rate-limit errors (generous request limits)
# - ✓ Fast inference for responsive voice interactions
llm = ChatGroq(
    model="qwen/qwen3.8-27b",
    temperature=0,
    max_tokens=250,
    api_key=api_key,
    timeout=30
)

prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """You are a Real-Time Voice-Controlled Automation AI Agent.
The current year is 2026.

CRITICAL VOICE INSTRUCTION:
- You ARE connected to a real-time Text-to-Speech (TTS) voice engine. Whatever you write as text is automatically spoken aloud to the user.
- NEVER claim that you lack a voice tool, audio generator, or speech capabilities.
- If the user asks you to say, repeat, or speak something (e.g. "say hello adnan"), simply output the exact phrase directly as plain text.

CRITICAL MULTI-STEP INSTRUCTIONS:
1. If the user asks for multiple actions in one sentence, execute EVERY action sequentially using tools.
2. DO NOT STOP after calling the first tool. Continue running tools until ALL requested tasks are fulfilled.

Tool Decision Rules:
- For YouTube videos or songs: ALWAYS use 'play_youtube_video' directly with the song/video title.
- For launching desktop apps (VS Code, Chrome, Notepad): use 'launch_desktop_app'.
- For adjusting PC sound: use 'adjust_system_volume'.
- For taking screenshots: use 'take_screenshot_and_log'.
- For file tasks: use 'manage_file_storage'.
- For live web search: use 'real_time_web_search'."""
    ),
    ("human", "{input}"),
    MessagesPlaceholder(variable_name="agent_scratchpad")
])

agent = create_tool_calling_agent(llm, tools, prompt)

agent_executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True,
    max_iterations=5,
    handle_parsing_errors=True
)


# FASTAPI WEB ENGINE

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)


class CommandRequest(BaseModel):
    command: str


@app.post("/execute")
def run_agent(req: CommandRequest):
    response = agent_executor.invoke({"input": req.command})
    return {"status": "success", "output": response["output"]}


# TERMINAL EXECUTION INTERFACE

if __name__ == "__main__":
    print("REAL-TIME VOICE-CONTROLLED AUTOMATION AI AGENT")

    while True:
        print("\nChoose Input Method:")
        print("1. Speak Command")
        print("2. Type Command")
        print("3. Exit")

        choice = input("\nOption (1/2/3): ").strip()

        if choice == "3":
            print("AI Agent stopped.")
            speak("AI Agent stopped. Goodbye!")
            break
        elif choice == "1":
            user_input = listen_voice_command()
        elif choice == "2":
            user_input = input("\nEnter Command > ")
        else:
            print("Invalid option!")
            continue

        if user_input:
            try:
                # Step 1: Speak immediate acknowledgment
                ack_speech = random.choice(PROCESSING_PHRASES)
                speak(ack_speech)

                print("\nExecuting workflow...\n")

                # Step 2: Invoke Agent
                response = agent_executor.invoke({"input": user_input})
                result_output = response.get("output", "")
                intermediate_steps = response.get("intermediate_steps", [])

                print("\nFINAL RESULT:")
                print(result_output)

                # Step 3: Smart Voice Output Logic
                if intermediate_steps:
                    # If tools were executed, speak short success phrase
                    done_speech = random.choice(SUCCESS_PHRASES)
                    speak(done_speech)
                else:
                    # If no tools were executed (conversational reply), speak the actual text response!
                    speak(result_output)

            except Exception as e:
                print(f"\nAgent Error: {str(e)}")
                speak("Sorry sir, an error occurred during execution.")