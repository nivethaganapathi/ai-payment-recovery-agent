import os
import re

from dotenv import load_dotenv
from google import genai


# ============================================================
# GEMINI SETUP
# ============================================================

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if api_key:
    client = genai.Client(api_key=api_key)
else:
    client = None


# ============================================================
# 1. PAYMENT INTENT DETECTION
# ============================================================

def detect_payment_intent(customer_message: str) -> str:

    message = customer_message.lower()

    # --------------------------------------------------------
    # MONEY DEDUCTED
    # --------------------------------------------------------

    if (
        "money was deducted" in message
        or "money deducted" in message
        or "amount was deducted" in message
        or "amount deducted" in message
        or "money was debited" in message
        or "money debited" in message
        or "amount was debited" in message
        or "amount debited" in message
        or "debited from my bank" in message
        or "deducted from my bank" in message
        or "detected from my bank" in message
        or "money was detected" in message
    ):
        return "MONEY_DEDUCTED"

    # --------------------------------------------------------
    # REFUND
    # --------------------------------------------------------

    if "refund" in message:
        return "REFUND_REQUEST"

    # --------------------------------------------------------
    # PAY LATER
    # --------------------------------------------------------

    if "pay later" in message:
        return "WANT_TO_PAY_LATER"

    # --------------------------------------------------------
    # PAYMENT LINK
    # --------------------------------------------------------

    if (
        "payment link" in message
        or "link to pay" in message
        or "send me a link" in message
    ):
        return "WANT_PAYMENT_LINK"

    # --------------------------------------------------------
    # PENDING
    # --------------------------------------------------------

    if "pending" in message:
        return "PAYMENT_PENDING"

    # --------------------------------------------------------
    # FAILED
    # --------------------------------------------------------

    if (
        "failed" in message
        or "failure" in message
        or "fail" in message
    ):
        return "PAYMENT_FAILED"

    # --------------------------------------------------------
    # SUCCESSFUL
    # --------------------------------------------------------

    if (
        "successful" in message
        or "success" in message
        or "completed successfully" in message
    ):
        return "PAYMENT_SUCCESSFUL"

    # --------------------------------------------------------
    # DISPUTE
    # --------------------------------------------------------

    if (
        "dispute" in message
        or "unauthorized" in message
        or "not my payment" in message
    ):
        return "DISPUTE"

    # --------------------------------------------------------
    # TECHNICAL ISSUE
    # --------------------------------------------------------

    if (
        "technical" in message
        or "technical issue" in message
        or "error" in message
        or "not working" in message
    ):
        return "TECHNICAL_ISSUE"

    # --------------------------------------------------------
    # GEMINI FALLBACK
    # --------------------------------------------------------

    if client:

        try:

            prompt = f"""
You are a payment recovery AI agent.

Analyze the customer's message and identify the MAIN payment intent.

Choose exactly ONE of these intents:

PAYMENT_FAILED
PAYMENT_PENDING
MONEY_DEDUCTED
PAYMENT_SUCCESSFUL
WANT_PAYMENT_LINK
WANT_TO_PAY_LATER
REFUND_REQUEST
DISPUTE
TECHNICAL_ISSUE
OTHER

Customer message:
{customer_message}

Return ONLY the intent name.
"""

            response = client.models.generate_content(
                model="gemini-3.6-flash",
                contents=prompt
            )

            intent = response.text.strip()

            allowed_intents = {
                "PAYMENT_FAILED",
                "PAYMENT_PENDING",
                "MONEY_DEDUCTED",
                "PAYMENT_SUCCESSFUL",
                "WANT_PAYMENT_LINK",
                "WANT_TO_PAY_LATER",
                "REFUND_REQUEST",
                "DISPUTE",
                "TECHNICAL_ISSUE",
                "OTHER"
            }

            if intent in allowed_intents:
                return intent

        except Exception:
            pass

    return "OTHER"


# ============================================================
# 2. TRANSACTION ID EXTRACTION
# ============================================================

