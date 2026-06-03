import sqlite3
from pathlib import Path

from flask import Flask, jsonify

app = Flask(__name__)
DB_PATH = Path("/tmp/counter.db")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("CREATE TABLE IF NOT EXISTS counter (id INTEGER PRIMARY KEY, value INTEGER NOT NULL)")
    conn.execute("INSERT OR IGNORE INTO counter (id, value) VALUES (1, 0)")
    conn.commit()
    return conn


def current_count():
    with get_db() as conn:
        return conn.execute("SELECT value FROM counter WHERE id = 1").fetchone()[0]


@app.get("/")
def index():
    count = current_count()
    return f"""
    <!doctype html>
    <html lang="en">
      <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>Counter App</title>
        <style>
          body {{
            align-items: center;
            background: #f6f7f9;
            color: #1f2937;
            display: flex;
            font-family: Arial, sans-serif;
            justify-content: center;
            min-height: 100vh;
            margin: 0;
          }}
          main {{
            background: white;
            border: 1px solid #d8dee8;
            border-radius: 8px;
            padding: 32px;
            text-align: center;
            width: min(90vw, 360px);
          }}
          .count {{
            font-size: 64px;
            font-weight: 700;
            line-height: 1;
            margin: 20px 0;
          }}
          button {{
            border: 0;
            border-radius: 6px;
            cursor: pointer;
            font-size: 16px;
            margin: 4px;
            padding: 10px 14px;
          }}
          .primary {{ background: #2563eb; color: white; }}
          .secondary {{ background: #e5e7eb; color: #111827; }}
        </style>
      </head>
      <body>
        <main>
          <h1>Counter App</h1>
          <div class="count" id="count">{count}</div>
          <button class="primary" onclick="updateCounter('/increment')">Increment</button>
          <button class="secondary" onclick="updateCounter('/reset')">Reset</button>
        </main>
        <script>
          async function updateCounter(path) {{
            const response = await fetch(path, {{ method: 'POST' }});
            const data = await response.json();
            document.getElementById('count').textContent = data.count;
          }}
        </script>
      </body>
    </html>
    """


@app.get("/count")
def get_count():
    return jsonify(count=current_count())


@app.get("/increment")
@app.post("/increment")
def increment():
    with get_db() as conn:
        count = conn.execute(
            "UPDATE counter SET value = value + 1 WHERE id = 1 RETURNING value"
        ).fetchone()[0]
    return jsonify(count=count)


@app.get("/reset")
@app.post("/reset")
def reset():
    with get_db() as conn:
        conn.execute("UPDATE counter SET value = 0 WHERE id = 1")
    return jsonify(count=0)


@app.get("/healthz")
def healthz():
    return jsonify(status="ok")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
