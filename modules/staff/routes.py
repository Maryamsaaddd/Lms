import re
from secrets import compare_digest, token_urlsafe

from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for
from mysql.connector import IntegrityError, errorcode

from database import get_db_connection


staff = Blueprint("staff", __name__, url_prefix="/admin")

STAFF_FIELDS = {
    "full_name": ("Full name", 100),
    "email": ("Work email", 150),
    "department": ("Department", 100),
    "job_title": ("Job title", 100),
}

EMAIL_PATTERN = re.compile(
    r"[a-z0-9.!#$%&'*+/=?^_`{|}~-]+"
    r"@[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"
    r"(?:\.[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?)+"
)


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


@staff.route("/staff/add", methods=["GET", "POST"])
def add_staff_member():
    if session.get("user_id") is None:
        return redirect(url_for("authentication.login"))

    if session.get("role") != "admin":
        abort(403)

    csrf_token = session.get("staff_create_csrf_token")

    if request.method != "POST":
        if csrf_token is None:
            csrf_token = token_urlsafe(32)
            session["staff_create_csrf_token"] = csrf_token

        return _staff_form(csrf_token, {}, {})

    supplied_token = request.form.get("csrf_token", "")

    if not csrf_token or not compare_digest(
        csrf_token.encode(), supplied_token.encode()
    ):
        abort(400, description="Reopen the staff form and submit it again.")

    values = {
        field: request.form.get(field, "").strip()
        for field in STAFF_FIELDS
    }

    values["email"] = values["email"].lower()

    errors = {}

    for field, (label, limit) in STAFF_FIELDS.items():
        if not values[field]:
            errors[field] = f"{label} is required."
        elif len(values[field]) > limit:
            errors[field] = f"{label} must be {limit} characters or fewer."

    if "email" not in errors and not EMAIL_PATTERN.fullmatch(values["email"]):
        errors["email"] = "Enter a valid work email address."

    if errors:
        return _staff_form(csrf_token, values, errors), 400

    with get_db_connection() as connection, connection.cursor() as cursor:
        try:
            cursor.execute(
                """
                INSERT INTO staff_members
                    (full_name, email, department, job_title)
                VALUES (%s, %s, %s, %s)
                """,
                (
                    values["full_name"],
                    values["email"],
                    values["department"],
                    values["job_title"],
                ),
            )

        except IntegrityError as exc:
            if exc.errno != errorcode.ER_DUP_ENTRY:
                raise

            connection.rollback()
            errors["email"] = "A staff member already uses this work email."

            return _staff_form(csrf_token, values, errors), 409

        connection.commit()

    flash("Staff member added.", "staff_added")

    return redirect(url_for("staff.add_staff_member"), code=303)


def _staff_form(csrf_token, values, errors):
    return render_template(
        "staff/add_member.html",
        csrf_token=csrf_token,
        fields=STAFF_FIELDS,
        values=values,
        errors=errors,
    )


# LMS-09: View Staff Directory
@staff.route("/staff", methods=["GET"])
def staff_directory():

    # Only logged-in administrators can access the directory
    if session.get("user_id") is None:
        return redirect(url_for("authentication.login"))

    if session.get("role") != "admin":
        abort(403)

    # Retrieve all staff members from the database
    with get_db_connection() as connection:
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT id, full_name, email, department, job_title
            FROM staff_members
            ORDER BY full_name ASC
        """)

        staff_members = cursor.fetchall()
        cursor.close()

    return render_template(
        "staff/directory.html",
        staff_members=staff_members
    )