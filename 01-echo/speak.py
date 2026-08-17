import pyttsx3

_engine = None


def _get_engine():
    """Initializes and returns a singleton pyttsx3 engine instance."""
    global _engine
    if _engine is None:
        try:
            _engine = pyttsx3.init()
            # Set default speech properties
            _engine.setProperty("rate", 175)
            _engine.setProperty("volume", 1.0)
        except Exception as e:
            print(f"[Warning] Failed to initialize speech engine: {e}")
            _engine = None
    return _engine


def speak(text: str) -> None:
    """Prints and speaks the provided text using pyttsx3."""
    if not text:
        return

    print(f"Echo says: {text}")
    engine = _get_engine()
    if engine:
        try:
            engine.say(text)
            engine.runAndWait()
        except Exception as e:
            print(f"[Warning] Speech playback error: {e}")
