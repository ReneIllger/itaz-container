
import os
import time

import psycopg2
from flask import Flask

app = Flask(__name__)


def get_db_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        database=os.getenv("DB_NAME", "demo"),
        user=os.getenv("DB_USER", "demo"),
        password=os.getenv("DB_PASSWORD", "demo"),
        port=os.getenv("DB_PORT", "5432")
    )


def init_database():
    try:
        conn = get_db_connection()
        cur = conn.cursor()

        cur.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id SERIAL PRIMARY KEY,
                message VARCHAR(255)
            )
        """)

        cur.execute("""
            INSERT INTO messages (message)
            SELECT 'Hello from the other container'
            WHERE NOT EXISTS (SELECT 1 FROM messages)
        """)

        conn.commit()
        cur.close()
        conn.close()

        print("Datenbank erfolgreich initialisiert.")
        return

    except psycopg2.OperationalError:
        print(f"Datenbank nicht erreichbar")



@app.route("/")
def index():
    try:
        conn = get_db_connection()
        cur = conn.cursor()

        cur.execute("SELECT id, message FROM messages ORDER BY id")
        messages = cur.fetchall()

        cur.close()
        conn.close()

        result = "<h1>Demo-App!</h1>"
        result += "<h2>Nachrichten aus der Datenbank:</h2>"
        result += "<ul>"

        for message_id, message in messages:
            result += f"<li>{message_id}: {message}</li>"

        result += "</ul>"

        return result

    except psycopg2.Error as error:
        return f"Datenbankfehler: {error}", 500


if __name__ == "__main__":
    init_database()
    app.run(host="0.0.0.0", port=5000)
