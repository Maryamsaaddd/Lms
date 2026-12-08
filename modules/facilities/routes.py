from datetime import datetime
from secrets import compare_digest, token_urlsafe

from flask import Blueprint, abort, redirect, render_template, request, session, url_for
from mysql.connector import IntegrityError, errorcode

from database import get_db_connection


facilities = Blueprint("facilities", __name__)
BOOKING_TIME_FORMAT = "%Y-%m-%dT%H:%M"


@facilities.before_request
def require_login():
    if session.get("user_id") is None:
        abort(401, description="Log in to access classrooms and bookings.")


@facilities.get("/classrooms")
def classrooms():
    with get_db_connection() as connection, connection.cursor(dictionary=True) as cursor:
        cursor.execute("SELECT id, name, location, capacity FROM classrooms ORDER BY location, name")
        rooms = cursor.fetchall()
    return render_template("facilities/classrooms.html", rooms=rooms)


@facilities.route("/classrooms/<int:classroom_id>/book", methods=["GET", "POST"])
def book_classroom(classroom_id):
    submitted_time = request.form.get("starts_at", "")

    if request.method == "POST":
        expected_token = session.get("booking_csrf_token", "")
        supplied_token = request.form.get("csrf_token", "")
        if not expected_token or not compare_digest(expected_token.encode(), supplied_token.encode()):
            abort(400, description="Reopen the booking form and submit it again.")

    with get_db_connection() as connection, connection.cursor(dictionary=True, buffered=True) as cursor:
        cursor.execute("SELECT id, name, location, capacity FROM classrooms WHERE id = %s", (classroom_id,))
        room = cursor.fetchone()
        if room is None:
            abort(404, description="Classroom not found.")
        if request.method != "POST":
            return _booking_form(room)

        try:
            starts_at = datetime.strptime(submitted_time, BOOKING_TIME_FORMAT)
        except ValueError:
            return _booking_form(room, submitted_time, "Choose a valid booking date and time."), 400

        if starts_at < datetime.now().replace(second=0, microsecond=0):
            return _booking_form(room, submitted_time, "Choose a date and time that has not passed."), 400

        try:
            cursor.execute(
                "INSERT INTO classroom_bookings (classroom_id, user_id, starts_at) VALUES (%s, %s, %s)",
                (classroom_id, session["user_id"], starts_at),
            )
        except IntegrityError as exc:
            if exc.errno != errorcode.ER_DUP_ENTRY:
                raise
            connection.rollback()
            return _booking_form(room, submitted_time, "This classroom is already booked at that time."), 409

        booking_id = cursor.lastrowid
        connection.commit()
    return redirect(url_for("facilities.booking_confirmation", booking_id=booking_id), code=303)


@facilities.get("/classrooms/bookings/<int:booking_id>")
def booking_confirmation(booking_id):
    with get_db_connection() as connection, connection.cursor(dictionary=True, buffered=True) as cursor:
        cursor.execute(
            """
            SELECT classrooms.name, classrooms.location, classroom_bookings.starts_at
            FROM classroom_bookings
            JOIN classrooms ON classrooms.id = classroom_bookings.classroom_id
            WHERE classroom_bookings.id = %s AND classroom_bookings.user_id = %s
            """,
            (booking_id, session["user_id"]),
        )
        booking = cursor.fetchone()
    if booking is None:
        abort(404, description="Booking not found.")
    return render_template("facilities/booking_confirmation.html", booking=booking)


def _booking_form(room, submitted_time="", error=None):
    csrf_token = session.get("booking_csrf_token")
    if csrf_token is None:
        csrf_token = token_urlsafe(32)
        session["booking_csrf_token"] = csrf_token

    return render_template(
        "facilities/book_classroom.html",
        room=room,
        earliest_start=datetime.now().strftime(BOOKING_TIME_FORMAT),
        submitted_time=submitted_time,
        csrf_token=csrf_token,
        error=error,
    )
@facilities.get("/my-bookings")
def my_bookings():
    with get_db_connection() as connection, connection.cursor(dictionary=True) as cursor:
        cursor.execute("""
            SELECT
                classroom_bookings.id,
                classrooms.name,
                classrooms.location,
                classroom_bookings.starts_at
            FROM classroom_bookings
            JOIN classrooms
                ON classrooms.id = classroom_bookings.classroom_id
            WHERE classroom_bookings.user_id = %s
            ORDER BY classroom_bookings.starts_at DESC
        """, (session["user_id"],))

        bookings = cursor.fetchall()

    return render_template(
        "facilities/my_bookings.html",
        bookings=bookings
    )