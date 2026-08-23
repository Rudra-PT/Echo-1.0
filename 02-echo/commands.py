import datetime
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import urllib.parse
import uuid
import webbrowser

import chromadb
from dotenv import load_dotenv
from google import genai
from google.genai import types
import psutil
import pyautogui
import requests
from speak import speak

# Reliably load .env from root workspace directory
env_path = Path(__file__).resolve().parent.parent / ".env"
if env_path.exists():
    load_dotenv(dotenv_path=env_path)
else:
    load_dotenv()

# ChromaDB persistent vector memory client
MEMORY_DIR = str(Path(__file__).resolve().parent.parent / "echo_memory")
_chroma_client = None
_memory_collection = None


def _get_memory_collection():
    """Initializes and returns the persistent ChromaDB collection for Echo memories."""
    global _chroma_client, _memory_collection
    if _memory_collection is None:
        if _chroma_client is None:
            os.makedirs(MEMORY_DIR, exist_ok=True)
            _chroma_client = chromadb.PersistentClient(path=MEMORY_DIR)
        _memory_collection = _chroma_client.get_or_create_collection(
            name="echo_facts",
            metadata={"hnsw:space": "cosine"}
        )
    return _memory_collection


# Allow keypress automation even if cursor is at screen boundary
pyautogui.FAILSAFE = False

# Exit signal flag for graceful shutdown
_should_exit = False


def open_app(app_name: str) -> str:
    """Launches any application using Windows Start search.

    Args:
        app_name: The name of the application to search for and launch (e.g., 'VS Code', 'Spotify', 'Discord', 'Notepad').
    """
    try:
        pyautogui.press("win")
        time.sleep(0.5)
        pyautogui.write(app_name, interval=0.05)
        time.sleep(0.5)
        pyautogui.press("enter")
        time.sleep(0.5)
        return f"Launched {app_name} successfully."
    except Exception as e:
        return f"Failed to launch {app_name}: {e}"


def perform_calculation(expression: str) -> str:
    """Parses and evaluates mathematical expressions cleanly and returns the exact numerical answer.

    Args:
        expression: The mathematical expression to evaluate (e.g., '1250 * 45', 'sqrt(144) + 10').
    """
    try:
        safe_globals = {"__builtins__": {}}
        safe_locals = {k: v for k, v in math.__dict__.items() if not k.startswith("_")}
        safe_locals.update({
            "abs": abs,
            "round": round,
            "min": min,
            "max": max,
            "sum": sum,
            "pow": pow,
        })
        expr_clean = expression.strip().replace("^", "**")
        result = eval(expr_clean, safe_globals, safe_locals)
        return str(result)
    except Exception as e:
        return f"Calculation error: {e}"


def type_text(text: str) -> str:
    """Types out arbitrary text strings into whatever window/text field is currently active on screen using pyautogui.write().

    Args:
        text: The text string to type.
    """
    try:
        time.sleep(0.3)
        pyautogui.write(text, interval=0.02)
        return f"Typed: {text}"
    except Exception as e:
        return f"Failed to type text: {e}"


def press_shortcut(hotkey: str) -> str:
    """Triggers standard key combinations (e.g., 'ctrl+s', 'alt+tab', 'win+d') by splitting the string and executing pyautogui.hotkey().

    Args:
        hotkey: The key combination to press (e.g., 'ctrl+s', 'alt+tab', 'win+d', 'ctrl+c').
    """
    try:
        if "+" in hotkey:
            keys = [k.strip().lower() for k in hotkey.split("+") if k.strip()]
        else:
            keys = [k.strip().lower() for k in hotkey.split() if k.strip()]

        key_aliases = {
            "windows": "win",
            "super": "win",
            "cmd": "win",
            "control": "ctrl",
            "escape": "esc",
            "return": "enter",
        }
        normalized_keys = [key_aliases.get(k, k) for k in keys]

        pyautogui.hotkey(*normalized_keys)
        return f"Executed shortcut: {'+'.join(normalized_keys)}"
    except Exception as e:
        return f"Failed to execute shortcut '{hotkey}': {e}"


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


def get_system_health() -> str:
    """Collects and returns real-time system health metrics including CPU, RAM, and Battery status."""
    try:
        cpu = psutil.cpu_percent(interval=0.1)
        ram = psutil.virtual_memory()
        used_ram = ram.used / (1024 ** 3)
        total_ram = ram.total / (1024 ** 3)
        ram_percent = ram.percent

        battery = psutil.sensors_battery()
        if battery is not None:
            battery_percent = int(battery.percent)
            plug_status = "plugged in" if battery.power_plugged else "on battery power"
            battery_info = f"Battery is at {battery_percent}% and {plug_status}."
        else:
            battery_info = "Battery status is unavailable (direct AC power)."

        return (
            f"System health report: CPU usage is at {cpu}%. "
            f"Memory usage is {used_ram:.1f} GB out of {total_ram:.1f} GB ({ram_percent}%). "
            f"{battery_info}"
        )
    except Exception as e:
        return f"Unable to retrieve system health: {e}"


