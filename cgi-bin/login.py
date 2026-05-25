import psycopg2
import urllib.parse
import sys
import os

print("Content-Type: text/html\n")

length = int(os.environ.get("CONTENT_LENGTH", 0))
data = sys.stdin.read(length)
params = urllib.parse.parse_qs(data)

email = params.get("email", [""])[0].strip()
password = params.get("password", [""])[0].strip()

if not email or not password:
    print("""
    <html><head>
    <link rel="stylesheet" href="/css/style.css">
    </head>
    <body class="auth-wrapper">
      <div class="auth-card card">
        <h2 style="color:#FF5F57">Missing Fields</h2>
        <p>Email and password are required.</p>
        <a href="/html/login.html"><button class="btn">Back</button></a>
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

    cur.execute(
        "SELECT user_id FROM users WHERE email=%s AND password=%s",
        (email, password)
    )

    user = cur.fetchone()
    cur.close()
    conn.close()

    if user:
        print("""
        <html><head>
        <link rel="stylesheet" href="/css/style.css">
        </head>
        <body class="auth-wrapper">
          <div class="auth-card card">
            <h2>Welcome Back</h2>
            <p>Login successful.</p>
            <a href="/html/builder.html">
              <button class="btn">Go to Resume Builder</button>
            </a>
          </div>
        </body></html>
        """)
    else:
        print("""
        <html><head>
        <link rel="stylesheet" href="/css/style.css">
        </head>
        <body class="auth-wrapper">
          <div class="auth-card card">
            <h2 style="color:#FF5F57">Login Failed</h2>
            <p>Invalid email or password.</p>
            <a href="/html/login.html"><button class="btn">Try Again</button></a>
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
        <h2 style="color:#FF5F57">Server Error</h2>
        <p>Please try again later.</p>
      </div>
    </body></html>
    """)
