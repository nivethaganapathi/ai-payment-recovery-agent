
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.agent import (
    detect_payment_intent,
    extract_transaction_id,
    generate_customer_response
)

from app.database import create_database, get_payment_status
from app.actions import generate_payment_link


# ============================================================
# FASTAPI SETUP
# ============================================================

app = FastAPI(title="AI Payment Recovery Agent")


# ============================================================
# CORS
# Allows the frontend to communicate with FastAPI
# ============================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================
# DATABASE
# ============================================================

create_database()


# ============================================================
# REQUEST MODEL
# ============================================================

class CustomerMessage(BaseModel):
    message: str


# ============================================================
# HOME
# ============================================================

@app.get("/")
def home():

    return {
        "message": "AI Payment Recovery Agent is running!"
    }


# ============================================================
# CHAT / PAYMENT RECOVERY
# ============================================================

@app.post("/chat")
def chat(customer: CustomerMessage):

    # --------------------------------------------------------
    # 1. Detect payment intent
    # --------------------------------------------------------

    intent = detect_payment_intent(
        customer.message
    )


    # --------------------------------------------------------
    # 2. Extract transaction ID
    # --------------------------------------------------------

    transaction_id = extract_transaction_id(
        customer.message
    )


    payment = None
    recovery_action = None


    # --------------------------------------------------------
    # 3. Find payment in database
    # --------------------------------------------------------

    if transaction_id:

        payment = get_payment_status(
            transaction_id
        )


        # ----------------------------------------------------
        # 4. Generate recovery action
        # ----------------------------------------------------

        if payment and payment["status"] in [
            "FAILED",
            "MONEY_DEDUCTED"
        ]:

            recovery_action = generate_payment_link(
                payment["amount"],
                transaction_id
            )


    # --------------------------------------------------------
    # 5. Generate customer response
    # --------------------------------------------------------

    agent_response = generate_customer_response(
        customer.message,
        payment,
        recovery_action
    )


    # --------------------------------------------------------
    # 6. Return complete result
    # --------------------------------------------------------

    return {

        "customer_message":
            customer.message,

        "payment_intent":
            intent,

        "transaction_id":
            transaction_id,

        "payment":
            payment,

        "recovery_action":
            recovery_action,

        "agent_response":
            agent_response
    }


# ============================================================
# PAYMENT STATUS
# ============================================================

@app.get("/payment/{transaction_id}")
def payment_status(transaction_id: str):

    payment = get_payment_status(
        transaction_id
    )


    if payment is None:

        return {
            "message": "Transaction not found"
        }


    return payment

