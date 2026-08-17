import argparse
import sys
from commands import execute
import listen
from speak import speak


def run_voice_loop():
    """Runs the main assistant loop listening to voice commands."""
    speak("Hey Rudra, how can I help you today?")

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
            print(f"[Echo Error] Unexpected loop error: {e}")


def run_text_loop():
    """Runs the assistant in interactive text mode for testing and CLI usage."""
    speak("Echo text mode activated. Type your commands below (or 'exit' to quit).")
    print("=" * 50)
    print("Echo 1.0 (Interactive Text Mode)")
    print("=" * 50)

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
    parser = argparse.ArgumentParser(description="Echo AI Desktop Voice Assistant")
    parser.add_argument(
        "-t", "--text",
        action="store_true",
        help="Run Echo in interactive text mode instead of voice mode"
    )
    args = parser.parse_args()

    if args.text:
        run_text_loop()
    else:
        run_voice_loop()


if __name__ == "__main__":
    main()
