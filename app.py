from flask import Flask, render_template, request, redirect
from datetime import datetime

app = Flask(__name__)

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

    if wish_text:
        with open("wishes.txt", "a", encoding="utf-8") as file:
            file.write(f"{datetime.now()} — {wish_text}\n")

    return render_template("thankyou.html")

if __name__ == "__main__":
    app.run(debug=True)
