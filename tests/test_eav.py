import sqlite3
import unittest
from contextlib import contextmanager
from unittest.mock import patch

from models.eav import EAVModel, validate_data_type


class SqliteConnection:
    """SQLite adapter used to test EAV database operations."""

    def __init__(self, db):
        self.db = db

    @contextmanager
    def cursor(self, **options):
        cursor = SqliteCursor(self.db.cursor())

        try:
            yield cursor
        finally:
            cursor.close()

    def commit(self):
        self.db.commit()

    def rollback(self):
        self.db.rollback()

    def close(self):
        pass


class SqliteCursor:
    """Translate the MySQL-specific EAV queries for SQLite tests."""

    def __init__(self, cursor):
        self.cursor = cursor
        self._lastrowid = None

    def execute(self, statement, parameters=()):
        sql = " ".join(statement.split())
        parameters = tuple(parameters)

        # Translate MySQL entity registration.
        if (
            "INSERT INTO eav_entities" in sql
            and "ON DUPLICATE KEY UPDATE" in sql
        ):
            self.cursor.execute(
                """
                INSERT OR IGNORE INTO eav_entities
                    (entity_type_id, record_id)
                VALUES (?, ?)
                """,
                parameters
            )

            if self.cursor.rowcount == 0:
                self.cursor.execute(
                    """
                    SELECT id
                    FROM eav_entities
                    WHERE entity_type_id = ?
                      AND record_id = ?
                    """,
                    parameters
                )
                self._lastrowid = self.cursor.fetchone()["id"]
            else:
                self._lastrowid = self.cursor.lastrowid

            return

        # Translate MySQL attribute-value upsert.
        if (
            "INSERT INTO eav_values" in sql
            and "ON DUPLICATE KEY UPDATE" in sql
        ):
            sql = """
                INSERT INTO eav_values
                    (entity_id, attribute_id, entity_type_id,
                     attribute_value)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(entity_id, attribute_id)
                DO UPDATE SET
                    attribute_value = excluded.attribute_value
            """

        # Translate MySQL DELETE JOIN.
        if sql.startswith("DELETE v FROM eav_values"):
            sql = """
                DELETE FROM eav_values
                WHERE id IN (
                    SELECT v.id
                    FROM eav_values v
                    JOIN eav_entities e
                        ON v.entity_id = e.id
                    JOIN eav_entity_types t
                        ON e.entity_type_id = t.id
                    JOIN eav_attributes a
                        ON v.attribute_id = a.id
                    WHERE t.entity_name = ?
                      AND e.record_id = ?
                      AND a.attribute_name = ?
                )
            """

        sql = sql.replace("%s", "?")

        self.cursor.execute(sql, parameters)
        self._lastrowid = self.cursor.lastrowid

    @property
    def lastrowid(self):
        return self._lastrowid

    @property
    def rowcount(self):
        return self.cursor.rowcount

    def fetchone(self):
        row = self.cursor.fetchone()

        if row is None:
            return None

        return dict(row)

    def fetchall(self):
        return [dict(row) for row in self.cursor.fetchall()]

    def close(self):
        self.cursor.close()


