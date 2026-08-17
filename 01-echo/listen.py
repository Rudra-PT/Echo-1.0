import speech_recognition as sr


def listen(timeout: float = 5.0, phrase_time_limit: float = 10.0) -> str:
    """Listens for user audio input from the microphone and converts it to text."""
    r = sr.Recognizer()

    try:
        with sr.Microphone() as source:
            print("Echo is calibrating for ambient noise...")
            r.adjust_for_ambient_noise(source, duration=0.5)
            r.pause_threshold = 1.0
            print("Echo is listening...")
            audio = r.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)

        print("Recognizing...")
        command = r.recognize_google(audio, language="en-in")
        print(f"You said: {command}")
        return command.strip().lower()

    except sr.WaitTimeoutError:
        # User did not speak within the timeout window
        return ""
    except sr.UnknownValueError:
        # Speech was unintelligible
        print("[Echo] Could not understand audio.")
        return ""
    except sr.RequestError as e:
        print(f"[Echo Error] Speech recognition service error: {e}")
        return ""
    except Exception as e:
        print(f"[Echo Error] Unexpected microphone/recognition error: {e}")
        return ""
