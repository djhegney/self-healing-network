from flask import Flask, abort, jsonify, request

from stadium.collector import get_link_status, set_link
from stadium.network import LAYOUT, PORTS

app = Flask(__name__)


@app.get("/")
def home():
    return app.send_static_file("index.html")


@app.get("/api/status")
def status():
    return jsonify(layout=LAYOUT, links=get_link_status())


@app.post("/api/links/<a>/<b>")
def change_link(a: str, b: str):
    if (a, b) not in PORTS:
        abort(404)
    set_link(a, b, request.get_json()["up"])
    return jsonify(ok=True)


if __name__ == "__main__":
    app.run(port=5000)