class EAVTestCase(unittest.TestCase):
    """Shared in-memory database setup for EAV tests."""

    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys = ON")

        self.db.executescript("""
            CREATE TABLE users (
                id INTEGER PRIMARY KEY,
                full_name TEXT NOT NULL
            );

            CREATE TABLE classrooms (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL
            );

            CREATE TABLE courses (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL
            );

            CREATE TABLE staff_members (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL
            );

            INSERT INTO users VALUES (1, 'Test Student');
            INSERT INTO classrooms VALUES (1, 'Room A101');
            INSERT INTO courses VALUES (1, 'Computer Engineering');
            INSERT INTO staff_members VALUES (1, 'Test Staff');

            CREATE TABLE eav_entity_types (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                entity_name TEXT NOT NULL UNIQUE
            );

            CREATE TABLE eav_entities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                entity_type_id INTEGER NOT NULL,
                record_id INTEGER NOT NULL,

                UNIQUE (entity_type_id, record_id),
                UNIQUE (id, entity_type_id),

                FOREIGN KEY (entity_type_id)
                    REFERENCES eav_entity_types(id)
                    ON DELETE CASCADE
            );

            CREATE TABLE eav_attributes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                entity_type_id INTEGER NOT NULL,
                attribute_name TEXT NOT NULL,
                data_type TEXT NOT NULL,
                description TEXT,

                UNIQUE (entity_type_id, attribute_name),
                UNIQUE (id, entity_type_id),

                CHECK (
                    data_type IN (
                        'text',
                        'number',
                        'decimal',
                        'date',
                        'boolean'
                    )
                ),

                FOREIGN KEY (entity_type_id)
                    REFERENCES eav_entity_types(id)
                    ON DELETE CASCADE
            );

            CREATE TABLE eav_values (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                entity_id INTEGER NOT NULL,
                attribute_id INTEGER NOT NULL,
                entity_type_id INTEGER NOT NULL,
                attribute_value TEXT NOT NULL,

                UNIQUE (entity_id, attribute_id),

                FOREIGN KEY (entity_id, entity_type_id)
                    REFERENCES eav_entities(id, entity_type_id)
                    ON DELETE CASCADE,

                FOREIGN KEY (attribute_id, entity_type_id)
                    REFERENCES eav_attributes(id, entity_type_id)
                    ON DELETE CASCADE
            );

            INSERT INTO eav_entity_types (id, entity_name)
            VALUES
                (1, 'users'),
                (2, 'classrooms'),
                (3, 'courses'),
                (4, 'staff_members');
        """)

        self.connection = SqliteConnection(self.db)

        self.patcher = patch(
            "models.eav.get_db_connection",
            return_value=self.connection
        )
        self.patcher.start()
        self.addCleanup(self.patcher.stop)
        self.addCleanup(self.db.close)


class EAVValidationTests(unittest.TestCase):

    def test_supported_entity_names(self):
        for entity in ("users", "courses", "classrooms", "staff_members"):
            EAVModel.validate_entity_name(entity)

    def test_rejects_unsupported_entity(self):
        with self.assertRaises(ValueError):
            EAVModel.validate_entity_name("unknown_table")

    def test_text_validation(self):
        self.assertEqual(
            validate_data_type("text", "Computer Engineering"),
            "Computer Engineering"
        )

    def test_number_validation(self):
        self.assertEqual(
            validate_data_type("number", 25),
            "25"
        )

    def test_decimal_validation(self):
        self.assertEqual(
            validate_data_type("decimal", 12.5),
            "12.5"
        )

    def test_date_validation(self):
        self.assertEqual(
            validate_data_type("date", "2026-12-10"),
            "2026-12-10"
        )

    def test_boolean_validation(self):
        self.assertEqual(validate_data_type("boolean", True), "1")
        self.assertEqual(validate_data_type("boolean", False), "0")

    def test_rejects_invalid_number(self):
        with self.assertRaises(ValueError):
            validate_data_type("number", "not-a-number")

    def test_rejects_invalid_decimal(self):
        with self.assertRaises(ValueError):
            validate_data_type("decimal", "not-a-decimal")

    def test_rejects_invalid_date(self):
        with self.assertRaises(ValueError):
            validate_data_type("date", "invalid-date")

    def test_rejects_invalid_boolean(self):
        with self.assertRaises(ValueError):
            validate_data_type("boolean", "maybe")

    def test_rejects_none_value(self):
        with self.assertRaises(ValueError):
            validate_data_type("text", None)

    def test_rejects_unsupported_data_type(self):
        with self.assertRaises(ValueError):
            validate_data_type("image", "photo.png")


class EAVDatabaseValidationTests(EAVTestCase):

    def test_register_entity_rejects_invalid_entity(self):
        with self.assertRaises(ValueError):
            EAVModel.register_entity("unknown_table", 1)

    def test_register_entity_rejects_invalid_record_id(self):
        with self.assertRaises(ValueError):
            EAVModel.register_entity("users", -1)

    def test_register_entity_rejects_nonexistent_record(self):
        with self.assertRaises(ValueError):
            EAVModel.register_entity("users", 999)

    def test_create_attribute_rejects_invalid_entity(self):
        with self.assertRaises(ValueError):
            EAVModel.create_attribute(
                "unknown_table",
                "department",
                "text"
            )

    def test_create_attribute_rejects_empty_name(self):
        with self.assertRaises(ValueError):
            EAVModel.create_attribute(
                "users",
                "   ",
                "text"
            )

    def test_create_attribute_rejects_invalid_data_type(self):
        with self.assertRaises(ValueError):
            EAVModel.create_attribute(
                "users",
                "department",
                "image"
            )


