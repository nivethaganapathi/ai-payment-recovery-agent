
// ============================================================
// AI PAYMENT RECOVERY AGENT - FRONTEND
// ============================================================

const startVoiceBtn = document.getElementById("startVoiceBtn");

const customerMessage = document.getElementById("customerMessage");

const voiceStatus = document.getElementById("voiceStatus");

const paymentIntent = document.getElementById("paymentIntent");

const transactionId = document.getElementById("transactionId");

const customerName = document.getElementById("customerName");

const amount = document.getElementById("amount");

const paymentMethod = document.getElementById("paymentMethod");

const paymentStatus = document.getElementById("paymentStatus");

const recoveryAction = document.getElementById("recoveryAction");

const agentResponse = document.getElementById("agentResponse");


// ============================================================
// BACKEND URL
// ============================================================

const API_URL = "http://127.0.0.1:8000/chat";


// ============================================================
// SPEECH RECOGNITION
// ============================================================

const SpeechRecognition =
    window.SpeechRecognition ||
    window.webkitSpeechRecognition;


if (!SpeechRecognition) {

    voiceStatus.textContent =
        "❌ Speech recognition is not supported.";

    startVoiceBtn.disabled = true;

} else {

    const recognition = new SpeechRecognition();

    recognition.lang = "en-IN";

    recognition.continuous = false;

    recognition.interimResults = false;


    // ========================================================
    // START VOICE
    // ========================================================

    startVoiceBtn.addEventListener("click", function () {

        voiceStatus.textContent =
            "🎤 Listening... Please speak.";

        customerMessage.textContent =
            "Listening...";

        startVoiceBtn.disabled = true;

        recognition.start();

    });


    // ========================================================
    // SPEECH RESULT
    // ========================================================

    recognition.onresult = function (event) {

        const text =
            event.results[0][0].transcript;

        console.log("Customer:", text);

        customerMessage.textContent = text;

        voiceStatus.textContent =
            "✅ Voice captured successfully.";

        // Send message to FastAPI
        sendToBackend(text);

    };


    // ========================================================
    // SPEECH ERROR
    // ========================================================

    recognition.onerror = function (event) {

        console.error(
            "Speech recognition error:",
            event.error
        );

        voiceStatus.textContent =
            "❌ Could not understand the audio.";

        startVoiceBtn.disabled = false;

    };


    // ========================================================
    // SPEECH END
    // ========================================================

    recognition.onend = function () {

        startVoiceBtn.disabled = false;

    };

}


// ============================================================
// SEND MESSAGE TO FASTAPI
// ============================================================

async function sendToBackend(message) {

    voiceStatus.textContent =
        "🤖 Processing payment request...";

    agentResponse.textContent =
        "Processing...";

    try {

        const response = await fetch(API_URL, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                message: message
            })

        });


        if (!response.ok) {

            throw new Error(
                "Backend returned HTTP " + response.status
            );

        }


        const data = await response.json();

        console.log("Backend response:", data);


        // ====================================================
        // UPDATE PAYMENT INFORMATION
        // ====================================================

        paymentIntent.textContent =
            data.payment_intent || "-";

        transactionId.textContent =
            data.transaction_id || "-";


        if (data.payment) {

            customerName.textContent =
                data.payment.customer_name || "-";

            amount.textContent =
                "₹" + data.payment.amount;

            paymentMethod.textContent =
                data.payment.payment_method || "-";

            paymentStatus.textContent =
                data.payment.status || "-";

        } else {

            customerName.textContent = "-";

            amount.textContent = "-";

            paymentMethod.textContent = "-";

            paymentStatus.textContent = "-";

        }


        // ====================================================
        // RECOVERY ACTION
        // ====================================================

        if (data.recovery_action) {

            const link =
                data.recovery_action.payment_link;

            recoveryAction.innerHTML = `
                <p>💳 Payment retry available</p>

                <a href="${link}"
                   target="_blank">
                    🔗 Retry Payment
                </a>
            `;

        } else {

            recoveryAction.textContent =
                "No recovery action required.";

        }


        // ====================================================
        // AI RESPONSE
        // ====================================================

        agentResponse.textContent =
            data.agent_response || "No response received.";


        voiceStatus.textContent =
            "✅ Payment request processed successfully.";

    }


    catch (error) {

        console.error(
            "Backend connection error:",
            error
        );

        voiceStatus.textContent =
            "❌ Could not connect to FastAPI.";

        agentResponse.textContent =
            "Unable to connect to the payment recovery server.";

    }

}

