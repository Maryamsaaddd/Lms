from flask import Blueprint, abort, redirect, render_template, session, url_for

from database import get_db_connection

community = Blueprint("community", __name__, url_prefix="/community")


@community.route("/messages")
def view_messages():
    if session.get("user_id") is None:
        return redirect(url_for("authentication.login"))
    if session.get("role") != "student":
        abort(403)

    with get_db_connection() as connection:
        with connection.cursor(dictionary=True) as cursor:
            cursor.execute("""
                SELECT messages.body, messages.created_at, users.full_name AS author_name
                FROM community_messages AS messages
                JOIN users ON users.id = messages.author_id
                ORDER BY messages.created_at DESC, messages.id DESC
            """)
            messages = cursor.fetchall()

    return render_template("community/messages.html", messages=messages)
