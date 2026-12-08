import sqlite3
import unittest
from contextlib import contextmanager
from datetime import datetime, timedelta
from unittest.mock import patch

from mysql.connector import IntegrityError, errorcode

from app import app
from modules.facilities import routes


class FacilitiesTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.db.row_factory = sqlite3.Row
        self.addCleanup(self.db.close)

        self.db.executescript("""
            CREATE TABLE classrooms (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                location TEXT NOT NULL,
                capacity INTEGER NOT NULL
            );

            CREATE TABLE classroom_bookings (
                id INTEGER PRIMARY KEY,
                classroom_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                starts_at TEXT NOT NULL,
                UNIQUE (classroom_id, starts_at)
            );

            INSERT INTO classrooms
            VALUES (1, 'Room A101', 'Building A', 30);
        """)

        config_patcher = patch.dict(
            app.config,
            TESTING=True,
            SECRET_KEY="facilities-test"
        )
        config_patcher.start()
        self.addCleanup(config_patcher.stop)

        db_patcher = patch.object(
            routes,
            "get_db_connection",
            self.connect
        )
        db_patcher.start()
        self.addCleanup(db_patcher.stop)

        self.client = app.test_client()
        self.booking_url = "/classrooms/1/book"

        self.future = (
            datetime.now() + timedelta(days=1)
        ).replace(second=0, microsecond=0)

    @contextmanager
    def connect(self):
        yield SqliteConnection(self.db)

    def sign_in(self, user_id=7):
        with self.client.session_transaction() as session:
            session.clear()
            session["user_id"] = user_id

    def booking_form_data(self):
        self.assertEqual(
            self.client.get(self.booking_url).status_code,
            200
        )

        with self.client.session_transaction() as session:
            return {
                "csrf_token": session["booking_csrf_token"],
                "starts_at": self.future.strftime(
                    routes.BOOKING_TIME_FORMAT
                ),
            }

    def test_classrooms_require_login_and_list_room_details(self):
        self.assertEqual(
            self.client.get("/classrooms").status_code,
            401
        )

        self.assertEqual(
            self.client.get(self.booking_url).status_code,
            401
        )

        self.sign_in()

        listing = self.client.get("/classrooms")

        self.assertEqual(listing.status_code, 200)

        for label in (
            b"Room A101",
            b"Building A",
            b"30 seats",
            b"Book Classroom"
        ):
            self.assertIn(label, listing.data)

    def test_book_classroom_and_confirm_for_owner(self):
        self.sign_in()

        form_data = self.booking_form_data()

        response = self.client.post(
            self.booking_url,
            data=form_data
        )

        self.assertEqual(response.status_code, 303)

        booking = self.db.execute(
            "SELECT classroom_id, user_id, starts_at "
            "FROM classroom_bookings"
        ).fetchone()

        self.assertEqual(
            tuple(booking),
            (1, 7, self.future.isoformat(" "))
        )

        confirmation = self.client.get(response.location)

        self.assertEqual(confirmation.status_code, 200)
        self.assertIn(b"Booking confirmed", confirmation.data)
        self.assertIn(b"Room A101", confirmation.data)

        self.assertEqual(
            self.client.post(
                self.booking_url,
                data=form_data
            ).status_code,
            409
        )

        self.sign_in(user_id=8)

        self.assertEqual(
            self.client.get(response.location).status_code,
            404
        )

    def test_booking_validates_request_and_date(self):
        self.sign_in()

        form_data = self.booking_form_data()

        self.assertEqual(
            self.client.head(
                self.booking_url,
                data=form_data
            ).status_code,
            200
        )

        self.assertEqual(
            self.client.post(
                self.booking_url,
                data={"starts_at": form_data["starts_at"]}
            ).status_code,
            400
        )

        self.assertEqual(
            self.client.post(
                self.booking_url,
                data={**form_data, "starts_at": "invalid"}
            ).status_code,
            400
        )

        past = (
            self.future - timedelta(days=2)
        ).strftime(routes.BOOKING_TIME_FORMAT)

        self.assertEqual(
            self.client.post(
                self.booking_url,
                data={**form_data, "starts_at": past}
            ).status_code,
            400
        )

        self.assertEqual(
            self.db.execute(
                "SELECT COUNT(*) FROM classroom_bookings"
            ).fetchone()[0],
            0
        )


class SqliteConnection:
    """Use SQLite's in-memory database to test Flask routes without MySQL."""

    def __init__(self, db):
        self.db = db

    @contextmanager
    def cursor(self, **options):
        cursor = self.db.cursor()

        try:
            yield SqliteCursor(cursor)
        finally:
            cursor.close()

    def commit(self):
        self.db.commit()

    def rollback(self):
        self.db.rollback()


class SqliteCursor:
    def __init__(self, cursor):
        self.cursor = cursor

    def execute(self, statement, parameters=()):
        values = tuple(
            value.isoformat(" ") if isinstance(value, datetime) else value
            for value in parameters
        )

        try:
            self.cursor.execute(
                statement.replace("%s", "?"),
                values
            )

        except sqlite3.IntegrityError as exc:
            if "UNIQUE constraint failed" not in str(exc):
                raise

            raise IntegrityError(
                msg=str(exc),
                errno=errorcode.ER_DUP_ENTRY
            ) from exc

    @property
    def lastrowid(self):
        return self.cursor.lastrowid

    def fetchall(self):
        return self.cursor.fetchall()

    def fetchone(self):
        row = self.cursor.fetchone()

        if row is None:
            return None

        values = dict(row)

        if "starts_at" in values:
            values["starts_at"] = datetime.fromisoformat(
                values["starts_at"]
            )

        return values