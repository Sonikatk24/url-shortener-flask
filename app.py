"""URL shortener REST API built with Flask and SQLite."""
import re
import secrets
import sqlite3
import string
from urllib.parse import urlparse

from flask import Flask, g, jsonify, redirect, request

ALPHABET = string.ascii_letters + string.digits
CODE_RE = re.compile(r"^[A-Za-z0-9_-]{3,20}$")
RESERVED = {"api", "static"}


def valid_url(url):
    parsed = urlparse(url)
    return parsed.scheme in ("http", "https") and bool(parsed.netloc) and len(url) <= 2048


def create_app(db_path="shortener.db"):
    app = Flask(__name__)
    app.config["DB_PATH"] = db_path

    def db():
        if "db" not in g:
            g.db = sqlite3.connect(app.config["DB_PATH"])
            g.db.row_factory = sqlite3.Row
        return g.db

    @app.teardown_appcontext
    def close_db(_):
        conn = g.pop("db", None)
        if conn is not None:
            conn.close()

    with sqlite3.connect(db_path) as init:
        init.execute("""CREATE TABLE IF NOT EXISTS links(
            code TEXT PRIMARY KEY, url TEXT NOT NULL, clicks INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)""")

    def new_code():
        while True:
            code = "".join(secrets.choice(ALPHABET) for _ in range(6))
            if not db().execute("SELECT 1 FROM links WHERE code=?", (code,)).fetchone():
                return code

    @app.post("/api/shorten")
    def shorten():
        body = request.get_json(silent=True) or {}
        url = (body.get("url") or "").strip()
        if not valid_url(url):
            return jsonify(error="Provide a valid http(s) URL"), 400
        code = body.get("custom_code")
        if code:
            if not CODE_RE.match(code) or code.lower() in RESERVED:
                return jsonify(error="custom_code must be 3-20 letters, digits, - or _"), 400
            if db().execute("SELECT 1 FROM links WHERE code=?", (code,)).fetchone():
                return jsonify(error="custom_code already taken"), 409
        else:
            code = new_code()
        db().execute("INSERT INTO links(code, url) VALUES (?,?)", (code, url))
        db().commit()
        return jsonify(code=code, short_url=request.host_url + code, url=url), 201

    @app.get("/api/stats/<code>")
    def stats(code):
        row = db().execute("SELECT code, url, clicks, created_at FROM links WHERE code=?", (code,)).fetchone()
        if row is None:
            return jsonify(error="Not found"), 404
        return jsonify(dict(row))

    @app.get("/<code>")
    def follow(code):
        row = db().execute("SELECT url FROM links WHERE code=?", (code,)).fetchone()
        if row is None:
            return jsonify(error="Not found"), 404
        db().execute("UPDATE links SET clicks = clicks + 1 WHERE code=?", (code,))
        db().commit()
        return redirect(row["url"], code=302)

    return app


if __name__ == "__main__":
    create_app().run(debug=False)
