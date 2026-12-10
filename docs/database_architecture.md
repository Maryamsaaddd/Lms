# University Management System – Database Architecture

## 1. Introduction

This document describes the database architecture of the University Management System (LMS).

The system uses a centralized relational database built with MySQL. The architecture is designed to support multiple application modules while maintaining data consistency, minimizing duplication, and allowing future extensions.

## 2. Database Overview

- Database Management System: MySQL
- Database Name: university_management
- Database Engine: InnoDB
- Character Set: utf8mb4
- Application Framework: Python Flask
- Database Connector: mysql.connector

The application uses one shared database that can be accessed by the Flask modules requiring persistent data storage.

## 3. Existing Database Tables

The current database contains six main tables.

| Table | Description |
|---|---|
| users | Stores user accounts, credentials, and roles. |
| classrooms | Stores classroom information, locations, and capacities. |
| classroom_bookings | Stores classroom booking records. |
| courses | Stores course codes, names, and descriptions. |
| enrollments | Connects students with the courses they enroll in. |
| staff_members | Stores university staff information. |

### 3.1 Users

Stores the system's user accounts.

Main attributes:
- id (Primary Key)
- full_name
- email (Unique)
- password_hash
- role
- created_at

### 3.2 Classrooms

Stores university classroom information.

Main attributes:
- id (Primary Key)
- name
- location
- capacity

The combination of classroom name and location must be unique. Capacity must be greater than zero.

### 3.3 Classroom Bookings

Stores classroom reservations.

Main attributes:
- id (Primary Key)
- classroom_id (Foreign Key)
- user_id (Foreign Key)
- starts_at

A booking belongs to an existing classroom and an existing user.

A unique constraint on classroom_id and starts_at prevents duplicate bookings for the same classroom and starting time.

### 3.4 Courses

Stores the courses offered by the university.

Main attributes:
- id (Primary Key)
- course_code (Unique)
- course_name
- description

### 3.5 Enrollments

Stores student course enrollment records.

Main attributes:
- id (Primary Key)
- student_id (Foreign Key)
- course_id (Foreign Key)
- enrolled_at

A unique constraint on student_id and course_id prevents duplicate enrollments for the same student and course.

Both foreign keys use ON DELETE CASCADE to automatically remove related enrollment records when their referenced student or course is deleted.

### 3.6 Staff Members

Stores university staff information.

Main attributes:
- id (Primary Key)
- full_name
- email (Unique)
- department
- job_title
- created_at

## 4. Database Relationships

The database uses primary keys and foreign keys to maintain referential integrity.

| Child Table | Foreign Key | Referenced Table | Referenced Column |
|---|---|---|---|
| classroom_bookings | classroom_id | classrooms | id |
| classroom_bookings | user_id | users | id |
| enrollments | student_id | users | id |
| enrollments | course_id | courses | id |

These relationships ensure that bookings and enrollments reference existing records.

## 5. Application Database Architecture

The Flask application follows a modular structure.

Existing modules include:

- Authentication
- Admin
- Student
- Facilities
- Curriculum
- Staff
- Community

The application uses a centralized database connection function so modules requiring database access can connect to the same MySQL database.

### 5.1 Centralized Database Connection

The application uses database.py to manage database connections.

The get_db_connection() function:

- Loads database configuration from environment variables.
- Connects to the MySQL database.
- Returns a database connection for application modules.

Modules that require database access import and reuse this function instead of creating separate database configurations.

### 5.2 Database Configuration

Database credentials are stored in the .env file.

Configuration includes:

- DB_HOST
- DB_USER
- DB_PASSWORD
- DB_NAME
- DB_PORT

Sensitive credentials must not be committed to the Git repository.

## 6. Modular Database Organization

The database is shared across application modules, while each module manages its own functionality.

| Application Module | Related Database Tables |
|---|---|
| Authentication | users |
| Facilities | classrooms, classroom_bookings |
| Curriculum | courses, enrollments |
| Staff | staff_members |
| Admin | Potential access to shared system data |
| Student | Potential access to users and enrollments |
| Community | Future module data |

The table associations for Admin, Student, and Community represent potential or planned functionality rather than confirmed current database implementations.

Modules should reuse existing tables whenever appropriate rather than creating duplicate records for information already stored in the database.

## 7. Extensibility and Future Development

The database architecture should support future system requirements without unnecessarily changing existing tables.

The following principles guide future database development:

1. Use a shared database for all application modules.
2. Use primary keys to uniquely identify records.
3. Use foreign keys to establish relationships between related tables.
4. Apply unique constraints where duplicate records must be prevented.
5. Maintain consistent naming conventions.
6. Store database credentials securely using environment variables.
7. Add new tables when new modules introduce independent entities.
8. Reuse existing entities and relationships instead of duplicating data.
9. Keep database changes compatible with existing application modules.

### 7.1 Entity-Attribute-Value Extension

The system will introduce an Entity-Attribute-Value (EAV) model as a future extension.

The EAV model will allow additional attributes to be associated with existing entities without requiring a new database column for every additional attribute.

A typical EAV structure consists of:

- Entity: Identifies the record that receives additional attributes.
- Attribute: Defines the name or type of the additional property.
- Value: Stores the value assigned to that property for a particular entity.

This approach can provide flexibility when different records require different sets of optional attributes.

The EAV extension will be implemented separately under LMS-21.

The existing relational tables will remain the foundation of the database.

## 8. Database Initialization

The central database schema is maintained in:

sql/database_schema.sql

It defines the six existing database tables.

To initialize the schema, execute:

mysql -u root -p -D university_management < sql/database_schema.sql

The schema uses CREATE TABLE IF NOT EXISTS, which creates tables that do not already exist but does not modify the definitions of existing tables.

Sample data is maintained separately:

- sql/courses.sql
- sql/facilities_sample_data.sql

These files insert sample records for development and testing.

## 9. Conclusion

The University Management System uses a centralized MySQL database and a modular Flask application architecture.

The existing relational structure provides the foundation for authentication, facilities, curriculum, and staff management.

The architecture supports future modules through reusable database connections, consistent relationships, and extensible data structures, including the EAV model planned for LMS-21.