def extract_transaction_id(message: str):

    message = message.upper()

    # --------------------------------------------------------
    # Normal transaction formats
    #
    # TXN1001
    # TXN 1001
    # TXN-1001
    # --------------------------------------------------------

    patterns = [

        # Normal
        r"\bTXN[\s-]?(\d+)\b",

        # Common speech recognition mistakes
        r"\bTSM[\s-]?(\d+)\b",
        r"\bTCN[\s-]?(\d+)\b",
        r"\bTSN[\s-]?(\d+)\b",
        r"\bTXM[\s-]?(\d+)\b",
        r"\bTN[\s-]?(\d+)\b",
        r"\bTM[\s-]?(\d+)\b",

        # Speech may hear:
        # "EX N 1002"
        r"\bEX[\s-]*N[\s-]?(\d+)\b",

        # Speech may hear:
        # "X N 1002"
        r"\bX[\s-]*N[\s-]?(\d+)\b",

        # Speech may separate T X N
        # "T X N 1002"
        r"\bT[\s-]*X[\s-]*N[\s-]?(\d+)\b",

        # "transaction 1002"
        r"\bTRANSACTION[\s-]*(?:NUMBER|NO|ID)?[\s-]?(\d+)\b",

        # "transaction number 1002"
        r"\bTRANSACTION[\s-]+NUMBER[\s-]?(\d+)\b",

        # "transaction no 1002"
        r"\bTRANSACTION[\s-]+NO[\s-]?(\d+)\b",

        # "payment 1002"
        r"\bPAYMENT[\s-]+(\d+)\b",
    ]

    for pattern in patterns:

        match = re.search(pattern, message)

        if match:
            return "TXN" + match.group(1)

    return None


# ============================================================
# 3. CUSTOMER RESPONSE
# ============================================================

def generate_customer_response(
    customer_message: str,
    payment: dict | None,
    recovery_action: dict | None
) -> str:

    # ========================================================
    # PAYMENT FOUND
    # ========================================================

    if payment:

        name = payment["customer_name"]
        transaction_id = payment["transaction_id"]
        amount = payment["amount"]
        status = payment["status"]

        # ----------------------------------------------------
        # FAILED PAYMENT
        # ----------------------------------------------------

        if status == "FAILED":

            if recovery_action:

                payment_link = recovery_action["payment_link"]

                return (
                    f"Hello {name},\n\n"
                    f"I understand your concern. "
                    f"I checked transaction {transaction_id} "
                    f"for ₹{amount}, and the payment status is FAILED.\n\n"
                    f"If the money was deducted from your bank account, "
                    f"the amount is generally reversed by the bank "
                    f"within 3 to 5 business days.\n\n"
                    f"If you would like to retry the payment, "
                    f"you can use this payment link:\n"
                    f"{payment_link}\n\n"
                    f"Please let us know if you need any further assistance."
                )

            return (
                f"Hello {name},\n\n"
                f"Your payment {transaction_id} for ₹{amount} "
                f"has FAILED.\n\n"
                f"If money was deducted from your bank account, "
                f"it is generally reversed within "
                f"3 to 5 business days."
            )

        # ----------------------------------------------------
        # PENDING PAYMENT
        # ----------------------------------------------------

        if status == "PENDING":

            return (
                f"Hello {name},\n\n"
                f"Your payment {transaction_id} for ₹{amount} "
                f"is currently PENDING.\n\n"
                f"Please allow some time for the payment status "
                f"to be updated."
            )

        # ----------------------------------------------------
        # SUCCESSFUL PAYMENT
        # ----------------------------------------------------

        if status == "SUCCESSFUL":

            return (
                f"Hello {name},\n\n"
                f"Your payment {transaction_id} for ₹{amount} "
                f"was successful.\n\n"
                f"Thank you for your payment!"
            )

        # ----------------------------------------------------
        # MONEY DEDUCTED
        # ----------------------------------------------------

        if status == "MONEY_DEDUCTED":

            return (
                f"Hello {name},\n\n"
                f"I checked transaction {transaction_id} "
                f"for ₹{amount}. "
                f"The payment amount was deducted.\n\n"
                f"We recommend checking the transaction status "
                f"with your bank if the amount has not been credited."
            )

    # ========================================================
    # PAYMENT NOT FOUND
    # ========================================================

    return (
        "I'm sorry, but I couldn't find your payment details. "
        "Please provide your transaction ID so I can check "
        "the payment status."
    )