import datetime
import os
import subprocess
import sys
import urllib.parse
import webbrowser

import pyautogui
from speak import speak

# Allow keypress automation even if cursor is at screen boundary
pyautogui.FAILSAFE = False


def open_application(app_name: str, cmd_args: list[str]) -> bool:
    """Launches a desktop application asynchronously without blocking the main process."""
    try:
        subprocess.Popen(cmd_args, shell=True)
        return True
    except Exception as e:
        print(f"[Echo Error] Failed to open {app_name}: {e}")
        speak(f"Sorry, I could not open {app_name}.")
        return False


def adjust_volume(action: str) -> bool:
    """Safely adjusts system volume keys without crashing."""
    try:
        if action == "up":
            pyautogui.press("volumeup")
            speak("Volume increased")
        elif action == "down":
            pyautogui.press("volumedown")
            speak("Volume decreased")
        elif action == "mute":
            pyautogui.press("volumemute")
            speak("Volume toggled")
        return True
    except Exception as e:
        print(f"[Echo Error] Volume control error: {e}")
        return False


def execute(command: str) -> bool:
    """Executes a voice or text command and returns True if handled, False otherwise."""
    if not command:
        return False

    cmd = command.lower().strip()
    print(f"--- Processing: '{cmd}' ---")

    # 1. Web browser & Common applications
    if "open chrome" in cmd:
        speak("Opening Chrome")
        # Try launching chrome or fallback to opening default browser
        if not open_application("Chrome", ["start", "chrome"]):
            webbrowser.open("https://google.com")
        return True

    elif "open notepad" in cmd:
        speak("Opening Notepad")
        open_application("Notepad", ["notepad.exe"])
        return True

    elif "open calculator" in cmd or "open calc" in cmd:
        speak("Opening Calculator")
        open_application("Calculator", ["calc.exe"])
        return True

    # 2. Date & Time
    elif any(phrase in cmd for phrase in ["what is the date", "what's the date", "today's date", "tell me the date"]):
        current_date = datetime.datetime.now().strftime("%d %B %Y")
        print(f">>> Date: {current_date}")
        speak(f"Today is {current_date}")
        return True

    elif any(phrase in cmd for phrase in ["what is the time", "what's the time", "current time", "tell me the time"]):
        current_time = datetime.datetime.now().strftime("%I:%M %p")
        print(f">>> Time: {current_time}")
        speak(f"The time is {current_time}")
        return True

    # 3. Web Navigation & Search
    elif "open youtube" in cmd:
        speak("Opening YouTube")
        webbrowser.open("https://youtube.com")
        return True

    elif "search" in cmd:
        # Extract query after 'search for', 'search about', or 'search'
        query = cmd
        for prefix in ["search for", "search about", "search on", "search"]:
            if prefix in query:
                query = query.split(prefix, 1)[1].strip()
                break

        if query:
            speak(f"Searching for {query}")
            encoded_query = urllib.parse.quote_plus(query)
            webbrowser.open(f"https://www.google.com/search?q={encoded_query}")
            return True
        else:
            speak("What would you like me to search for?")
            return True

    # 4. Media & System Volume
    elif "volume up" in cmd or "increase volume" in cmd:
        return adjust_volume("up")

    elif "volume down" in cmd or "decrease volume" in cmd:
        return adjust_volume("down")

    elif "mute" in cmd or "unmute" in cmd:
        return adjust_volume("mute")

    # 5. Exit / Termination
    elif any(kw in cmd for kw in ["exit", "quit", "stop", "bye", "goodbye"]):
        speak("Goodbye! Have a great day.")
        sys.exit(0)

    # 6. Unrecognized Command
    else:
        print(f"Command not recognized: {command}")
        speak("I'm not sure how to do that yet.")
        return False
