from flask import Blueprint, render_template, session, abort
from database import get_db_connection

curriculum = Blueprint("curriculum", __name__)


@curriculum.route("/courses")
def course_catalog():

    # Only logged-in students can view the course catalog
    if session.get("user_id") is None:
        abort(401)

    with get_db_connection() as connection:
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT id, course_code, course_name, description
            FROM courses
            ORDER BY course_code
        """)

        courses = cursor.fetchall()
        cursor.close()

    return render_template(
        "curriculum/course_catalog.html",
        courses=courses
    )