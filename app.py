import os
import sqlite3
from contextlib import closing
from urllib.parse import urlparse
from flask import Flask, abort, g, jsonify, render_template, request
from werkzeug.exceptions import HTTPException

app = Flask(__name__)
app.config["DATABASE"] = os.path.join(app.root_path, "profiles.db")
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024  # reject oversized request bodies


def get_db():
    """Open one SQLite connection per request."""
    if "db" not in g:
        g.db = sqlite3.connect(app.config["DATABASE"], timeout=10)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


@app.errorhandler(HTTPException)
def handle_http_error(error):
    return jsonify(error=error.description), error.code


@app.errorhandler(Exception)
def handle_unexpected_error(error):
    app.logger.exception(error)
    return jsonify(error="Something went wrong on the server."), 500


@app.after_request
def security_headers(response):
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; img-src 'self' https: data:; frame-ancestors 'none'")
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response


def json_body():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        abort(400, "Send a JSON object with Content-Type: application/json.")
    return data


@app.get("/")
def index():
    return render_template("index.html")


MAX_NAME, MAX_BIO, MAX_URL = 60, 200, 2048

def init_db():
    with closing(sqlite3.connect(app.config["DATABASE"])) as db, db:
        db.execute("""CREATE TABLE IF NOT EXISTS profiles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            bio TEXT NOT NULL,
            image_url TEXT NOT NULL)""")


def is_https_url(url):
    if not url.startswith("https://") or any(c.isspace() for c in url):
        return False
    try:
        return bool(urlparse(url).hostname)
    except ValueError:
        return False


@app.post("/profile")
def create_profile():
    data = json_body()
    values, errors = {}, {}
    for field, label, limit in (("name", "Name", MAX_NAME), ("bio", "Bio", MAX_BIO),
                                ("image_url", "Image URL", MAX_URL)):
        value = data.get(field)
        value = value.strip() if isinstance(value, str) else ""
        values[field] = value
        if not value:
            errors[field] = f"{label} is required."
        elif len(value) > limit:
            errors[field] = f"{label} can be at most {limit} characters."
    if "image_url" not in errors and not is_https_url(values["image_url"]):
        errors["image_url"] = "Image URL must be a valid address starting with https://"
    if errors:
        return jsonify(error="Please fix the highlighted fields.", fields=errors), 400
    db = get_db()
    with db:
        profile_id = db.execute(
            "INSERT INTO profiles (name, bio, image_url) VALUES (:name, :bio, :image_url)",
            values).lastrowid
    return jsonify(id=profile_id, **values), 201


init_db()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5002)
