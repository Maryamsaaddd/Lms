-- ============================================================
-- University Management System
-- Central Database Schema
-- Database: university_management
-- ============================================================
--
-- This file defines the core relational tables.
-- It is the authoritative schema for the application.
--
-- Sample data is maintained separately:
--   - sql/courses.sql
--   - sql/facilities_sample_data.sql
--
-- Previous schema definitions are preserved in:
--   - sql/legacy/
--
-- NOTE:
-- CREATE TABLE IF NOT EXISTS does not modify existing tables.
-- ============================================================


-- ============================================================
-- 1. USERS
-- Stores user accounts, credentials, and roles.
-- ============================================================

CREATE TABLE IF NOT EXISTS users (
    id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(30) NOT NULL DEFAULT 'student',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


-- ============================================================
-- 2. CLASSROOMS
-- Stores classroom information and capacity.
-- ============================================================

CREATE TABLE IF NOT EXISTS classrooms (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    location VARCHAR(150) NOT NULL,
    capacity INT UNSIGNED NOT NULL CHECK (capacity > 0),
    UNIQUE KEY uq_classroom_name_location (name, location)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


-- ============================================================
-- 3. CLASSROOM BOOKINGS
-- Connects users with classroom reservations.
-- ============================================================

CREATE TABLE IF NOT EXISTS classroom_bookings (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    classroom_id INT UNSIGNED NOT NULL,
    user_id INT NOT NULL,
    starts_at DATETIME NOT NULL,

    UNIQUE KEY uq_classroom_start (classroom_id, starts_at),

    CONSTRAINT fk_booking_classroom
        FOREIGN KEY (classroom_id)
        REFERENCES classrooms(id),

    CONSTRAINT fk_booking_user
        FOREIGN KEY (user_id)
        REFERENCES users(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


-- ============================================================
-- 4. COURSES
-- Stores university course information.
-- ============================================================

CREATE TABLE IF NOT EXISTS courses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    course_code VARCHAR(20) NOT NULL UNIQUE,
    course_name VARCHAR(100) NOT NULL,
    description TEXT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


-- ============================================================
-- 5. ENROLLMENTS
-- Connects students with their enrolled courses.
-- ============================================================

CREATE TABLE IF NOT EXISTS enrollments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    course_id INT NOT NULL,
    enrolled_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    UNIQUE KEY uq_student_course (student_id, course_id),

    CONSTRAINT fk_enrollment_student
        FOREIGN KEY (student_id)
        REFERENCES users(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_enrollment_course
        FOREIGN KEY (course_id)
        REFERENCES courses(id)
        ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


-- ============================================================
-- 6. STAFF MEMBERS
-- Stores university staff information.
-- ============================================================

CREATE TABLE IF NOT EXISTS staff_members (
    id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    department VARCHAR(100) NOT NULL,
    job_title VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS staff_courses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    staff_id INT NOT NULL,
    course_id INT NOT NULL,

    UNIQUE KEY uq_staff_course (staff_id, course_id),

    CONSTRAINT fk_staff_course_staff
        FOREIGN KEY (staff_id)
        REFERENCES staff_members(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_staff_course_course
        FOREIGN KEY (course_id)
        REFERENCES courses(id)
        ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

<<<<<<< HEAD
CREATE TABLE IF NOT EXISTS announcements (
    id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    content TEXT NOT NULL,
    created_by INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_announcement_creator
        FOREIGN KEY (created_by)
        REFERENCES users(id)
        ON DELETE CASCADE
=======
>>>>>>> d15efec11df94759b704d59ada7939247cbf9369

-- ============================================================
-- 7. COMMUNITY MESSAGES
-- Stores messages shared with the student community.
-- ============================================================

CREATE TABLE IF NOT EXISTS community_messages (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    author_id INT NOT NULL,
    body TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    KEY idx_community_messages_created (created_at, id),
    CONSTRAINT fk_community_message_author
        FOREIGN KEY (author_id)
        REFERENCES users(id)
<<<<<<< HEAD
=======
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


-- ============================================================
-- 8. ANNOUNCEMENTS
-- Stores university notices published by administrators.
-- ============================================================

CREATE TABLE IF NOT EXISTS announcements (
    id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    content TEXT NOT NULL,
    created_by INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_announcement_creator
        FOREIGN KEY (created_by)
        REFERENCES users(id)
        ON DELETE CASCADE
>>>>>>> d15efec11df94759b704d59ada7939247cbf9369
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
