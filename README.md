# Echo 2.0 (AI Desktop Voice Assistant)

Echo 2.0 is an intelligent, Agentic AI Desktop Voice Assistant powered by Google Gemini, local OpenAI Whisper speech recognition, and Microsoft Edge neural text-to-speech.

---

## Key Features

- 🧠 **Gemini LLM Tool Calling**: Autonomous decision-making using the official `google-genai` SDK with native function calling.
- 🎙️ **Local Speech-to-Text (STT)**: Powered by `openai-whisper` (cached in memory) for accurate, private offline transcription.
- 🔊 **Neural Speech Synthesis (TTS)**: Lifelike voice synthesis powered by `edge-tts` (e.g. `en-US-GuyNeural`).
- 💻 **Desktop Automation Tools**: Launches applications (Chrome, Notepad, Calculator) asynchronously.
- 🔍 **Web Search & Navigation**: Google searches and YouTube navigation.
- 🔊 **System Media Controls**: System volume up/down and mute toggling via `pyautogui`.
- ⌨️ **Dual Mode**: Voice mode via microphone or interactive text CLI mode (`--text`).

---

## Project Structure

```text
Echo-base/
├── 02-echo/
│   ├── __init__.py
│   ├── main.py        # Application entry point (Voice & Text modes)
│   ├── commands.py    # Tool registry & Gemini LLM agent routing
│   ├── listen.py      # OpenAI Whisper audio capture & STT
│   └── speak.py       # Edge-TTS neural speech synthesis & audio playback
├── tests/
│   └── test_commands.py # Unit tests for Echo 2 tool registry & agent execution
├── .env               # API keys (GEMINI_API_KEY)
├── requirements.txt   # Project dependencies
└── README.md          # Documentation
```

---

## Setup & Installation

1. **Activate your virtual environment**:
   ```powershell
   .\venv\Scripts\activate
   ```

2. **Install dependencies**:
   ```powershell
   pip install -r requirements.txt
   ```

3. **Configure your API Key**:
   Create or edit `.env` in the root folder:
   ```env
   GEMINI_API_KEY="your-gemini-api-key-here"
   ```

---

## Running Echo 2

### 1. Voice Mode (Default)
```powershell
python 02-echo/main.py
```

### 2. Interactive Text Mode
```powershell
python 02-echo/main.py --text
```

---

## Running Tests

Run the test suite with pytest:
```powershell
pytest tests/ -v
```
