"""All database queries."""
import psycopg2
from psycopg2.extras import RealDictCursor

from config import Config


def run(sql, params=()):
    """Run one statement and return any rows as dictionaries."""
    conn = psycopg2.connect(Config.DATABASE_URL)
    try:
        with conn, conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(sql, params)
            return cur.fetchall() if cur.description else []
    finally:
        conn.close()


def first(sql, params):
    rows = run(sql, params)
    return rows[0] if rows else None


# Matches a subtopic only if its note belongs to the user
OWNED = "id = %s AND note_id IN (SELECT id FROM notes WHERE user_id = %s)"


def find_user(username):
    return first("SELECT id, password_hash FROM users WHERE username = %s", (username,))


def create_user(username, password_hash):
    return first("INSERT INTO users (username, password_hash) VALUES (%s, %s) RETURNING id",
                 (username, password_hash))


def get_notes(user_id):
    notes = run("SELECT id, heading, content, created_at FROM notes "
                "WHERE user_id = %s ORDER BY id DESC", (user_id,))
    subs = run("SELECT s.id, s.note_id, s.heading, s.content FROM subtopics s "
               "JOIN notes n ON n.id = s.note_id WHERE n.user_id = %s ORDER BY s.id", (user_id,))
    for note in notes:
        note["created_at"] = note["created_at"].astimezone().isoformat()
        note["subtopics"] = [s for s in subs if s["note_id"] == note["id"]]
    return notes


def add_note(heading, content, user_id):
    return first("INSERT INTO notes (heading, content, user_id) VALUES (%s, %s, %s) RETURNING id",
                 (heading, content, user_id))


def update_note(note_id, heading, content, user_id):
    return first("UPDATE notes SET heading = %s, content = %s "
                 "WHERE id = %s AND user_id = %s RETURNING id",
                 (heading, content, note_id, user_id))


def delete_note(note_id, user_id):
    return first("DELETE FROM notes WHERE id = %s AND user_id = %s RETURNING id",
                 (note_id, user_id))


def add_subtopic(note_id, heading, content, user_id):
    return first("INSERT INTO subtopics (note_id, heading, content) "
                 "SELECT id, %s, %s FROM notes WHERE id = %s AND user_id = %s RETURNING id",
                 (heading, content, note_id, user_id))


def update_subtopic(sub_id, heading, content, user_id):
    return first(f"UPDATE subtopics SET heading = %s, content = %s WHERE {OWNED} RETURNING id",
                 (heading, content, sub_id, user_id))


def delete_subtopic(sub_id, user_id):
    return first(f"DELETE FROM subtopics WHERE {OWNED} RETURNING id", (sub_id, user_id))
