# Echo-base (01-echo)

Echo is an AI Desktop Voice Assistant built in Python that supports voice commands, system utilities, desktop automation, and web searching.

---

## Features

- 🎙️ **Voice Recognition**: Powered by SpeechRecognition with Google Speech API and ambient noise calibration.
- 🔊 **Text-to-Speech (TTS)**: Fast offline speech synthesis using `pyttsx3` with persistent engine caching.
- 💻 **Desktop Automation**: Launch apps (Chrome, Notepad, Calculator) non-blockingly without freezing the assistant.
- 🔍 **Web Search & Navigation**: Open YouTube, search Google with query sanitization and URL encoding.
- 🔊 **Volume & Media Controls**: Quick system volume up, down, and mute toggles via `pyautogui`.
- 📅 **Date & Time Queries**: Live spoken feedback for date and time.
- ⌨️ **Dual Mode (Voice + Text CLI)**: Run via microphone or interactive text input mode (`--text`).

---

## Project Structure

```text
Echo-base/
├── 01-echo/
│   ├── __init__.py
│   ├── main.py        # Application entry point (Voice & Text modes)
│   ├── commands.py    # Command parsing, routing, and execution
│   ├── listen.py      # Audio capture & speech-to-text
│   └── speak.py       # Speech engine and audio output
├── tests/
│   └── test_commands.py # Unit tests for command processing
├── requirements.txt   # Project dependencies
└── README.md          # Project documentation
```

---

## Installation & Setup

1. **Clone the repository and enter the directory**:
   ```powershell
   cd Echo-base
   ```

2. **Set up a Python virtual environment**:
   ```powershell
   python -m venv venv
   .\venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```powershell
   pip install -r requirements.txt
   ```

---

## Running Echo

### 1. Voice Mode (Default)
```powershell
python 01-echo/main.py
```

### 2. Interactive Text Mode (Recommended for testing)
```powershell
python 01-echo/main.py --text
```

---

## Available Commands

| Command | Action |
| :--- | :--- |
| `open chrome` | Launches Google Chrome |
| `open notepad` | Launches Notepad |
| `open calculator` | Launches Windows Calculator |
| `what is the date` / `today's date` | Speaks the current date |
| `what is the time` / `tell me the time` | Speaks the current time |
| `open youtube` | Opens YouTube in your browser |
| `search for <query>` | Searches Google for the specified topic |
| `volume up` / `volume down` / `mute` | Adjusts system audio volume |
| `exit` / `quit` / `stop` / `bye` | Closes the assistant |

---

## Running Tests

Execute the automated test suite with pytest:
```powershell
python -m pytest tests/ -v
```
