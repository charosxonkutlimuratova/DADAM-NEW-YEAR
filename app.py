
import os
import hmac
import psycopg
from flask import Flask, render_template, request, session, redirect, url_for, render_template_string

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-key")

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

@app.route("/javoblar", methods=["GET", "POST"])
def javoblar():
    if request.method == "POST":
        password = request.form.get("password", "")
        correct_password = os.environ.get("ADMIN_PASSWORD", "")

        if correct_password and hmac.compare_digest(password, correct_password):
            session["admin"] = True
            return redirect(url_for("javoblar"))

        return "Parol noto‘g‘ri!"

    if not session.get("admin"):
        return render_template_string("""
        <h2>DADAM-NEW-YEAR</h2>
        <h3>Javoblarni ko‘rish uchun parol kiriting</h3>
        <form method="POST">
            <input type="password" name="password" required>
            <button type="submit">Kirish</button>
        </form>
        """)

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, wish_text, created_at FROM wishes ORDER BY id DESC"
            )
            answers = cur.fetchall()

    return render_template_string("""
    <h1>Dadangiz yuborgan javoblar ❤️</h1>
    {% if answers %}
        {% for answer in answers %}
            <hr>
            <h3>Javob #{{ answer[0] }}</h3>
            <p>{{ answer[1] }}</p>
            <small>{{ answer[2] }}</small>
        {% endfor %}
    {% else %}
        <p>Hozircha javoblar yo‘q.</p>
    {% endif %}
    <br>
    <a href="/logout">Chiqish</a>
    """, answers=answers)

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("javoblar"))

init_db()

if __name__ == "__main__":
    app.run()
