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

        print("STAFF DIRECTORY DATA:", staff_members)
        print("TOTAL STAFF:", len(staff_members))

        cursor.close()

    return render_template(
        "staff/directory.html",
        staff_members=staff_members
    )

# LMS-10: View Staff Assigned Courses
@staff.route("/<int:staff_id>/courses", methods=["GET"])
def staff_assigned_courses(staff_id):

    if session.get("user_id") is None:
        return redirect(url_for("authentication.login"))

    if session.get("role") != "admin":
        abort(403)

    with get_db_connection() as connection:
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT id, full_name, email, department, job_title
            FROM staff_members
            WHERE id = %s
        """, (staff_id,))

        staff_member = cursor.fetchone()

        if staff_member is None:
            abort(404)

        cursor.execute("""
            SELECT c.id, c.course_code, c.course_name, c.description
            FROM staff_courses sc
            JOIN courses c ON sc.course_id = c.id
            WHERE sc.staff_id = %s
            ORDER BY c.course_name ASC
        """, (staff_id,))

        assigned_courses = cursor.fetchall()
        cursor.close()

    return render_template(
        "staff/assigned_courses.html",
        staff_member=staff_member,
        assigned_courses=assigned_courses
    )

# LMS-10: Assign Courses to Staff
@staff.route("/<int:staff_id>/assign-courses", methods=["GET", "POST"])
def assign_courses(staff_id):
    if session.get("user_id") is None:
        return redirect(url_for("authentication.login"))

    if session.get("role") != "admin":
        abort(403)

    with get_db_connection() as connection:
        cursor = connection.cursor(dictionary=True)

        # Get staff member
        cursor.execute("""
            SELECT id, full_name, email, department, job_title
            FROM staff_members
            WHERE id = %s
        """, (staff_id,))

        staff_member = cursor.fetchone()

        if staff_member is None:
            cursor.close()
            abort(404)

        # Get all available courses
        cursor.execute("""
            SELECT id, course_code, course_name, description
            FROM courses
            ORDER BY course_name ASC
        """)

        courses = cursor.fetchall()

        if request.method == "POST":

            selected_courses = request.form.getlist("course_ids")

            valid_course_ids = {
                str(course["id"]) for course in courses
            }
            # Validate selected courses
            if not set(selected_courses).issubset(valid_course_ids):
                cursor.close()
                abort(400)

            # Delete previous assignments for this staff member
            cursor.execute("""
                DELETE FROM staff_courses
                WHERE staff_id = %s
            """, (staff_id,))

            # Save the currently selected courses
            if selected_courses:
                cursor.executemany("""
                    INSERT INTO staff_courses
                    (staff_id, course_id)
                    VALUES (%s, %s)
                """, [
                    (staff_id, int(course_id))
                    for course_id in set(selected_courses)
                ])

            connection.commit()
            cursor.close()

            flash("Courses updated successfully.", "success")

            return redirect(url_for(
                "staff.staff_assigned_courses",
                staff_id=staff_id
            ))

        # Get courses already assigned to this staff member
        cursor.execute("""
            SELECT course_id
            FROM staff_courses
            WHERE staff_id = %s
        """, (staff_id,))

        assigned_course_ids = [
            row["course_id"] for row in cursor.fetchall()
        ]

        cursor.close()

    return render_template(
        "staff/assign_courses.html",
        staff_member=staff_member,
        courses=courses,
        assigned_course_ids=assigned_course_ids
    )
