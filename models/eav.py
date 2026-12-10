from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from database import get_db_connection


# Existing LMS tables supported by the EAV model.
# Table names are restricted to this allowlist for SQL safety.
SUPPORTED_ENTITIES = {
    "users",
    "classrooms",
    "courses",
    "staff_members"
}

SUPPORTED_DATA_TYPES = {
    "text",
    "number",
    "decimal",
    "date",
    "boolean"
}


def validate_data_type(data_type, value):
    """Validate a dynamic attribute value according to its data type."""

    if data_type not in SUPPORTED_DATA_TYPES:
        raise ValueError("Unsupported attribute data type.")

    if value is None:
        raise ValueError("Attribute value cannot be empty.")

    if data_type == "text":
        return str(value)

    if data_type == "number":
        try:
            number = int(value)
        except (ValueError, TypeError):
            raise ValueError("Value must be a valid integer.")
        return str(number)

    if data_type == "decimal":
        try:
            number = Decimal(str(value))
        except (InvalidOperation, ValueError, TypeError):
            raise ValueError("Value must be a valid decimal.")

        if not number.is_finite():
            raise ValueError("Value must be a finite decimal.")

        return str(number)

    if data_type == "date":
        try:
            if isinstance(value, datetime):
                parsed_date = value.date()
            elif isinstance(value, date):
                parsed_date = value
            else:
                parsed_date = date.fromisoformat(str(value))
        except (ValueError, TypeError):
            raise ValueError("Value must be a valid date (YYYY-MM-DD).")

        return parsed_date.isoformat()

    if data_type == "boolean":
        if isinstance(value, bool):
            return "1" if value else "0"

        if str(value).lower() in ("true", "1"):
            return "1"

        if str(value).lower() in ("false", "0"):
            return "0"

        raise ValueError("Boolean value must be true, false, 1, or 0.")


