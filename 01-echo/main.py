import listen
from commands import execute
from speak import speak


def main():
    speak("hey Rudra how can i help you today")

    while True:
        command = listen.listen()
        if command:
            execute(command)


if __name__ == "__main__":
    main()
