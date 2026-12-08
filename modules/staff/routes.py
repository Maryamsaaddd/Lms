from flask import Blueprint, render_template, session, redirect, url_for, abort
from database import get_db_connection

staff = Blueprint("staff", __name__, url_prefix="/admin")


@staff.route("/dashboard")
def dashboard():

    # Only administrators can access this page
    if session.get("role") != "admin":
        abort(403)

    with get_db_connection() as connection:
        cursor = connection.cursor(dictionary=True)

        cursor.execute("SELECT COUNT(*) AS total FROM classrooms")
        total_classrooms = cursor.fetchone()["total"]

        cursor.execute("SELECT COUNT(*) AS total FROM users")
        total_users = cursor.fetchone()["total"]

        cursor.execute("SELECT COUNT(*) AS total FROM classroom_bookings")
        total_bookings = cursor.fetchone()["total"]

        cursor.close()

    return render_template(
        "admin/dashboard.html",
        total_classrooms=total_classrooms,
        total_users=total_users,
        total_bookings=total_bookings
    )