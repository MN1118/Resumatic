from flask import Flask, render_template, request, redirect, send_file
import psycopg2
import os
from fpdf import FPDF

app = Flask(__name__, template_folder="html", static_folder="css")


def get_connection():
    return psycopg2.connect(os.environ.get("DATABASE_URL"))


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/login")
def login_page():
    return render_template("login.html")


@app.route("/register")
def register_page():
    return render_template("register.html")


@app.route("/builder")
def builder_page():
    return render_template("builder.html")


@app.route("/register", methods=["POST"])
def register_user():
    name = request.form["name"]
    email = request.form["email"]
    password = request.form["password"]

    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO users (name, email, password) VALUES (%s, %s, %s)",
        (name, email, password)
    )
    conn.commit()
    cur.close()
    conn.close()

    return redirect("/login")


@app.route("/login", methods=["POST"])
def login_user():
    email = request.form["email"]
    password = request.form["password"]

    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT user_id FROM users WHERE email=%s AND password=%s",
        (email, password)
    )
    user = cur.fetchone()
    cur.close()
    conn.close()

    if user:
        return redirect("/builder")
    else:
        return "Invalid email or password"


@app.route("/save_resume", methods=["POST"])
def save_resume():
    full_name = request.form["full_name"]
    email = request.form["email"]
    phone = request.form["phone"]
    summary = request.form["summary"]
    education = request.form["education"]
    skills = request.form["skills"]
    experience = request.form["experience"]

    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO resume
        (full_name, email, phone, summary, education, skills, experience)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """,
        (full_name, email, phone, summary, education, skills, experience)
    )
    conn.commit()
    cur.close()
    conn.close()

    return redirect("/generate_pdf")


@app.route("/generate_pdf")
def generate_pdf():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT full_name, email, phone, summary, education, skills, experience
        FROM resume
        ORDER BY resume_id DESC
        LIMIT 1
        """
    )
    data = cur.fetchone()
    cur.close()
    conn.close()

    if not data:
        return "Resume not found. Please create one first."

    full_name, email, phone, summary, education, skills, experience = data

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 18)
    pdf.cell(0, 10, full_name, ln=True)

    pdf.set_font("Arial", "", 12)
    pdf.cell(0, 10, email, ln=True)
    pdf.cell(0, 10, phone, ln=True)

    pdf.ln(5)
    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, "Summary", ln=True)
    pdf.set_font("Arial", "", 12)
    pdf.multi_cell(0, 10, summary)

    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, "Education", ln=True)
    pdf.set_font("Arial", "", 12)
    pdf.multi_cell(0, 10, education)

    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, "Skills", ln=True)
    pdf.set_font("Arial", "", 12)
    pdf.multi_cell(0, 10, skills)

    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, "Experience", ln=True)
    pdf.set_font("Arial", "", 12)
    pdf.multi_cell(0, 10, experience)

    pdf_path = "resume.pdf"
    pdf.output(pdf_path)

    return send_file(pdf_path, as_attachment=True)
    

if __name__ == "__main__":
    app.run(debug=True)