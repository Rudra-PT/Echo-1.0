import argparse
from contextlib import asynccontextmanager
import datetime
import os
from pathlib import Path
import random
import sys
import threading
import time

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import requests
import uvicorn

sys.path.insert(0, str(Path(__file__).resolve().parent))

from commands import SYSTEM_INSTRUCTION, _get_chat, execute, get_relevant_memories
import listen
from speak import speak

CASUAL_GREETINGS = [
    "Systems up. What are we building?",
    "Back online. What's the plan?",
    "Ready when you are.",
    "Echo online. What's on your mind?",
    "All set. What are we working on?",
]


def get_startup_greeting() -> str:
    """Generates a dynamic, brief, time-aware startup greeting strictly under 10 words."""
    try:
        hour = datetime.datetime.now().hour
        if 0 <= hour < 5:
            options = [
                "Late night session. What are we tackling?",
                "Burning the midnight oil. What's up?",
                "Late night grind. What's the move?",
            ]
        elif 5 <= hour < 12:
            options = [
                "Morning. What are we building today?",
                "Morning. Ready when you are.",
                "Systems online. Ready for the day?",
            ]
        elif 12 <= hour < 17:
            options = [
                "Afternoon. What's the plan?",
                "Back online. What are we working on?",
                "Systems up. What are we building?",
            ]
        else:
            options = [
                "Evening. What's on the agenda?",
                "Back online. What are we tackling tonight?",
                "Ready when you are.",
            ]
        return random.choice(options)
    except Exception:
        return random.choice(CASUAL_GREETINGS)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Triggers non-blocking startup greeting in background thread without delaying server boot."""
    threading.Thread(target=speak, args=(get_startup_greeting(),), daemon=True).start()
    yield


app = FastAPI(title="Echo API Core", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str


@app.get("/")
async def root():
    return {"status": "online", "name": "Echo API Core"}


@app.post("/chat")
async def chat(request: ChatRequest):
    """Handles chat requests with ChromaDB RAG injection and zero-downtime Ollama fallback."""
    try:
        memories = get_relevant_memories(request.message)

        if memories:
            context_str = "\n".join(f"- {m}" for m in memories)
            dynamic_instruction = (
                f"{SYSTEM_INSTRUCTION}\n\n"
                f"Relevant Context / Stored Memories from ChromaDB:\n{context_str}\n"
                "Use the above retrieved context to inform your response accurately. Do not contradict stored memories."
            )
            chat_session = _get_chat(system_instruction=dynamic_instruction)
        else:
            chat_session = _get_chat()

        response_text = None
        try:
            response = chat_session.send_message(request.message)
            if response and response.text:
                response_text = response.text.strip()
        except Exception:
            # Fallback to local Ollama (llama3.2) when Gemini cloud API fails
            print("[Echo Warning] Cloud API unavailable. Switching to local Ollama fallback...")
            try:
                ollama_payload = {
                    "model": "llama3.2",
                    "prompt": request.message,
                    "stream": False,
                }
                ollama_response = requests.post(
                    "http://localhost:11434/api/generate",
                    json=ollama_payload,
                    timeout=30,
                )
                if ollama_response.status_code == 200:
                    response_text = (ollama_response.json().get("response") or "").strip()
                else:
                    raise requests.exceptions.ConnectionError(f"Ollama returned status code {ollama_response.status_code}")
            except (requests.exceptions.ConnectionError, requests.exceptions.RequestException, Exception):
                # Graceful degradation when both cloud and local neural models are unreachable
                degraded_message = "System offline. Both cloud and local neural networks are unreachable."
                speak(degraded_message)
                return {"status": "error", "message": degraded_message}

        if response_text:
            cleaned_text = response_text.replace("COMMAND_EXIT_SYSTEM", "").strip()
            text_to_speak = cleaned_text or response_text
            
            # Dispatch speech synthesis asynchronously so frontend receives HTTP response immediately
            threading.Thread(target=speak, args=(text_to_speak,), daemon=True).start()

            # Signal app shutdown if exit token was returned
            if "COMMAND_EXIT_SYSTEM" in response_text:
                def delayed_exit():
                    time.sleep(1)
                    os._exit(0)

                threading.Thread(target=delayed_exit, daemon=True).start()

            return {"status": "success", "response": response_text}

        return {"status": "error", "message": "No response received from assistant core."}

    except Exception as e:
        return {"status": "error", "message": str(e)}


def run_voice_loop():
    """Runs continuous voice assistant mode with microphone input."""
    speak(get_startup_greeting())
    print("=" * 60)
    print("[Voice Mode] Echo - Voice Assistant Active (Listening)")
    print("=" * 60)

    while True:
        try:
            command = listen.listen()
            if command:
                execute(command)
        except KeyboardInterrupt:
            speak("Goodbye!")
            print("\nEcho stopped by user.")
            sys.exit(0)
        except Exception as e:
            print(f"[Echo Error] Voice loop error: {e}")


def run_text_loop():
    """Runs interactive terminal CLI mode."""
    speak(get_startup_greeting())
    print("=" * 60)
    print("[Text Mode] Echo - Interactive Text Mode (Type 'exit' to quit)")
    print("=" * 60)

    while True:
        try:
            command = input("\nYou: ").strip()
            if command:
                execute(command)
        except (KeyboardInterrupt, EOFError):
            speak("Goodbye!")
            print("\nEcho stopped by user.")
            sys.exit(0)


def main():
    parser = argparse.ArgumentParser(description="Echo AI Voice & Desktop Assistant")
    parser.add_argument(
        "-v", "--voice",
        action="store_true",
        help="Run Echo in continuous voice listening mode"
    )
    parser.add_argument(
        "-t", "--text",
        action="store_true",
        help="Run Echo in interactive terminal text mode"
    )
    parser.add_argument(
        "-s", "--server",
        action="store_true",
        help="Run Echo as a FastAPI REST server for web clients (default)"
    )
    args = parser.parse_args()

    if args.voice:
        run_voice_loop()
    elif args.text:
        run_text_loop()
    else:
        print("[Echo] Starting FastAPI Server on http://127.0.0.1:8000 ...")
        uvicorn.run(app, host="127.0.0.1", port=8000)


if __name__ == "__main__":
    main()
