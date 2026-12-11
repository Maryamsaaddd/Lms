import sqlite3
import unittest
from datetime import datetime
from unittest.mock import patch

from app import app
from modules.community import routes


class CommunityTests(unittest.TestCase):

    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.db.row_factory = sqlite3.Row
        self.addCleanup(self.db.close)

        self.db.executescript("""
            CREATE TABLE users (
                id INTEGER PRIMARY KEY,
                full_name TEXT NOT NULL
            );

            CREATE TABLE community_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                author_id INTEGER NOT NULL,
                body TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (author_id) REFERENCES users(id)
            );

            CREATE TABLE announcements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                created_by INTEGER NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            INSERT INTO users (id, full_name)
            VALUES (1, 'Maryam Saad');
        """)

        config_patcher = patch.dict(
            app.config,
            TESTING=True,
            SECRET_KEY="community-test"
        )
        config_patcher.start()
        self.addCleanup(config_patcher.stop)

        db_patcher = patch.object(
            routes,
            "get_db_connection",
            return_value=SqliteConnection(self.db)
        )
        db_patcher.start()
        self.addCleanup(db_patcher.stop)

        self.client = app.test_client()

    def sign_in(self, user_id=1, role="student"):
        with self.client.session_transaction() as session:
            session.clear()
            session.update(user_id=user_id, role=role)

    def flashed_messages(self):
        with self.client.session_transaction() as session:
            return [
                message
                for category, message in session.get("_flashes", [])
            ]

    def test_student_can_view_and_post_community_messages(self):
        self.sign_in()

        page = self.client.get("/community/messages")

        self.assertEqual(page.status_code, 200)
        self.assertIn(
            b"No community messages have been posted yet.",
            page.data
        )

        response = self.client.post(
            "/community/messages",
            data={"body": "Hello everyone!"}
        )

        self.assertEqual(response.status_code, 302)

        message = self.db.execute("""
            SELECT author_id, body
            FROM community_messages
        """).fetchone()

        self.assertEqual(tuple(message), (1, "Hello everyone!"))

        page = self.client.get("/community/messages")

        self.assertEqual(page.status_code, 200)
        self.assertIn(b"Maryam Saad", page.data)
        self.assertIn(b"Hello everyone!", page.data)

    def test_student_cannot_post_empty_message(self):
        self.sign_in()

        response = self.client.post(
            "/community/messages",
            data={"body": "   "}
        )

        self.assertEqual(response.status_code, 302)
        self.assertIn(
            "Please enter a message before posting.",
            self.flashed_messages()
        )

        count = self.db.execute(
            "SELECT COUNT(*) FROM community_messages"
        ).fetchone()[0]

        self.assertEqual(count, 0)

    def test_messages_require_student_role_and_login(self):
        response = self.client.get("/community/messages")

        self.assertEqual(response.status_code, 302)
        self.assertIn("/login", response.location)

        self.sign_in(role="admin")

        self.assertEqual(
            self.client.get("/community/messages").status_code,
            403
        )

    def test_user_can_view_announcements(self):
        self.db.execute("""
            INSERT INTO announcements (title, content, created_by)
            VALUES (?, ?, ?)
        """, ("Exam Schedule", "Final exams start next week.", 1))
        self.db.commit()

        self.sign_in()

        response = self.client.get("/community/announcements")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Exam Schedule", response.data)
        self.assertIn(b"Final exams start next week.", response.data)

    def test_announcements_require_login(self):
        response = self.client.get("/community/announcements")

        self.assertEqual(response.status_code, 403)

    def test_only_admin_can_create_announcements(self):
        self.sign_in(role="student")

        self.assertEqual(
            self.client.get("/community/announcements/create").status_code,
            403
        )

        self.assertEqual(
            self.client.post(
                "/community/announcements/create",
                data={
                    "title": "Important Notice",
                    "content": "University announcement."
                }
            ).status_code,
            403
        )

    def test_admin_can_create_announcement(self):
        self.sign_in(role="admin")

        form = self.client.get("/community/announcements/create")

        self.assertEqual(form.status_code, 200)

        response = self.client.post(
            "/community/announcements/create",
            data={
                "title": "Important Notice",
                "content": "University announcement."
            }
        )

        self.assertEqual(response.status_code, 302)

        announcement = self.db.execute("""
            SELECT title, content, created_by
            FROM announcements
        """).fetchone()

        self.assertEqual(
            tuple(announcement),
            (
                "Important Notice",
                "University announcement.",
                1
            )
        )

    def test_admin_cannot_create_empty_announcement(self):
        self.sign_in(role="admin")

        response = self.client.post(
            "/community/announcements/create",
            data={
                "title": "   ",
                "content": "   "
            }
        )

        self.assertEqual(response.status_code, 302)
        self.assertIn(
            "Please enter both a title and announcement.",
            self.flashed_messages()
        )

        count = self.db.execute(
            "SELECT COUNT(*) FROM announcements"
        ).fetchone()[0]

        self.assertEqual(count, 0)


class SqliteConnection:
    """Use SQLite's in-memory database to test Community routes."""

    def __init__(self, db):
        self.db = db

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return False

    def cursor(self, dictionary=False):
        return SqliteCursor(self.db.cursor(), dictionary)

    def commit(self):
        self.db.commit()

    def rollback(self):
        self.db.rollback()


class SqliteCursor:
    def __init__(self, cursor, dictionary=False):
        self.cursor = cursor
        self.dictionary = dictionary

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()
        return False

    def execute(self, statement, parameters=()):
        self.cursor.execute(
            statement.replace("%s", "?"),
            parameters
        )

    def fetchall(self):
        rows = self.cursor.fetchall()

        if self.dictionary:
            return [
                self.convert_row(row)
                for row in rows
            ]

        return rows

    def fetchone(self):
        row = self.cursor.fetchone()

        if row is None:
            return None

        return self.convert_row(row) if self.dictionary else row

    def close(self):
        self.cursor.close()

    @staticmethod
    def convert_row(row):
        values = dict(row)

        if "created_at" in values and isinstance(values["created_at"], str):
            values["created_at"] = datetime.fromisoformat(
                values["created_at"]
            )

        return values
    