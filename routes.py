"""All pages and API endpoints."""
import psycopg2
from flask import abort, jsonify, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

import model


def register_routes(app):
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
            user = model.find_user(username)
            if user and check_password_hash(user["password_hash"], password):
                session.clear()
                session["user_id"] = user["id"]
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
                    user = model.create_user(username, generate_password_hash(password))
                    session.clear()
                    session["user_id"] = user["id"]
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

    def found(row):
        if not row:
            abort(404)
        return jsonify(row)

    def body():
        data = request.get_json(silent=True) or {}
        heading = str(data.get("heading", "")).strip()
        content = str(data.get("content", "")).strip()
        if not heading or not content or len(heading) > 255:
            abort(400)
        return heading, content

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/api/notes")
    def list_notes():
        return jsonify(model.get_notes(session["user_id"]))

    @app.post("/api/notes")
    def add_note():
        return found(model.add_note(*body(), session["user_id"]))

    @app.put("/api/notes/<int:note_id>")
    def edit_note(note_id):
        return found(model.update_note(note_id, *body(), session["user_id"]))

    @app.delete("/api/notes/<int:note_id>")
    def delete_note(note_id):
        return found(model.delete_note(note_id, session["user_id"]))

    @app.post("/api/notes/<int:note_id>/subtopics")
    def add_subtopic(note_id):
        return found(model.add_subtopic(note_id, *body(), session["user_id"]))

    @app.put("/api/subtopics/<int:sub_id>")
    def edit_subtopic(sub_id):
        return found(model.update_subtopic(sub_id, *body(), session["user_id"]))

    @app.delete("/api/subtopics/<int:sub_id>")
    def delete_subtopic(sub_id):
        return found(model.delete_subtopic(sub_id, session["user_id"]))
