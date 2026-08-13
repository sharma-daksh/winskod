import speech_recognition as sr
from src.parser import OSCommandParser

def takecommand() -> str:
    r = sr.Recognizer()
    
    with sr.Microphone() as source:
        print("Listening...")
        r.adjust_for_ambient_noise(source, duration=0.5)
        r.pause_threshold = 1.2

        try:
            audio = r.listen(source, timeout=5, phrase_time_limit=10)
        except sr.WaitTimeoutError:
            print("Timeout... try again")
            return None

    try:
        print("Recognizing...")
        query = r.recognize_google(audio, language="en-IN")
        print("You said:", query)
        return query.lower()

    except sr.UnknownValueError:
        print("Could not understand audio")
        return None

    except sr.RequestError:
        print("Speech service unavailable")
        return None


def main():
    parser = OSCommandParser()

    print("No-LLM OS Command NLP (Voice)")
    print("Say 'exit' or 'quit' to stop.\n")

    while True:
        try:
            text = takecommand()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if not text:
            continue

        if text.lower() in {"exit", "quit"}:
            break

        result = parser.parse(text)

        print("\nStructured command:")
        print(result.to_json())
        print()


if __name__ == "__main__":
    main()