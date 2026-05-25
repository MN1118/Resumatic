import psycopg2
import urllib.parse
import sys
import os

print("Content-Type: text/html\n")

# ------------------ READ POST DATA ------------------
length = int(os.environ.get("CONTENT_LENGTH", 0))
data = sys.stdin.read(length)
params = urllib.parse.parse_qs(data)

name = params.get("name", [""])[0].strip()
email = params.get("email", [""])[0].strip()
password = params.get("password", [""])[0].strip()

# ------------------ BASIC VALIDATION ------------------
if not name or not email or not password:
    print("""
    <!DOCTYPE html>
    <html>
    <head>
      <title>Error</title>
      <link rel="stylesheet" href="/css/style.css">
    </head>
    <body class="auth-wrapper">
      <div class="auth-card card">
        <h2 style="color:#FF5F57">Invalid Input</h2>
        <p>All fields are required.</p>
        <a href="/html/register.html">
          <button class="btn">Go Back</button>
        </a>
      </div>
    </body>
    </html>
    """)
    sys.exit()

try:
    # ------------------ DB CONNECTION ------------------
    conn = psycopg2.connect(
        dbname="resume_builder",
        user="postgres",
        password="admin",
        host="localhost",
        port="5432"
    )
    cur = conn.cursor()

    # ------------------ DUPLICATE EMAIL CHECK ------------------
    cur.execute("SELECT user_id FROM users WHERE email=%s", (email,))
    existing_user = cur.fetchone()

    if existing_user:
        print("""
        <!DOCTYPE html>
        <html>
        <head>
          <title>Email Exists</title>
          <link rel="stylesheet" href="/css/style.css">
        </head>
        <body class="auth-wrapper">
          <div class="auth-card card">
            <h2 style="color:#FFC447">Email Already Registered</h2>
            <p>Please login using your existing account.</p>
            <a href="/html/login.html">
              <button class="btn">Go to Login</button>
            </a>
          </div>
        </body>
        </html>
        """)
        cur.close()
        conn.close()
        sys.exit()

    # ------------------ INSERT USER ------------------
    cur.execute(
        "INSERT INTO users(name,email,password) VALUES(%s,%s,%s)",
        (name, email, password)
    )

    conn.commit()
    cur.close()
    conn.close()

    # ------------------ SUCCESS PAGE ------------------
    print("""
    <!DOCTYPE html>
    <html>
    <head>
      <title>Registration Successful</title>
      <link rel="stylesheet" href="/css/style.css">
    </head>
    <body class="auth-wrapper">
      <div class="auth-card card">
        <h2 style="color:#29C57D">Registration Successful</h2>
        <p>Your account has been created successfully.</p>
        <a href="/html/login.html">
          <button class="btn">Go to Login</button>
        </a>
      </div>
    </body>
    </html>
    """)

except Exception:
    # ------------------ GENERIC ERROR ------------------
    print("""
    <!DOCTYPE html>
    <html>
    <head>
      <title>Error</title>
      <link rel="stylesheet" href="/css/style.css">
    </head>
    <body class="auth-wrapper">
      <div class="auth-card card">
        <h2 style="color:#FF5F57">Something Went Wrong</h2>
        <p>Please try again later.</p>
        <a href="/html/register.html">
          <button class="btn">Go Back</button>
        </a>
      </div>
    </body>
    </html>
    """)
