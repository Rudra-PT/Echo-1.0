import pyttsx3


def speak(text):
    # Debug print so you see it even if audio fails
    print(f"Echo says: {text}")
    engine = pyttsx3.init()
    engine.say(text)
    engine.runAndWait()
    # No engine.stop() needed here for simple scripts
