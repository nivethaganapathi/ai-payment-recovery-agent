import speech_recognition as sr

recognizer = sr.Recognizer()

MICROPHONE_INDEX = 1

with sr.Microphone(device_index=MICROPHONE_INDEX) as source:

    print("Adjusting microphone...")
    recognizer.adjust_for_ambient_noise(source, duration=2)

    print("Speak now...")
    audio = recognizer.listen(
        source,
        timeout=10,
        phrase_time_limit=10
    )

print("Audio captured!")

try:
    text = recognizer.recognize_google(audio)
    print("You said:", text)

except sr.UnknownValueError:
    print("Could not understand the audio.")

except sr.RequestError as e:
    print("Google Speech Recognition error:", e)