class EAVCRUDTests(EAVTestCase):

    def setUp(self):
        super().setUp()

        self.entity_id = EAVModel.register_entity("users", 1)

        self.attribute_id = EAVModel.create_attribute(
            "users",
            "department",
            "text",
            "Student department"
        )

    def test_register_entity(self):
        entity_id = EAVModel.register_entity("users", 1)

        self.assertEqual(entity_id, self.entity_id)

        count = self.db.execute(
            "SELECT COUNT(*) FROM eav_entities"
        ).fetchone()[0]

        self.assertEqual(count, 1)

    def test_create_attribute(self):
        attribute_id = EAVModel.create_attribute(
            "users",
            "graduation_year",
            "number"
        )

        self.assertGreater(attribute_id, 0)

        attribute = self.db.execute(
            """
            SELECT attribute_name, data_type
            FROM eav_attributes
            WHERE id = ?
            """,
            (attribute_id,)
        ).fetchone()

        self.assertEqual(attribute["attribute_name"], "graduation_year")
        self.assertEqual(attribute["data_type"], "number")

    def test_duplicate_attribute_is_rejected(self):
        with self.assertRaises(sqlite3.IntegrityError):
            EAVModel.create_attribute(
                "users",
                "department",
                "text"
            )

    def test_set_and_retrieve_attribute_value(self):
        result = EAVModel.set_attribute_value(
            "users",
            1,
            "department",
            "Computer Engineering"
        )

        self.assertTrue(result)

        values = EAVModel.get_attribute_values("users", 1)

        self.assertEqual(
            values,
            [{
                "attribute_name": "department",
                "data_type": "text",
                "attribute_value": "Computer Engineering"
            }]
        )

    def test_update_existing_attribute_value(self):
        EAVModel.set_attribute_value(
            "users",
            1,
            "department",
            "Computer Engineering"
        )

        EAVModel.set_attribute_value(
            "users",
            1,
            "department",
            "Software Engineering"
        )

        values = EAVModel.get_attribute_values("users", 1)

        self.assertEqual(len(values), 1)
        self.assertEqual(
            values[0]["attribute_value"],
            "Software Engineering"
        )

    def test_delete_attribute_value(self):
        EAVModel.set_attribute_value(
            "users",
            1,
            "department",
            "Computer Engineering"
        )

        deleted = EAVModel.delete_attribute_value(
            "users",
            1,
            "department"
        )

        self.assertTrue(deleted)
        self.assertEqual(
            EAVModel.get_attribute_values("users", 1),
            []
        )

    def test_delete_nonexistent_value(self):
        deleted = EAVModel.delete_attribute_value(
            "users",
            1,
            "department"
        )

        self.assertFalse(deleted)

    def test_set_value_for_unregistered_entity(self):
        with self.assertRaises(ValueError):
            EAVModel.set_attribute_value(
                "users",
                999,
                "department",
                "Computer Engineering"
            )

    def test_set_value_with_invalid_data_type(self):
        number_attribute = EAVModel.create_attribute(
            "users",
            "graduation_year",
            "number"
        )

        with self.assertRaises(ValueError):
            EAVModel.set_attribute_value(
                "users",
                1,
                "graduation_year",
                "not-a-number"
            )

    def test_entity_type_relationship_is_enforced(self):
        # A value cannot connect a users entity to a courses attribute.
        course_attribute = EAVModel.create_attribute(
            "courses",
            "course_code",
            "text"
        )

        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute(
                """
                INSERT INTO eav_values
                    (entity_id, attribute_id, entity_type_id,
                     attribute_value)
                VALUES (?, ?, ?, ?)
                """,
                (
                    self.entity_id,
                    course_attribute,
                    1,
                    "CSE"
                )
            )


if __name__ == "__main__":
    unittest.main()