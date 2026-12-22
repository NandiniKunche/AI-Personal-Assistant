import speech_recognition as sr
import io


def transcribe_audio(audio_bytes):

    recognizer = sr.Recognizer()

    try:

        audio_file = io.BytesIO(audio_bytes)

        with sr.AudioFile(audio_file) as source:

            audio = recognizer.record(source)

        text = recognizer.recognize_google(audio)

        return text

    except sr.UnknownValueError:

        return None

    except sr.RequestError:

        return None

    except Exception as e:

        print("Speech recognition error:", e)

        return None