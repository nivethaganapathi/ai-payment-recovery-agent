import uuid


def generate_payment_link(amount: float, transaction_id: str):

    payment_id = str(uuid.uuid4())[:8]

    payment_link = (
        f"https://example-payment.com/pay/"
        f"{payment_id}?amount={amount}"
    )

    return {
        "payment_id": payment_id,
        "amount": amount,
        "transaction_id": transaction_id,
        "payment_link": payment_link
    }