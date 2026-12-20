
import os
from flask import Flask, render_template, request
import psycopg

app = Flask(__name__)

def get_connection():
    return psycopg.connect(os.environ["DATABASE_URL"])

def init_db():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS wishes (
                    id SERIAL PRIMARY KEY,
                    wish_text TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/question")
def question():
    return render_template("question.html")

@app.route("/wish")
def wish():
    return render_template("wish.html")

@app.route("/save", methods=["POST"])
def save():
    wish_text = request.form.get("wish", "").strip()

    if not wish_text:
        return render_template("wish.html"), 400

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO wishes (wish_text) VALUES (%s)",
                (wish_text,)
            )

    return render_template("thankyou.html")

init_db()

if __name__ == "__main__":
    app.run()
