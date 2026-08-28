import sqlite3

DATABASE_NAME = "payments.db"


def get_connection():
    return sqlite3.connect(DATABASE_NAME)


def create_database():

    connection = get_connection()
    cursor = connection.cursor()

    # Create payments table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS payments (
            transaction_id TEXT PRIMARY KEY,
            customer_name TEXT,
            amount REAL,
            payment_method TEXT,
            status TEXT
        )
    """)

    # Sample payment 1
    cursor.execute("""
        INSERT OR IGNORE INTO payments
        (transaction_id, customer_name, amount, payment_method, status)
        VALUES
        ('TXN1001', 'Rahul', 1500, 'UPI', 'FAILED')
    """)

    # Sample payment 2
    cursor.execute("""
        INSERT OR IGNORE INTO payments
        (transaction_id, customer_name, amount, payment_method, status)
        VALUES
        ('TXN1002', 'Priya', 2500, 'CARD', 'PENDING')
    """)

    # Sample payment 3
    cursor.execute("""
        INSERT OR IGNORE INTO payments
        (transaction_id, customer_name, amount, payment_method, status)
        VALUES
        ('TXN1003', 'Arun', 999, 'UPI', 'SUCCESSFUL')
    """)

    # Sample payment 4
    cursor.execute("""
        INSERT OR IGNORE INTO payments
        (transaction_id, customer_name, amount, payment_method, status)
        VALUES
        ('TXN1004', 'Meena', 3200, 'CARD', 'MONEY_DEDUCTED')
    """)

    connection.commit()
    connection.close()


def get_payment_status(transaction_id):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            transaction_id,
            customer_name,
            amount,
            payment_method,
            status
        FROM payments
        WHERE transaction_id = ?
    """, (transaction_id,))

    payment = cursor.fetchone()

    connection.close()

    if payment is None:
        return None

    return {
        "transaction_id": payment[0],
        "customer_name": payment[1],
        "amount": payment[2],
        "payment_method": payment[3],
        "status": payment[4]
    }