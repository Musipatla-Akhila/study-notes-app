import os

import psycopg2
from flask import jsonify, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

DB_URL = os.environ.get("DATABASE_URL", "dbname=study_notes_db user=postgres")


def query(sql, params=(), fetch=False):
    conn = psycopg2.connect(DB_URL)
    try:
        with conn, conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchone() if fetch else None
    finally:
        conn.close()


def init_auth(app):
    app.secret_key = os.environ["SECRET_KEY"]
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

    @app.before_request
    def require_login():
        if request.endpoint in ("login", "register", "logged_out", "static") or "user_id" in session:
            return None
        if request.path.startswith("/api/"):
            return jsonify(error="Login required"), 401
        return redirect(url_for("login"))

    @app.route("/login", methods=["GET", "POST"])
    def login():
        error = None
        if request.method == "POST":
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "")
            user = query("SELECT id, password_hash FROM users WHERE username = %s",
                         (username,), fetch=True)
            if user and check_password_hash(user[1], password):
                session.clear()
                session["user_id"] = user[0]
                return redirect("/")
            error = "Wrong username or password."
        return render_template("login.html", error=error)

    @app.route("/register", methods=["GET", "POST"])
    def register():
        error = None
        if request.method == "POST":
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "")
            if not 3 <= len(username) <= 80:
                error = "Username must be 3 to 80 characters."
            elif len(password) < 8:
                error = "Password must be at least 8 characters."
            elif password != request.form.get("confirm"):
                error = "Passwords do not match."
            else:
                try:
                    user = query("INSERT INTO users (username, password_hash) "
                                 "VALUES (%s, %s) RETURNING id",
                                 (username, generate_password_hash(password)), fetch=True)
                    session.clear()
                    session["user_id"] = user[0]
                    return redirect("/")
                except psycopg2.errors.UniqueViolation:
                    error = "That username is taken."
        return render_template("register.html", error=error)

    @app.route("/logout", methods=["POST"])
    def logout():
        session.clear()
        return redirect(url_for("logged_out"))

    @app.route("/logged-out")
    def logged_out():
        return render_template("logout.html")