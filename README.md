# Echo (AI Desktop Voice Assistant)

Echo is an intelligent, Agentic AI Desktop Voice Assistant powered by Google Gemini, local OpenAI Whisper speech recognition, and Microsoft Edge neural text-to-speech.

---

# Echo (Multimodal AI Desktop Agent)

Echo is an agentic, multimodal AI desktop assistant built with FastAPI, React, and Google Gemini. It features persistent local RAG memory via ChromaDB, zero-downtime offline failover to Ollama (Llama 3.2), real-time screen vision, local OpenAI Whisper transcription, and Microsoft Edge neural speech synthesis.

## Key Features

- 🧠 **Gemini LLM Tool Calling:** Autonomous decision-making using the official `google-genai` SDK with native function calling.
- 💾 **Persistent Vector Memory (ChromaDB):** Local vector database (`./echo_memory`) storing personal preferences and project context across restarts (`remember_fact`, `recall_memory`).
- ⚡ **Dynamic RAG Pipeline:** Automatically queries vector memory on incoming messages to inject retrieved context into system instructions without hallucinations.
- 🛡️ **Zero-Downtime Local LLM Fallback:** Automatic failover to local Ollama (`llama3.2`) if the cloud API encounters rate limits (429), server errors (503), or network outages.
- 👁️ **Real-Time Screen Awareness:** Display capture via `pyautogui` with multimodal vision analysis via Gemini (`capture_and_analyze_screen`).
- 🎙️ **Local Speech-to-Text (STT):** In-memory cached `openai-whisper` for private, low-latency offline transcription.
- 🔊 **Neural Speech Synthesis (TTS):** Lifelike voice synthesis powered asynchronously by `edge-tts`.
- ⚙️ **Universal OS Automation:** Generic system primitives to launch any installed Windows application, simulate arbitrary typing, and execute hotkey combinations.
- 🌐 **Web Search & Media Controls:** Automated web search routing and hardware volume/media toggling.
- 🎛️ **Multi-Interface Support:** Interact via real-time microphone voice loop, CLI terminal mode (`--text`), or the embedded React frontend widget.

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
│   └── test_commands.py # Unit tests for Echo tool registry & agent execution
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

## Running Echo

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
