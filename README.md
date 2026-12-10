# University Management System (LMS)

## 1. Project Overview

The University Management System (LMS) is a web-based application designed to manage different university services through a modular system.

The project is developed using Agile Scrum methodology and is divided into four development sprints.

## 2. Team Members

- Habiba Ibrahim
- Maryam Saadeldin
- Zeyad Magdy

## 3. Technologies Used

- **Backend:** Python Flask
- **Database:** MySQL
- **Frontend:** HTML, CSS, JavaScript
- **Database Connector:** mysql.connector
- **Version Control:** Git and GitHub

## 4. Project Modules

The system is organized into the following modules:

- Authentication
- Admin
- Student
- Facilities
- Curriculum
- Staff
- Community

Each module is responsible for specific university management functionality.

## 5. Project Structure

```text
Lms/
├── models/
├── modules/
│   ├── admin/
│   ├── authentication/
│   ├── community/
│   ├── curriculum/
│   ├── facilities/
│   ├── staff/
│   └── student/
├── sql/
│   ├── database_schema.sql
│   ├── courses.sql
│   ├── facilities_sample_data.sql
│   └── legacy/
├── docs/
│   └── database_architecture.md
├── static/
├── templates/
├── tests/
├── app.py
├── database.py
├── requirements.txt
├── .env.example
└── .gitignore
```

## 6. Installation and Setup

### 6.1 Clone the Repository

```bash
git clone https://github.com/Maryamsaaddd/Lms.git
cd Lms
```

### 6.2 Create a Virtual Environment

```bash
python3 -m venv venv
```

Activate the virtual environment:

**macOS / Linux:**

```bash
source venv/bin/activate
```

**Windows:**

```bash
venv\Scripts\activate
```

### 6.3 Install Dependencies

```bash
pip install -r requirements.txt
```

### 6.4 Create the MySQL Database and User

Open MySQL using an administrator account:

```bash
mysql -u root -p
```

Execute the following SQL commands:

```sql
CREATE DATABASE IF NOT EXISTS university_management
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

CREATE USER IF NOT EXISTS 'lms_app'@'localhost'
IDENTIFIED BY 'YOUR_OWN_STRONG_PASSWORD';

GRANT SELECT, INSERT, UPDATE, DELETE
ON university_management.*
TO 'lms_app'@'localhost';
```

Replace `YOUR_OWN_STRONG_PASSWORD` with your own strong password.

### 6.5 Configure Environment Variables

Create a `.env` file in the project root directory.

Add the following configuration:

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=lms_app
DB_PASSWORD=YOUR_OWN_STRONG_PASSWORD
DB_NAME=university_management
SECRET_KEY=YOUR_GENERATED_SECRET_KEY
```

Generate a secret key using:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Keep your `.env` file private. Never upload it to GitHub.

## 7. Initialize the Database Schema

The central database schema is maintained in:

`sql/database_schema.sql`

This is the authoritative schema file for the University Management System.

It defines the core database tables:

- `users`
- `classrooms`
- `classroom_bookings`
- `courses`
- `enrollments`
- `staff_members`
- `staff_courses`
- `community_messages`
- `announcements`

To initialize the database, execute:

```bash
mysql -u root -p -D university_management -e "source sql/database_schema.sql"
```

For an existing database, run this command again to add the `community_messages` and `announcements` tables.

**Important:**

- The schema uses `CREATE TABLE IF NOT EXISTS`.
- Running this command creates tables that do not already exist.
- It does not modify existing table definitions.
- Previous and deprecated schema files are preserved in `sql/legacy/` and should not be used to initialize the database.

For further details about the database structure and relationships, refer to:

`docs/database_architecture.md`

## 8. Insert Sample Data (Optional)

Sample data is maintained separately from the central database schema.

### 8.1 Insert Sample Courses

```bash
mysql -u root -p -D university_management < sql/courses.sql
```

### 8.2 Insert Sample Classrooms

```bash
mysql -u root -p -D university_management < sql/facilities_sample_data.sql
```

These scripts provide sample records for development and testing.

## 9. Run the Application

From the project root directory, execute:

```bash
python app.py
```

Open the application in your browser:

`http://127.0.0.1:5000`

## 10. Testing

Run the automated tests using:

```bash
python -m unittest discover -s tests -v
```

The tests use an in-memory database for the classroom flows.

## 11. Database Architecture

The application uses a centralized MySQL database.

Database connections are managed through `database.py` using the reusable `get_db_connection()` function.

The database architecture follows these principles:

- Centralized database configuration.
- Reusable database connection functionality.
- Primary and foreign keys for data integrity.
- Unique constraints to prevent duplicate records.
- Modular organization of application functionality.
- Separation of database schema and sample data.
- Extensibility for future modules and requirements.

The database architecture is documented in `docs/database_architecture.md`.

## 12. Development Methodology

The project follows Agile Scrum methodology with four sprints.

Each sprint focuses on developing and integrating specific system modules.

The team uses Git and GitHub for version control and collaboration.

## 13. Future Enhancements

Future development includes extending the database architecture to support dynamic attributes using the Entity-Attribute-Value (EAV) model.

This extension is planned under LMS-21 and will complement the existing relational database structure.
