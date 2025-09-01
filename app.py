from flask import Flask, render_template, request, jsonify,redirect, session
import mysql.connector
import openai
from db_config import get_db_connection

app = Flask(__name__)

from flask_bcrypt import Bcrypt
from flask_session import Session

app.secret_key = "mydaktari_secret"   # change to something secure
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

bcrypt = Bcrypt(app)


# Configure OpenAI
openai.api_key = ""

# -------------------
# AUTH ROUTES
# -------------------

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        hashed_pw = bcrypt.generate_password_hash(password).decode("utf-8")

        cur = mysql.connection.cursor()
        try:
            cur.execute("INSERT INTO users (username, password) VALUES (%s, %s)", (username, hashed_pw))
            mysql.connection.commit()
            return redirect("/login")
        except:
            return "❌ Username already exists"
        finally:
            cur.close()

    return render_template("signup.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM users WHERE username = %s", [username])
        user = cur.fetchone()
        cur.close()

        if user and bcrypt.check_password_hash(user[2], password):  # user[2] is password column
            session["user"] = username
            return redirect("/")
        else:
            return "❌ Invalid username or password"

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/login")

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/ask", methods=["POST"])
def ask():
    data = request.get_json()
    question = data.get("question")

    # Call OpenAI
    response = openai.Completion.create(
        model="text-davinci-003",
        prompt=f"Is this health claim true or a myth? Explain simply:\n\n{question}",
        max_tokens=150
    )
    answer = response.choices[0].text.strip()

    # Save to DB
    db = get_db_connection()
    cursor = db.cursor()
    cursor.execute("INSERT INTO questions (question, answer) VALUES (%s, %s)", (question, answer))
    db.commit()
    cursor.close()
    db.close()

    return jsonify({"question": question, "answer": answer})

@app.route("/pay")
def pay():
    return render_template("payment.html")

if __name__ == "__main__":
    app.run(debug=True)
