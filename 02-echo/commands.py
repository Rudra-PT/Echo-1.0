import datetime
import os
from pathlib import Path
import subprocess
import sys
import time
import urllib.parse
import webbrowser

from dotenv import load_dotenv
from google import genai
from google.genai import types
import pyautogui
from speak import speak

# Reliably load .env from root workspace directory
env_path = Path(__file__).resolve().parent.parent / ".env"
if env_path.exists():
    load_dotenv(dotenv_path=env_path)
else:
    load_dotenv()

# Allow keypress automation even if cursor is at screen boundary
pyautogui.FAILSAFE = False

# Exit signal flag for graceful shutdown
_should_exit = False


# ==========================================
# 🛠️ Tool Registry for Gemini Function Calling
# ==========================================

def open_chrome() -> str:
    """Opens Google Chrome or the default web browser."""
    try:
        subprocess.Popen(["start", "chrome"], shell=True)
        return "Opened Google Chrome successfully."
    except Exception as e:
        webbrowser.open("https://google.com")
        return f"Opened default browser: {e}"


def open_notepad() -> str:
    """Opens the Notepad desktop application."""
    subprocess.Popen(["notepad.exe"], shell=True)
    return "Opened Notepad successfully."


def open_calculator() -> str:
    """Opens the Windows Calculator application."""
    subprocess.Popen(["calc.exe"], shell=True)
    return "Opened Calculator successfully."


def get_date() -> str:
    """Returns today's date formatted as day month year."""
    current_date = datetime.datetime.now().strftime("%d %B %Y")
    return f"Today is {current_date}."


def get_time() -> str:
    """Returns the current local time."""
    current_time = datetime.datetime.now().strftime("%I:%M %p")
    return f"The current time is {current_time}."


def open_youtube() -> str:
    """Opens YouTube in the web browser."""
    webbrowser.open("https://youtube.com")
    return "Opened YouTube successfully."


def search_web(query: str) -> str:
    """Searches Google for the given search query string.

    Args:
        query: The search query or keywords to look up.
    """
    encoded_query = urllib.parse.quote_plus(query)
    webbrowser.open(f"https://www.google.com/search?q={encoded_query}")
    return f"Searched Google for '{query}'."


def adjust_volume(action: str) -> str:
    """Adjusts the system audio volume or toggles mute.

    Args:
        action: The volume action to perform. Must be 'up', 'down', or 'mute'.
    """
    action = action.lower().strip()
    try:
        if action == "up":
            pyautogui.press("volumeup")
            return "System volume increased."
        elif action == "down":
            pyautogui.press("volumedown")
            return "System volume decreased."
        elif action == "mute":
            pyautogui.press("volumemute")
            return "System volume muted/toggled."
        return "Unknown volume action."
    except Exception as e:
        return f"Failed to adjust volume: {e}"


def exit_assistant() -> str:
    """Signals to close and exit the Echo assistant application gracefully."""
    global _should_exit
    _should_exit = True
    return "COMMAND_EXIT_SYSTEM"


# List of tools registered with the Gemini LLM
tools = [
    open_chrome,
    open_notepad,
    open_calculator,
    get_date,
    get_time,
    open_youtube,
    search_web,
    adjust_volume,
    exit_assistant,
]

# Global Gemini client and chat session
_client = None
_chat = None


def _get_chat():
    """Initializes and returns the persistent Gemini multi-turn chat session with tools."""
    global _client, _chat
    if _chat is None:
        api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
        if not api_key:
            print("[Warning] GEMINI_API_KEY or GOOGLE_API_KEY not found in environment or .env file.")
        _client = genai.Client(api_key=api_key) if api_key else genai.Client()
        _chat = _client.chats.create(
            model="gemini-flash-latest",
            config=types.GenerateContentConfig(
                system_instruction=(
                    "You are Echo 2, an intelligent voice-controlled desktop assistant. "
                    "You have tools to open applications (Chrome, Notepad, Calculator), check the date and time, "
                    "open YouTube, search Google, adjust system volume, and exit the assistant. "
                    "Use your tools when the user requests an action. "
                    "When exit_assistant is triggered, say a warm goodbye to the user and include COMMAND_EXIT_SYSTEM. "
                    "Keep your responses concise, conversational, and suitable for spoken output."
                ),
                tools=tools,
            ),
        )
    return _chat


def execute(command: str) -> bool:
    """Executes a command by delegating to the Gemini LLM with retry backoff and lifecycle handling."""
    global _should_exit
    if not command or not command.strip():
        return False

    cmd = command.lower().strip()
    print(f"--- Processing: '{cmd}' ---")

    # Fast offline handling for direct exit & farewell phrases
    exit_phrases = ["exit", "quit", "stop", "bye", "goodbye", "okay bye", "ok bye", "see you"]
    if any(phrase in cmd for phrase in exit_phrases):
        speak("Goodbye! Have a great day.")
        sys.exit(0)

    max_retries = 3
    for attempt in range(max_retries):
        try:
            chat = _get_chat()
            response = chat.send_message(cmd)
            if response and response.text:
                cleaned_text = response.text.replace("COMMAND_EXIT_SYSTEM", "").strip()
                if cleaned_text:
                    speak(cleaned_text)

                # Graceful exit check after network call and speech are complete
                if "COMMAND_EXIT_SYSTEM" in response.text or _should_exit:
                    sys.exit(0)

                return True
            return True
        except Exception as e:
            err_str = str(e)
            # Transient server overload (503) or rate limits (429) retry with exponential backoff
            if any(code in err_str for code in ["503", "429", "UNAVAILABLE", "RESOURCE_EXHAUSTED"]) and attempt < max_retries - 1:
                wait_time = 2 * (attempt + 1)
                print(f"[Echo Warning] Gemini server busy ({'503' if '503' in err_str else '429'}). Retrying in {wait_time}s (attempt {attempt + 1}/{max_retries})...")
                time.sleep(wait_time)
                continue

            print(f"[Echo Error] LLM Routing Error: {e}")
            speak("Sorry, I had trouble connecting with Gemini. Please try again in a moment.")
            return False

    return False
