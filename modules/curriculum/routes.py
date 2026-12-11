from flask import Blueprint, render_template, session, abort, redirect, url_for, flash
from database import get_db_connection

curriculum = Blueprint("curriculum", __name__)


@curriculum.route("/courses")
def course_catalog():

    if session.get("user_id") is None:
        abort(401)

    student_id = session["user_id"]

    with get_db_connection() as connection:
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                courses.id,
                courses.course_code,
                courses.course_name,
                courses.description,
                CASE
                    WHEN enrollments.id IS NOT NULL THEN TRUE
                    ELSE FALSE
                END AS is_enrolled
            FROM courses
            LEFT JOIN enrollments
                ON courses.id = enrollments.course_id
                AND enrollments.student_id = %s
            ORDER BY courses.course_code
        """, (student_id,))

        courses = cursor.fetchall()
        cursor.close()

    return render_template(
        "curriculum/course_catalog.html",
        courses=courses
    )


@curriculum.route("/my-courses")
def my_courses():

    student_id = session.get("user_id")

    if student_id is None:
        abort(401)

    if session.get("role") != "student":
        abort(403)

    with get_db_connection() as connection:
        with connection.cursor(dictionary=True) as cursor:
            cursor.execute("""
                SELECT
                    courses.id,
                    courses.course_code,
                    courses.course_name,
                    courses.description
                FROM enrollments
                JOIN courses ON courses.id = enrollments.course_id
                WHERE enrollments.student_id = %s
                ORDER BY courses.course_code
            """, (student_id,))

            courses = cursor.fetchall()

    return render_template(
        "curriculum/my_courses.html",
        courses=courses
    )


@curriculum.route("/enroll/<int:course_id>", methods=["POST"])
def enroll(course_id):

    if session.get("user_id") is None:
        abort(401)

    if session.get("role") != "student":
        abort(403)

    student_id = session["user_id"]

    with get_db_connection() as connection:
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            "SELECT id FROM courses WHERE id = %s",
            (course_id,)
        )

        course = cursor.fetchone()

        if not course:
            abort(404)

        cursor.execute("""
            SELECT id FROM enrollments
            WHERE student_id = %s AND course_id = %s
        """, (student_id, course_id))

        existing = cursor.fetchone()

        if existing:
            flash("You are already enrolled in this course.")
        else:
            cursor.execute("""
                INSERT INTO enrollments (student_id, course_id)
                VALUES (%s, %s)
            """, (student_id, course_id))

            connection.commit()

            flash("Successfully enrolled in the course!")

        cursor.close()

    return redirect(url_for("curriculum.course_catalog"))


@curriculum.route("/unenroll/<int:course_id>", methods=["POST"])
def unenroll(course_id):

    if session.get("user_id") is None:
        abort(401)

    if session.get("role") != "student":
        abort(403)

    student_id = session["user_id"]

    with get_db_connection() as connection:
        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM enrollments
            WHERE student_id = %s AND course_id = %s
        """, (student_id, course_id))

        connection.commit()

        if cursor.rowcount > 0:
            flash("Successfully unenrolled from the course!")
        else:
            flash("You are not enrolled in this course.")

        cursor.close()

    return redirect(url_for("curriculum.course_catalog"))