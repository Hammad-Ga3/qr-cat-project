from flask import Flask, request, render_template_string, session, redirect, url_for, send_from_directory
from datetime import datetime
from pathlib import Path
import json

app = Flask(__name__)
app.secret_key = "change-this-secret-key"

# Change this password before sharing your dashboard.
DASHBOARD_PASSWORD = "change-me"

BASE_DIR = Path(__file__).resolve().parent
IMAGE_FOLDER = BASE_DIR / "images"
IMAGE_FILENAME = "Cool Cat in Purple Smoke.png"
DATA_FILE = BASE_DIR / "scans.json"


def load_scans():
    if DATA_FILE.exists():
        try:
            return json.loads(DATA_FILE.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return []
    return []


def save_scans(scans):
    DATA_FILE.write_text(
        json.dumps(scans, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )


def get_device_type(user_agent):
    ua = user_agent.lower()
    if "iphone" in ua:
        return "iPhone"
    if "ipad" in ua:
        return "iPad"
    if "android" in ua:
        return "Android"
    if "windows" in ua:
        return "Windows PC"
    if "macintosh" in ua or "mac os" in ua:
        return "Mac"
    if "linux" in ua:
        return "Linux"
    return "Unknown"


@app.route("/")
def home():
    user_agent = request.headers.get("User-Agent", "Unknown")
    scans = load_scans()
    scans.append({
        "time": datetime.now().astimezone().strftime("%Y-%m-%d %I:%M:%S %p %Z"),
        "device": get_device_type(user_agent),
        "browser_info": user_agent
    })
    save_scans(scans)

    return render_template_string("""
    <!doctype html>
    <html lang="en">
    <head>
      <meta charset="utf-8">
      <meta name="viewport" content="width=device-width, initial-scale=1">
      <title>Cool Cat</title>
      <style>
        * { box-sizing: border-box; }
        body {
          margin: 0; min-height: 100vh; background: #08050d;
          display: flex; flex-direction: column; justify-content: center;
          align-items: center; padding: 16px; color: #eee;
          font-family: Arial, sans-serif;
        }
        img { display: block; width: 100%; max-width: 650px; height: auto; }
        .notice {
          max-width: 650px; margin-top: 12px; text-align: center;
          font-size: 12px; line-height: 1.5; color: #d7d0df;
        }
      </style>
    </head>
    <body>
      <img src="{{ url_for('cat_image') }}" alt="Cool cat in purple smoke">
      <p class="notice">
        Notice: This page records the time of the visit and basic device/browser
        information for the page owner. It does not collect your name, email,
        GPS location, or exact device model.
      </p>
    </body>
    </html>
    """)


@app.route("/cat.png")
def cat_image():
    return send_from_directory(IMAGE_FOLDER, IMAGE_FILENAME)


@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    error = ""
    if request.method == "POST":
        if request.form.get("password") == DASHBOARD_PASSWORD:
            session["dashboard_logged_in"] = True
            return redirect(url_for("dashboard"))
        error = "Incorrect password. Try again."

    if not session.get("dashboard_logged_in"):
        return render_template_string("""
        <!doctype html><html><head>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>Dashboard Login</title>
        <style>
          body { font-family: Arial; background:#100b18; color:white;
                 display:grid; place-items:center; min-height:100vh; margin:0; }
          form { background:#21172d; padding:28px; border-radius:14px; width:min(90%,360px); }
          input,button { width:100%; padding:12px; margin-top:12px; border:0; border-radius:7px; }
          button { background:#9b63d4; color:white; font-weight:bold; cursor:pointer; }
          .error { color:#ff9c9c; }
        </style></head><body>
        <form method="post">
          <h2>QR Scan Dashboard</h2>
          <p>Enter your dashboard password.</p>
          <input type="password" name="password" placeholder="Password" required>
          <button type="submit">Login</button>
          <p class="error">{{ error }}</p>
        </form></body></html>
        """, error=error)

    scans = load_scans()
    return render_template_string("""
    <!doctype html><html><head>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>QR Scan Dashboard</title>
    <style>
      body { font-family:Arial,sans-serif; background:#100b18; color:#eee; margin:0; padding:22px; }
      main { max-width:900px; margin:auto; }
      .scan { background:#21172d; padding:16px; border-radius:10px; margin:12px 0; overflow-wrap:anywhere; }
      .muted { color:#c8b8d8; font-size:13px; }
      a { color:#d7aaff; }
    </style></head><body><main>
      <h1>QR Scan Dashboard</h1>
      <h3>Total scans: {{ scans|length }}</h3>
      <p class="muted">Only scan time and basic device/browser information are shown.</p>
      {% for scan in scans|reverse %}
        <section class="scan">
          <p><b>Time:</b> {{ scan.time }}</p>
          <p><b>Device category:</b> {{ scan.device }}</p>
          <p><b>Browser information:</b> {{ scan.browser_info }}</p>
        </section>
      {% else %}
        <p>No scans recorded yet.</p>
      {% endfor %}
      <p><a href="{{ url_for('logout') }}">Logout</a></p>
    </main></body></html>
    """, scans=scans)


@app.route("/logout")
def logout():
    session.pop("dashboard_logged_in", None)
    return redirect(url_for("dashboard"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
