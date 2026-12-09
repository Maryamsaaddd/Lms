import sqlite3
import unittest
from contextlib import nullcontext
from unittest.mock import patch

from app import app
from modules.staff import routes
from test_facilities import SqliteConnection


class StaffTests(unittest.TestCase):
    def test_admin_can_add_staff_member_once_per_email(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.execute("""
            CREATE TABLE staff_members (
                id INTEGER PRIMARY KEY,
                full_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                department TEXT NOT NULL,
                job_title TEXT NOT NULL
            )
        """)

        with (
            patch.dict(app.config, TESTING=True, SECRET_KEY="staff-test"),
            patch.object(
                routes,
                "get_db_connection",
                return_value=nullcontext(SqliteConnection(db)),
            ),
        ):
            client = app.test_client()
            with client.session_transaction() as session:
                session.update(user_id=1, role="admin")

            form_url = "/admin/staff/add"
            dashboard = client.get("/dashboard")
            self.assertEqual(dashboard.status_code, 200)
            self.assertIn(b'href="/admin/staff/add"', dashboard.data)

            form = client.get(form_url)
            self.assertEqual(form.status_code, 200)
            with client.session_transaction() as session:
                csrf_token = session["staff_create_csrf_token"]
            self.assertIn(csrf_token.encode(), form.data)

            staff_details = {
                "full_name": "Alex Morgan",
                "email": "alex.morgan@example.edu",
                "department": "Engineering",
                "job_title": "Lab Coordinator",
                "csrf_token": csrf_token,
            }
            result = client.post(form_url, data=staff_details, follow_redirects=True)
            self.assertEqual([response.status_code for response in result.history], [303])
            self.assertEqual(result.status_code, 200)
            self.assertIn(b"Staff member added.", result.data)

            duplicate = client.post(
                form_url,
                data={**staff_details, "email": "ALEX.MORGAN@example.edu"},
            )
            self.assertEqual(duplicate.status_code, 409)
            self.assertIn(b"A staff member already uses this work email.", duplicate.data)

            rows = db.execute(
                "SELECT full_name, email, department, job_title FROM staff_members"
            ).fetchall()
            self.assertEqual(
                rows,
                [("Alex Morgan", "alex.morgan@example.edu", "Engineering", "Lab Coordinator")],
            )
