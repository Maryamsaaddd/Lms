from flask import (
    Blueprint, abort, flash, redirect, render_template, request, session, url_for
)

from database import get_db_connection

community = Blueprint("community", __name__, url_prefix="/community")


@community.route("/announcements", methods=["GET"])
def view_announcements():
    if session.get("user_id") is None:
        abort(403)

    with get_db_connection() as connection:
        cursor = connection.cursor(dictionary=True)
        cursor.execute("""
            SELECT *
            FROM announcements
            ORDER BY created_at DESC
        """)
        announcements = cursor.fetchall()
        cursor.close()

    return render_template(
        "community/announcements.html",
        announcements=announcements
    )


@community.route("/announcements/create", methods=["GET", "POST"])
def create_announcement():
    if session.get("user_id") is None:
        abort(403)

    if session.get("role") != "admin":
        abort(403)

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        content = request.form.get("content", "").strip()

        if not title or not content:
            flash("Please enter both a title and announcement.", "error")
            return redirect(url_for("community.create_announcement"))

        with get_db_connection() as connection:
            cursor = connection.cursor()
            cursor.execute("""
                INSERT INTO announcements (title, content, created_by)
                VALUES (%s, %s, %s)
            """, (title, content, session["user_id"]))
            connection.commit()
            cursor.close()

        flash("Announcement created successfully!", "success")
        return redirect(url_for("community.view_announcements"))

    return render_template("community/create_announcements.html")


@community.route("/messages", methods=["GET", "POST"])
def view_messages():
    if session.get("user_id") is None:
        return redirect(url_for("authentication.login"))

    if session.get("role") != "student":
        abort(403)

    if request.method == "POST":
        body = request.form.get("body", "").strip()

        if not body:
            flash("Please enter a message before posting.", "error")
            return redirect(url_for("community.view_messages"))

        with get_db_connection() as connection:
            cursor = connection.cursor()

            cursor.execute("""
                INSERT INTO community_messages (author_id, body)
                VALUES (%s, %s)
            """, (session["user_id"], body))

            connection.commit()
            cursor.close()

        flash("Your message has been posted successfully!", "success")
        return redirect(url_for("community.view_messages"))

    with get_db_connection() as connection:
        with connection.cursor(dictionary=True) as cursor:
            cursor.execute("""
                SELECT messages.body, messages.created_at,
                       users.full_name AS author_name
                FROM community_messages AS messages
                JOIN users ON users.id = messages.author_id
                ORDER BY messages.created_at DESC, messages.id DESC
            """)
            messages = cursor.fetchall()

    return render_template("community/messages.html", messages=messages)
