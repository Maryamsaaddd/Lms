# LMS – University Management System

A University Management System developed as part of our Agile Software Engineering university project.

## Modules

- Facilities
- Curriculum
- Staff
- Community

## Development Methodology

Agile Scrum with four development sprints.

## Team Members

- Habiba Ibrahim
- Maryam Saadeldin
- Zeyad Magdy

## Technology Stack

- Python
- Flask
- MySQL
- HTML
- CSS
- JavaScript

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Maryamsaaddd/Lms.git
cd Lms
```

### 2. Create and Activate a Virtual Environment

```bash
python -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Create the MySQL Database

Open MySQL using an administrator account and execute:

```sql
CREATE DATABASE IF NOT EXISTS university_management
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;
```

### 5. Create a Dedicated Database User

Execute:

```sql
CREATE USER IF NOT EXISTS 'lms_app'@'localhost'
IDENTIFIED BY 'YOUR_OWN_STRONG_PASSWORD';

GRANT SELECT, INSERT, UPDATE, DELETE
ON university_management.*
TO 'lms_app'@'localhost';
```

Replace `YOUR_OWN_STRONG_PASSWORD` with your own strong password.

### 6. Configure Environment Variables

Create a `.env` file in the project root directory using `.env.example` as a template.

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

### 7. Initialize the Database Schema

From the project root directory, execute:

```bash
mysql -u root -p -D university_management < sql/database_schema.sql
```

This creates the database tables required by the current Authentication and Facilities modules:

- `users`
- `classrooms`
- `classroom_bookings`

### 8. Insert Sample Classroom Data (Optional)

To populate the classrooms table for testing:

```bash
mysql -u root -p -D university_management < sql/facilities_sample_data.sql
```

### 9. Run the Application

```bash
python app.py
```

Open the application in your browser:

http://127.0.0.1:5000

## Classroom Viewing and Booking

After logging in, users can:

1. View available classrooms.
2. Check classroom locations and capacities.
3. Select a classroom.
4. Choose a booking date and time.
5. Submit a booking.
6. View their bookings.

Each booking is associated with a classroom and an authenticated user through foreign keys.

A classroom can have only one booking for a given start time.

## Testing

Run the automated tests using:

```bash
python -m unittest discover -s tests -v
```

The tests use an in-memory database for the classroom flows.