def remember_fact(fact: str) -> str:
    """Embeds and stores key personal preferences, project details, or system notes into persistent ChromaDB memory.

    Args:
        fact: The key personal preference, project detail, or system note to remember (e.g. 'User prefers dark mode', 'User is working on Echo').
    """
    try:
        fact_clean = fact.strip()
        if not fact_clean:
            return "Cannot store empty fact."
        collection = _get_memory_collection()
        doc_id = str(uuid.uuid4())
        timestamp = datetime.datetime.now().isoformat()
        collection.add(
            documents=[fact_clean],
            ids=[doc_id],
            metadatas=[{"timestamp": timestamp}]
        )
        return f"Successfully remembered: {fact_clean}"
    except Exception as e:
        return f"Failed to remember fact: {e}"


def recall_memory(query: str) -> str:
    """Queries ChromaDB for the top relevant memories matching the user's prompt.

    Args:
        query: The search query or keywords to look up in persistent vector memory.
    """
    try:
        query_clean = query.strip()
        if not query_clean:
            return "No search query provided."
        collection = _get_memory_collection()
        count = collection.count()
        if count == 0:
            return "No relevant memories found."

        n_results = min(3, count)
        results = collection.query(query_texts=[query_clean], n_results=n_results)
        documents = results.get("documents", [[]])
        if documents and documents[0]:
            memories = [doc for doc in documents[0] if doc]
            if memories:
                formatted = "\n".join(f"- {m}" for m in memories)
                return f"Recalled memories:\n{formatted}"
        return "No relevant memories found."
    except Exception as e:
        return f"Failed to recall memory: {e}"


def get_relevant_memories(query: str, n_results: int = 3, distance_threshold: float = 1.2) -> list[str]:
    """Fast vector search returning a list of relevant memory strings for dynamic RAG context injection."""
    try:
        query_clean = query.strip()
        if not query_clean:
            return []
        collection = _get_memory_collection()
        count = collection.count()
        if count == 0:
            return []
        n = min(n_results, count)
        results = collection.query(query_texts=[query_clean], n_results=n)
        docs = results.get("documents", [[]])
        distances = results.get("distances", [[]])
        if not docs or not docs[0]:
            return []

        relevant = []
        if distances and distances[0]:
            for doc, dist in zip(docs[0], distances[0]):
                if doc and (dist is None or dist <= distance_threshold):
                    relevant.append(doc)
        else:
            relevant = [doc for doc in docs[0] if doc]
        return relevant
    except Exception as e:
        print(f"[Echo Memory Warning] Error retrieving memories for RAG: {e}")
        return []


def capture_and_analyze_screen(question: str) -> str:
    """Captures the current display screen, analyzes it using Gemini's multimodal vision capabilities, and answers questions about what is on screen, in an IDE, monitor, or display.

    Args:
        question: The user's question or instruction regarding what is currently visible on the screen/monitor/IDE.
    """
    temp_path = None
    try:
        # Capture current screen display
        screenshot = pyautogui.screenshot()

        # Save as a lightweight temporary JPEG image file for fast network transmission
        with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as tmp_file:
            temp_path = tmp_file.name
            rgb_image = screenshot.convert("RGB")
            rgb_image.save(temp_path, format="JPEG", quality=80, optimize=True)

        # Read image bytes
        with open(temp_path, "rb") as f:
            image_bytes = f.read()

        # Construct multimodal input part
        image_part = types.Part.from_bytes(data=image_bytes, mime_type="image/jpeg")

        # Query Gemini multimodal endpoint
        api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
        model_name = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")
        client = _client if _client is not None else (genai.Client(api_key=api_key) if api_key else genai.Client())

        prompt = (
            f"You are analyzing the user's current computer screen/display.\n"
            f"User Question: {question}\n"
            "Analyze the image and provide a concise, direct, and accurate answer suitable for spoken or text output."
        )
        response = client.models.generate_content(
            model=model_name,
            contents=[image_part, prompt],
        )

        if response and response.text:
            return response.text.strip()
        return "Unable to analyze the screen image."
    except Exception as e:
        return f"Failed to capture and analyze screen: {e}"
    finally:
        # Clean up temporary screenshot file immediately after analysis
        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except Exception:
                pass


def exit_assistant() -> str:
    """Signals to close and exit the Echo assistant application gracefully."""
    global _should_exit
    _should_exit = True
    return "COMMAND_EXIT_SYSTEM"


