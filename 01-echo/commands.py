import os
import datetime
import webbrowser
import pyautogui
from speak import speak


def execute(command):

    commanf = command.lower().strip()
    print(f"---processing:'{command}'---")

    if "open chrome" in command:
        speak("Opening Chrome")
        os.system("start chrome")

    elif "open notepad" in command:
        speak("Opening Notepad")
        os.system("notepad")

    elif "open calculator" in command:
        speak("Opening Calculator")
        os.system("calc")

    elif " what is the date" in command:
        print(">>> Date command triggered")
        current_date = datetime.datetime.now().strftime("%d %B %Y")
        speak(f"Today is {current_date}")

    elif "what is the time" in command:
        print(">>> Time command triggered")
        current_time = datetime.datetime.now().strftime("%H:%M")
        speak(f"The time is {current_time}")

    elif "open youtube" in command:
        speak("Opening YouTube")
        webbrowser.open("https://youtube.com")

    elif "search" in command:
        query = command.replace("search", "").strip()
        if query:
            speak(f"Searching for {query}")
            webbrowser.open(
                f"https://www.google.com/search?q={query}"
            )

    elif "volume up" in command:
        pyautogui.press("volumeup")
        speak("Volume increased")

    elif "volume down" in command:
        pyautogui.press("volumedown")
        speak("Volume decreased")

    elif "mute" in command:
        pyautogui.press("volumemute")
        speak("Volume muted")

    elif "exit" in command:
        speak("Goodbye")
        exit()

    else:
        print(f"Command not recognized: {command}")
        # Only speak if there was actually a command heard
        if command:
            speak("I'm not sure how to do that yet.")
