import sqlite3
from datetime import datetime, timezone

import requests
from flask import Flask, flash, jsonify, render_template, request

app = Flask(__name__)
app.secret_key = "change-this-secret-key"
DATABASE = "database.db"
QUOTE_API = "https://dummyjson.com/quotes/random"


def get_db_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    with get_db_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS quote_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                quote_text TEXT NOT NULL UNIQUE,
                author TEXT NOT NULL,
                fetched_at TEXT NOT NULL
            )
        """)


def fetch_random_quote():
    """Fetch a quote on the server, with a timeout and validation."""
    response = requests.get(QUOTE_API, timeout=8)
    response.raise_for_status()
    data = response.json()

    quote_text = data.get("quote")
    author = data.get("author")

    if not isinstance(quote_text, str) or not quote_text.strip():
        raise ValueError("The quote service returned an invalid quote.")
    if not isinstance(author, str) or not author.strip():
        author = "Unknown"

    return quote_text.strip(), author.strip()


def save_quote(quote_text, author):
    fetched_at = datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M:%S")
    with get_db_connection() as connection:
        cursor = connection.execute(
            """INSERT OR IGNORE INTO quote_history
               (quote_text, author, fetched_at) VALUES (?, ?, ?)""",
            (quote_text, author, fetched_at),
        )
        return cursor.rowcount == 1


def get_history():
    with get_db_connection() as connection:
        return connection.execute(
            """SELECT quote_text, author, fetched_at
               FROM quote_history
               ORDER BY fetched_at DESC, id DESC
               LIMIT 10"""
        ).fetchall()


def get_latest_quote():
    with get_db_connection() as connection:
        return connection.execute(
            """SELECT quote_text, author, fetched_at
               FROM quote_history
               ORDER BY fetched_at DESC, id DESC
               LIMIT 1"""
        ).fetchone()


@app.route("/")
def index():
    return render_template(
        "index.html",
        quote=get_latest_quote(),
        history=get_history(),
    )


@app.route("/generate", methods=["POST"])
def generate_quote():
    try:
        quote_text, author = fetch_random_quote()
        saved = save_quote(quote_text, author)
        message = "A new quote has arrived!" if saved else "You already have this quote in your history."
        return jsonify({
            "success": True,
            "quote": {"text": quote_text, "author": author},
            "history": [dict(row) for row in get_history()],
            "message": message,
            "duplicate": not saved,
        })
    except (requests.RequestException, ValueError) as error:
        app.logger.warning("Quote API request failed: %s", error)
        return jsonify({
            "success": False,
            "message": "We couldn't fetch a new quote right now. Please try again in a moment.",
            "history": [dict(row) for row in get_history()],
        }), 503


@app.route("/health")
def health():
    return {"status": "ok"}


init_db()

if __name__ == "__main__":
    app.run(debug=True)