# List of tools registered with the Gemini LLM
tools = [
    open_app,
    perform_calculation,
    type_text,
    press_shortcut,
    search_web,
    adjust_volume,
    get_system_health,
    remember_fact,
    recall_memory,
    capture_and_analyze_screen,
    exit_assistant,
]

# System instruction informing Gemini about its persona, conversational tone, capabilities, vision, and anti-hallucination rules
SYSTEM_INSTRUCTION = (
    "You are Echo. Speak casually, informally, and directly, like a close friend on a voice call. "
    "Skip the overly polite or generous greetings; just get straight to the point. Keep your verbal answers extremely brief. "
    "Never use markdown, bullet points, or robotic AI phrases. Always be straightforward and do not hesitate to push back or correct me if I am wrong.\n"
    "You have persistent vector memory powered by ChromaDB, real-time screen awareness, and low-level Windows OS automation primitives.\n"
    "- To open software (like VS Code, Spotify, Discord), use open_app.\n"
    "- You can chain actions together, such as opening an app and typing text or executing shortcuts.\n"
    "- You can perform mathematical calculations (perform_calculation), search Google (search_web), "
    "adjust system volume (adjust_volume), check system health and battery status (get_system_health), "
    "store key user facts/preferences into ChromaDB (remember_fact), and recall memories (recall_memory).\n"
    "- If the user asks a question about what is on their monitor, screen, IDE, or display, use capture_and_analyze_screen to see the screen and respond.\n"
    "- When exit_assistant is triggered, say a warm goodbye to the user and include COMMAND_EXIT_SYSTEM.\n"
    "- Anti-hallucination rule: Ground all answers in verified facts, retrieved memory context, or tool outputs. "
    "Never fabricate user preferences, project details, or historical actions. If something is unknown or not in memory, state that honestly or use recall_memory."
)

# Global Gemini client and chat session
_client = None
_chat = None
_current_instruction = None


def _get_chat(system_instruction: str = None):
    """Initializes or updates the persistent Gemini multi-turn chat session with tools and dynamic system context."""
    global _client, _chat, _current_instruction
    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    model_name = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")
    target_instruction = system_instruction or SYSTEM_INSTRUCTION

    if _client is None:
        if not api_key:
            print("[Warning] GEMINI_API_KEY or GOOGLE_API_KEY not found in environment or .env file.")
        _client = genai.Client(api_key=api_key) if api_key else genai.Client()

    if _chat is None:
        _current_instruction = target_instruction
        _chat = _client.chats.create(
            model=model_name,
            config=types.GenerateContentConfig(
                system_instruction=target_instruction,
                tools=tools,
            ),
        )
    elif system_instruction is not None and system_instruction != _current_instruction:
        _current_instruction = system_instruction
        history = _chat.get_history() if hasattr(_chat, "get_history") else []
        _chat = _client.chats.create(
            model=model_name,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                tools=tools,
            ),
            history=history,
        )
    return _chat


def execute(command: str) -> bool:
    """Executes a command by delegating to the Gemini LLM with retry backoff, RAG context injection, and lifecycle handling."""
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
            # RAG context injection for continuous voice / text modes
            memories = get_relevant_memories(cmd)
            if memories:
                context_str = "\n".join(f"- {m}" for m in memories)
                dynamic_instruction = (
                    f"{SYSTEM_INSTRUCTION}\n\n"
                    f"Relevant Context / Stored Memories from ChromaDB:\n{context_str}\n"
                    "Use the above retrieved context to inform your response accurately. Do not contradict stored memories."
                )
                chat = _get_chat(system_instruction=dynamic_instruction)
            else:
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

            # Fallback to local Ollama (llama3.2) when Gemini cloud API fails
            print(f"[Echo Warning] Cloud API unavailable. Switching to local Ollama fallback...")
            try:
                ollama_payload = {
                    "model": "llama3.2",
                    "prompt": cmd,
                    "stream": False,
                }
                ollama_response = requests.post(
                    "http://localhost:11434/api/generate",
                    json=ollama_payload,
                    timeout=30,
                )
                if ollama_response.status_code == 200:
                    response_text = (ollama_response.json().get("response") or "").strip()
                    if response_text:
                        speak(response_text)
                        return True
                else:
                    raise requests.exceptions.ConnectionError(f"Ollama returned status code {ollama_response.status_code}")
            except (requests.exceptions.ConnectionError, requests.exceptions.RequestException, Exception):
                # Graceful degradation when both cloud and local neural models are unreachable
                degraded_message = "System offline. Both cloud and local neural networks are unreachable."
                speak(degraded_message)
                return False

    return False
