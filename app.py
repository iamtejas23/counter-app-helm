from flask import Flask, jsonify

app = Flask(__name__)
counter = 0


@app.get("/")
def index():
    return jsonify(
        message="Counter app is running",
        endpoints=["GET /count", "POST /increment", "POST /reset", "GET /healthz"],
    )


@app.get("/count")
def get_count():
    return jsonify(count=counter)


@app.post("/increment")
def increment():
    global counter
    counter += 1
    return jsonify(count=counter)


@app.post("/reset")
def reset():
    global counter
    counter = 0
    return jsonify(count=counter)


@app.get("/healthz")
def healthz():
    return jsonify(status="ok")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
