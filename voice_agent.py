import speech_recognition as sr
import pyttsx3

from app.agent import (
    detect_payment_intent,
    extract_transaction_id,
    generate_customer_response
)

from app.database import (
    create_database,
    get_payment_status
)

from app.actions import generate_payment_link


# ============================================================
# INITIALIZE
# ============================================================

create_database()

recognizer = sr.Recognizer()

engine = pyttsx3.init()

# Voice settings
engine.setProperty("rate", 165)
engine.setProperty("volume", 1.0)


# ============================================================
# TEXT TO SPEECH
# ============================================================

def speak(text):

    print()
    print("🔊 AI Agent is speaking...")
    print()

    try:

        engine.say(text)
        engine.runAndWait()

    except Exception as e:

        print("❌ Text-to-speech error:")
        print(e)


# ============================================================
# SPEECH TO TEXT
# ============================================================

def listen_to_customer():

    with sr.Microphone() as source:

        print("================================")
        print("Adjusting microphone...")
        print("Please remain quiet for 2 seconds.")
        print("================================")

        # Adjust microphone for background noise
        recognizer.adjust_for_ambient_noise(
            source,
            duration=2
        )

        # Recognition settings
        recognizer.pause_threshold = 1.2
        recognizer.phrase_threshold = 0.3
        recognizer.non_speaking_duration = 0.8

        print()
        print("🎤 SPEAK NOW")
        print("Speak your complete sentence clearly.")
        print()
        print('Example:')
        print('"My payment TXN 1002 is still pending."')
        print("================================")

        try:

            audio = recognizer.listen(
                source,
                timeout=15,
                phrase_time_limit=15
            )

        except sr.WaitTimeoutError:

            print()
            print("❌ No speech detected.")

            return None

    print()
    print("🎧 Audio captured!")
    print("Converting speech to text...")

    try:

        text = recognizer.recognize_google(
            audio,
            language="en-IN"
        )

        print()
        print("👤 Customer:")
        print(text)

        return text

    except sr.UnknownValueError:

        print()
        print("❌ Could not understand the audio.")
        print("Please try again and speak clearly.")

        return None

    except sr.RequestError as e:

        print()
        print("❌ Google Speech Recognition error:")
        print(e)

        return None


# ============================================================
# PROCESS PAYMENT REQUEST
# ============================================================

def process_payment_request(customer_message):

    print()
    print("================================")
    print("PROCESSING CUSTOMER REQUEST")
    print("================================")

    # --------------------------------------------------------
    # 1. Detect payment intent
    # --------------------------------------------------------

    intent = detect_payment_intent(
        customer_message
    )

    # --------------------------------------------------------
    # 2. Extract transaction ID
    # --------------------------------------------------------

    transaction_id = extract_transaction_id(
        customer_message
    )

    # --------------------------------------------------------
    # 3. Find payment in database
    # --------------------------------------------------------

    payment = None
    recovery_action = None

    if transaction_id:

        payment = get_payment_status(
            transaction_id
        )

        # ----------------------------------------------------
        # 4. Generate recovery action
        # ----------------------------------------------------

        if payment:

            if payment["status"] in [
                "FAILED",
                "MONEY_DEDUCTED"
            ]:

                recovery_action = generate_payment_link(
                    payment["amount"],
                    transaction_id
                )

    # --------------------------------------------------------
    # 5. Generate AI customer response
    # --------------------------------------------------------

    agent_response = generate_customer_response(
        customer_message,
        payment,
        recovery_action
    )

    # --------------------------------------------------------
    # 6. Display result
    # --------------------------------------------------------

    print()
    print("================================")
    print("PAYMENT RECOVERY RESULT")
    print("================================")

    print()
    print("Payment Intent:")
    print(intent)

    print()
    print("Transaction ID:")
    print(transaction_id)

    print()
    print("Payment:")
    print(payment)

    print()
    print("Recovery Action:")
    print(recovery_action)

    print()
    print("================================")

    print()
    print("🤖 AI Agent:")
    print(agent_response)

    # --------------------------------------------------------
    # 7. Speak response
    # --------------------------------------------------------

    speak(agent_response)


# ============================================================
# MAIN
# ============================================================

def main():

    customer_message = listen_to_customer()

    if not customer_message:

        return

    process_payment_request(
        customer_message
    )


# ============================================================
# START APPLICATION
# ============================================================

if __name__ == "__main__":

    main()