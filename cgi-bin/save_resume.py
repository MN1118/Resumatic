import psycopg2
import urllib.parse
import sys
import os

print("Content-Type: text/html\n")

length = int(os.environ.get("CONTENT_LENGTH", 0))
data = sys.stdin.read(length)
p = urllib.parse.parse_qs(data)

full_name = p.get("full_name", [""])[0].strip()
email = p.get("email", [""])[0].strip()

if not full_name or not email:
    print("""
    <html><head>
    <link rel="stylesheet" href="/css/style.css">
    </head>
    <body class="auth-wrapper">
      <div class="auth-card card">
        <h2 style="color:#FF5F57">Incomplete Resume</h2>
        <p>Name and Email are required.</p>
        <a href="/html/builder.html"><button class="btn">Back</button></a>
      </div>
    </body></html>
    """)
    sys.exit()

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
    INSERT INTO resume(full_name,email,phone,summary,education,skills,experience)
    VALUES(%s,%s,%s,%s,%s,%s,%s)
    """, (
        full_name,
        email,
        p.get("phone", [""])[0],
        p.get("summary", [""])[0],
        p.get("education", [""])[0],
        p.get("skills", [""])[0],
        p.get("experience", [""])[0]
    ))

    conn.commit()
    cur.close()
    conn.close()

    print("""
    <html><head>
    <link rel="stylesheet" href="/css/style.css">
    </head>
    <body class="auth-wrapper">
      <div class="auth-card card">
        <h2 style="color:#29C57D">Resume Saved</h2>
        <p>Your resume has been saved successfully.</p>
        <a href="/cgi-bin/generate_pdf.py">
          <button class="btn">Download PDF</button>
        </a>
      </div>
    </body></html>
    """)

except Exception:
    print("""
    <html><head>
    <link rel="stylesheet" href="/css/style.css">
    </head>
    <body class="auth-wrapper">
      <div class="auth-card card">
        <h2 style="color:#FF5F57">Error Saving Resume</h2>
        <p>Please try again.</p>
      </div>
    </body></html>
    """)