class EAVModel:
    """Manage dynamic attributes for existing LMS records."""

    @staticmethod
    def validate_entity_name(entity_name):
        """Check whether an LMS entity type is supported."""

        if entity_name not in SUPPORTED_ENTITIES:
            raise ValueError("Unsupported LMS entity type.")

    @staticmethod
    def register_entity(entity_name, record_id):
        """
        Register an existing LMS record in the EAV system.

        The record must already exist in its original LMS table.
        """

        EAVModel.validate_entity_name(entity_name)

        try:
            record_id = int(record_id)
        except (ValueError, TypeError):
            raise ValueError("Record ID must be a positive integer.")

        if record_id <= 0:
            raise ValueError("Record ID must be a positive integer.")

        connection = get_db_connection()

        try:
            with connection.cursor(dictionary=True) as cursor:

                # Find the entity type.
                cursor.execute(
                    """
                    SELECT id
                    FROM eav_entity_types
                    WHERE entity_name = %s
                    """,
                    (entity_name,)
                )

                entity_type = cursor.fetchone()

                if not entity_type:
                    raise ValueError("Entity type is not registered.")

                entity_type_id = entity_type["id"]

                # Check that the original LMS record exists.
                # The table name is safe because it passed the allowlist.
                cursor.execute(
                    f"SELECT id FROM {entity_name} WHERE id = %s",
                    (record_id,)
                )

                existing_record = cursor.fetchone()

                if not existing_record:
                    raise ValueError("The LMS record does not exist.")

                # Register the record if it is not already registered.
                cursor.execute(
                    """
                    INSERT INTO eav_entities (entity_type_id, record_id)
                    VALUES (%s, %s)
                    ON DUPLICATE KEY UPDATE id = LAST_INSERT_ID(id)
                    """,
                    (entity_type_id, record_id)
                )

                entity_id = cursor.lastrowid

            connection.commit()
            return entity_id

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    @staticmethod
    def create_attribute(entity_name, attribute_name, data_type,
                         description=None):
        """Create a dynamic attribute for an LMS entity type."""

        EAVModel.validate_entity_name(entity_name)

        if not attribute_name or not attribute_name.strip():
            raise ValueError("Attribute name cannot be empty.")

        attribute_name = attribute_name.strip()

        if data_type not in SUPPORTED_DATA_TYPES:
            raise ValueError("Unsupported attribute data type.")

        connection = get_db_connection()

        try:
            with connection.cursor(dictionary=True) as cursor:

                cursor.execute(
                    """
                    SELECT id
                    FROM eav_entity_types
                    WHERE entity_name = %s
                    """,
                    (entity_name,)
                )

                entity_type = cursor.fetchone()

                if not entity_type:
                    raise ValueError("Entity type is not registered.")

                cursor.execute(
                    """
                    INSERT INTO eav_attributes
                        (entity_type_id, attribute_name, data_type, description)
                    VALUES (%s, %s, %s, %s)
                    """,
                    (
                        entity_type["id"],
                        attribute_name,
                        data_type,
                        description
                    )
                )

                attribute_id = cursor.lastrowid

            connection.commit()
            return attribute_id

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    @staticmethod
    def set_attribute_value(entity_name, record_id,
                            attribute_name, value):
        """Add or update a dynamic attribute value."""

        EAVModel.validate_entity_name(entity_name)

        connection = get_db_connection()

        try:
            with connection.cursor(dictionary=True) as cursor:

                # Find the entity type.
                cursor.execute(
                    """
                    SELECT id
                    FROM eav_entity_types
                    WHERE entity_name = %s
                    """,
                    (entity_name,)
                )

                entity_type = cursor.fetchone()

                if not entity_type:
                    raise ValueError("Entity type is not registered.")

                entity_type_id = entity_type["id"]

                # Find the attribute and its expected data type.
                cursor.execute(
                    """
                    SELECT id, data_type
                    FROM eav_attributes
                    WHERE entity_type_id = %s
                      AND attribute_name = %s
                    """,
                    (entity_type_id, attribute_name)
                )

                attribute = cursor.fetchone()

                if not attribute:
                    raise ValueError("Attribute does not exist.")

                # Validate the supplied value.
                validated_value = validate_data_type(
                    attribute["data_type"],
                    value
                )

                # Find the registered entity.
                cursor.execute(
                    """
                    SELECT id
                    FROM eav_entities
                    WHERE entity_type_id = %s
                      AND record_id = %s
                    """,
                    (entity_type_id, record_id)
                )

                entity = cursor.fetchone()

                if not entity:
                    raise ValueError(
                        "LMS record must be registered before adding values."
                    )

                # Insert or update the value.
                cursor.execute(
                    """
                    INSERT INTO eav_values
                        (entity_id, attribute_id, entity_type_id,
                         attribute_value)
                    VALUES (%s, %s, %s, %s)
                    ON DUPLICATE KEY UPDATE
                        attribute_value = VALUES(attribute_value)
                    """,
                    (
                        entity["id"],
                        attribute["id"],
                        entity_type_id,
                        validated_value
                    )
                )

            connection.commit()
            return True

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    @staticmethod
    def get_attribute_values(entity_name, record_id):
        """Retrieve all dynamic attributes for an LMS record."""

        EAVModel.validate_entity_name(entity_name)

        connection = get_db_connection()

        try:
            with connection.cursor(dictionary=True) as cursor:

                cursor.execute(
                    """
                    SELECT
                        a.attribute_name,
                        a.data_type,
                        v.attribute_value
                    FROM eav_entities e
                    JOIN eav_values v
                        ON e.id = v.entity_id
                    JOIN eav_attributes a
                        ON v.attribute_id = a.id
                    WHERE e.record_id = %s
                      AND e.entity_type_id = (
                          SELECT id
                          FROM eav_entity_types
                          WHERE entity_name = %s
                      )
                    ORDER BY a.attribute_name
                    """,
                    (record_id, entity_name)
                )

                values = cursor.fetchall()

            return values

        finally:
            connection.close()

    @staticmethod
    def delete_attribute_value(entity_name, record_id, attribute_name):
        """Delete one dynamic attribute value from an LMS record."""

        EAVModel.validate_entity_name(entity_name)

        connection = get_db_connection()

        try:
            with connection.cursor(dictionary=True) as cursor:

                cursor.execute(
                    """
                    DELETE v
                    FROM eav_values v
                    JOIN eav_entities e
                        ON v.entity_id = e.id
                    JOIN eav_entity_types t
                        ON e.entity_type_id = t.id
                    JOIN eav_attributes a
                        ON v.attribute_id = a.id
                    WHERE t.entity_name = %s
                      AND e.record_id = %s
                      AND a.attribute_name = %s
                    """,
                    (entity_name, record_id, attribute_name)
                )

                deleted = cursor.rowcount > 0

            connection.commit()
            return deleted

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()