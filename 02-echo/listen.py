import os
import tempfile
import speech_recognition as sr
import whisper

# Global cached objects for ultra-fast audio capture & STT
_whisper_model = None
_recognizer = None
_calibrated = False


def _get_whisper_model():
    """Loads and caches the local Whisper model in memory."""
    global _whisper_model
    if _whisper_model is None:
        model_name = os.environ.get("WHISPER_MODEL", "base.en")
        print(f"[Echo] Loading local Whisper model ('{model_name}') into memory...")
        _whisper_model = whisper.load_model(model_name)
    return _whisper_model


def _get_recognizer() -> sr.Recognizer:
    """Returns cached Recognizer instance configured for low latency."""
    global _recognizer
    if _recognizer is None:
        _recognizer = sr.Recognizer()
        _recognizer.pause_threshold = 0.5
        _recognizer.non_speaking_duration = 0.3
    return _recognizer


def listen(timeout: float = 5.0, phrase_time_limit: float = 10.0) -> str:
    """Listens for user audio input from the microphone and transcribes with fast-path Whisper parameters."""
    global _calibrated
    r = _get_recognizer()

    try:
        with sr.Microphone() as source:
            if not _calibrated:
                print("Echo is calibrating ambient noise...")
                r.adjust_for_ambient_noise(source, duration=0.2)
                _calibrated = True

            print("Echo is listening...")
            audio = r.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)

        print("Transcribing audio...")
        wav_data = audio.get_wav_data()

        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_audio:
            temp_path = temp_audio.name
            temp_audio.write(wav_data)

        try:
            model = _get_whisper_model()
            # Optimized fast-path decoding parameters for minimal CPU latency
            result = model.transcribe(
                temp_path,
                fp16=False,
                language="en",
                beam_size=1,
                best_of=1,
                temperature=0.0,
                condition_on_previous_text=False
            )
            text = result.get("text", "").strip()
            if text:
                print(f"You said: {text}")
            return text.lower()
        finally:
            if os.path.exists(temp_path):
                try:
                    os.remove(temp_path)
                except Exception:
                    pass

    except sr.WaitTimeoutError:
        return ""
    except Exception as e:
        print(f"[Echo Error] Audio capture/transcription error: {e}")
        return ""
