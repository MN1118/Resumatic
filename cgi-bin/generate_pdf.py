import os
from fpdf import FPDF
import psycopg2

print("Content-Type: text/html\n")

try:
    conn = psycopg2.connect(
        dbname="resume_builder",
        user="postgres",
        password="admin",
        host="localhost",
        port="5432"
    )
    cur = conn.cursor()

    cur.execute("""
        SELECT full_name, email, phone, summary, skills, experience, education
        FROM resume
        ORDER BY id DESC
        LIMIT 1
    """)
    r = cur.fetchone()

    if not r:
        raise Exception("No resume found")

    full_name, email, phone, summary, skills, experience, education = r

    pdf = FPDF()
    pdf.add_page()

    # HEADER
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, full_name, ln=True)

    pdf.set_font("Helvetica", size=11)
    pdf.cell(0, 8, email, ln=True)
    pdf.cell(0, 8, phone, ln=True)

    pdf.ln(4)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(6)

    # SECTION FUNCTION
    def section(title, content):
        pdf.set_font("Helvetica", "B", 13)
        pdf.cell(0, 8, title, ln=True)
        pdf.set_font("Helvetica", size=11)
        pdf.multi_cell(0, 7, content if content else "—")
        pdf.ln(3)

    # CONTENT
    section("Professional Summary", summary)
    section("Skills", skills)
    section("Experience", experience)
    section("Education", education)

    # ✅ SAVE PDF (CORRECT PATH)
    base_dir = os.path.dirname(__file__)
    pdf_path = os.path.join(base_dir, "..", "html", "resume.pdf")

    pdf.output(pdf_path)

    cur.close()
    conn.close()

    print("""
    <html><head>
    <link rel="stylesheet" href="/css/style.css">
    </head>
    <body class="auth-wrapper">
    <div class="auth-card card">
        <h2 style="color:#29C57D">Resume PDF Ready</h2>
        <p>Your resume has been generated successfully.</p>
        <a href="/html/resume.pdf" download>
        <button class="btn primary-btn">Download Resume PDF</button>
        </a>
        <br><br>
        <a href="/html/builder.html">Back to Builder</a>
    </div>
    </body></html>
    """)

except Exception as e:
    print("Content-Type: text/html\n")
    print("<h2>Actual Error:</h2>")
    print("<pre>")
    print(e)
    print("</pre>")