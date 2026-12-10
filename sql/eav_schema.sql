-- ============================================================
-- University Management System
-- Entity-Attribute-Value (EAV) Schema
-- ============================================================
--
-- Purpose:
-- Store additional dynamic attributes for existing LMS records
-- without modifying the main relational database schema.
--
-- Existing entities supported:
--   users
--   classrooms
--   courses
--   staff_members
--
-- IMPORTANT:
-- eav_entities.record_id refers to the ID of a record in its
-- corresponding existing table.
-- The application must validate that the referenced record exists.
-- ============================================================


-- ============================================================
-- 1. EAV ENTITY TYPES
-- Defines the types of existing LMS records that support
-- dynamic attributes.
-- ============================================================

CREATE TABLE IF NOT EXISTS eav_entity_types (
    id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    entity_name VARCHAR(50) NOT NULL UNIQUE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


-- ============================================================
-- 2. EAV ENTITIES
-- Registers individual records from existing LMS tables.
-- record_id stores the ID from the corresponding main table.
-- ============================================================

CREATE TABLE IF NOT EXISTS eav_entities (
    id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    entity_type_id INT NOT NULL,
    record_id INT NOT NULL,

    UNIQUE KEY uq_eav_entity_record (entity_type_id, record_id),
    UNIQUE KEY uq_eav_entity_id_type (id, entity_type_id),

    CONSTRAINT fk_eav_entity_type
        FOREIGN KEY (entity_type_id)
        REFERENCES eav_entity_types(id)
        ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


-- ============================================================
-- 3. EAV ATTRIBUTES
-- Defines the dynamic attributes available for each entity type.
--
-- data_type specifies the expected value type.
-- The application validates values according to this type.
-- ============================================================

CREATE TABLE IF NOT EXISTS eav_attributes (
    id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    entity_type_id INT NOT NULL,
    attribute_name VARCHAR(100) NOT NULL,
    data_type VARCHAR(20) NOT NULL,
    description VARCHAR(255),

    UNIQUE KEY uq_eav_attribute_name (
        entity_type_id,
        attribute_name
    ),

    UNIQUE KEY uq_eav_attribute_id_type (
        id,
        entity_type_id
    ),

    CONSTRAINT chk_eav_attribute_data_type
        CHECK (
            data_type IN (
                'text',
                'number',
                'decimal',
                'date',
                'boolean'
            )
        ),

    CONSTRAINT fk_eav_attribute_type
        FOREIGN KEY (entity_type_id)
        REFERENCES eav_entity_types(id)
        ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


-- ============================================================
-- 4. EAV VALUES
-- Stores the actual dynamic attribute values assigned
-- to individual existing LMS records.
--
-- Values are stored as text.
-- The application validates and converts values according
-- to the corresponding attribute data_type.
-- ============================================================

CREATE TABLE IF NOT EXISTS eav_values (
    id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    entity_id BIGINT NOT NULL,
    attribute_id INT NOT NULL,
    entity_type_id INT NOT NULL,
    attribute_value TEXT NOT NULL,

    UNIQUE KEY uq_eav_entity_attribute (
        entity_id,
        attribute_id
    ),

    KEY idx_eav_attribute_id (attribute_id),

    CONSTRAINT fk_eav_value_entity
        FOREIGN KEY (entity_id, entity_type_id)
        REFERENCES eav_entities(id, entity_type_id)
        ON DELETE CASCADE,

    CONSTRAINT fk_eav_value_attribute
        FOREIGN KEY (attribute_id, entity_type_id)
        REFERENCES eav_attributes(id, entity_type_id)
        ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


-- ============================================================
-- 5. INITIAL ENTITY TYPES
-- Registers the existing LMS tables that can support
-- dynamic attributes.
-- ============================================================

INSERT IGNORE INTO eav_entity_types (entity_name)
VALUES
    ('users'),
    ('classrooms'),
    ('courses'),
    ('staff_members');


-- ============================================================
-- END OF EAV SCHEMA
-- ============================================================