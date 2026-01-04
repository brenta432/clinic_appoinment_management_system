from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "clinic_secret_key"

# ---------------- DATABASE ----------------
def get_db():
    conn = sqlite3.connect("clinic.db")
    conn.row_factory = sqlite3.Row
    return conn

# Create tables
conn = get_db()
conn.execute("""
CREATE TABLE IF NOT EXISTS admin (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    password TEXT
)
""")
conn.execute("""
CREATE TABLE IF NOT EXISTS appointments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_name TEXT,
    doctor_name TEXT,
    appointment_date TEXT,
    appointment_time TEXT
)
""")
conn.commit()
conn.close()

# ---------------- LOGIN PAGE ----------------
@app.route("/")
def login_page():
    return render_template("login.html")

# ---------------- HOME PAGE ----------------
@app.route("/home")
def home():
    if "admin" not in session:
        return redirect("/")
    return render_template("index.html")

# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = get_db()
        admin = conn.execute(
            "SELECT * FROM admin WHERE username=? AND password=?",
            (username, password)
        ).fetchone()
        conn.close()

        if admin:
            session.clear()
            session["admin"] = username
            return redirect("/home")
        else:
            return render_template("login.html")

    return render_template("login.html")

# ---------------- SIGNUP ----------------
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = get_db()
        conn.execute(
            "INSERT INTO admin (username, password) VALUES (?, ?)",
            (username, password)
        )
        conn.commit()
        conn.close()

        return redirect("/")

    return render_template("signup.html")

# ---------------- LOGOUT (OPTIONAL BUT GOOD) ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# ---------------- ADD APPOINTMENT ----------------
@app.route("/add", methods=["GET", "POST"])
def add():
    if "admin" not in session:
        return redirect("/")

    if request.method == "POST":
        patient_name = request.form["patient_name"]
        doctor_name = request.form["doctor_name"]
        appointment_date = request.form["appointment_date"]
        appointment_time = request.form["appointment_time"]

        conn = get_db()
        conn.execute(
            "INSERT INTO appointments VALUES (NULL, ?, ?, ?, ?)",
            (patient_name, doctor_name, appointment_date, appointment_time)
        )
        conn.commit()
        conn.close()

        return redirect("/view")

    return render_template("add.html")

# ---------------- VIEW + SEARCH ----------------
@app.route("/view")
def view():
    if "admin" not in session:
        return redirect("/")

    search = request.args.get("search")

    conn = get_db()
    if search:
        data = conn.execute(
            "SELECT * FROM appointments WHERE patient_name LIKE ?",
            ('%' + search + '%',)
        ).fetchall()
    else:
        data = conn.execute("SELECT * FROM appointments").fetchall()
    conn.close()

    return render_template("view.html", data=data)

# ---------------- EDIT ----------------
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):
    if "admin" not in session:
        return redirect("/")

    conn = get_db()

    if request.method == "POST":
        patient_name = request.form["patient_name"]
        doctor_name = request.form["doctor_name"]
        appointment_date = request.form["appointment_date"]
        appointment_time = request.form["appointment_time"]

        conn.execute(
            """
            UPDATE appointments
            SET patient_name=?, doctor_name=?, appointment_date=?, appointment_time=?
            WHERE id=?
            """,
            (patient_name, doctor_name, appointment_date, appointment_time, id)
        )
        conn.commit()
        conn.close()

        return redirect("/view")

    appointment = conn.execute(
        "SELECT * FROM appointments WHERE id=?",
        (id,)
    ).fetchone()
    conn.close()

    return render_template("edit.html", appointment=appointment)

# ---------------- DELETE ----------------
@app.route("/delete/<int:id>")
def delete(id):
    if "admin" not in session:
        return redirect("/")

    conn = get_db()
    conn.execute("DELETE FROM appointments WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return redirect("/view")

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)