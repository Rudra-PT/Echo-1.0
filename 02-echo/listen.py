import os
import tempfile
import speech_recognition as sr
import whisper

# Load Whisper model into memory globally once
_whisper_model = None


def _get_whisper_model():
    """Loads and caches the local Whisper model in memory."""
    global _whisper_model
    if _whisper_model is None:
        print("[Echo] Loading local Whisper model ('base') into memory...")
        _whisper_model = whisper.load_model("base")
    return _whisper_model


def listen(timeout: float = 5.0, phrase_time_limit: float = 10.0) -> str:
    """Listens for user audio input from the microphone and transcribes locally using OpenAI Whisper."""
    r = sr.Recognizer()

    try:
        with sr.Microphone() as source:
            print("Echo is calibrating for ambient noise...")
            r.adjust_for_ambient_noise(source, duration=0.5)
            r.pause_threshold = 1.0
            print("Echo is listening...")
            audio = r.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)

        print("Transcribing with local Whisper...")
        wav_data = audio.get_wav_data()

        # Save audio to a temporary wav file for Whisper processing
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_audio:
            temp_path = temp_audio.name
            temp_audio.write(wav_data)

        try:
            model = _get_whisper_model()
            result = model.transcribe(temp_path, fp16=False)
            text = result.get("text", "").strip()
            print(f"You said: {text}")
            return text.lower()
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

    except sr.WaitTimeoutError:
        # User did not speak within timeout window
        return ""
    except Exception as e:
        print(f"[Echo Error] Audio capture/transcription error: {e}")
        return ""
