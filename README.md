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
## Installation and Setup

1. Clone the repository.
2. Create a virtual environment:
   python -m venv venv
3. Activate the virtual environment:
   source venv/bin/activate
4. Install dependencies:
   pip install -r requirements.txt
5. Create a `.env` file using `.env.example`.
6. Run the application:
   python app.py

## Classroom viewing and booking

1. Create the MySQL database named in `.env` (`university_management` in the example).
2. Run `sql/facilities.sql` in that database. To populate the classroom list for a demo, also run `sql/facilities_sample_data.sql`.
3. Set `SECRET_KEY` in `.env`. You can generate a value with `python -c "import secrets; print(secrets.token_hex(32))"`.
4. Start Flask and open `/classrooms` after logging in. Select a classroom and submit a date and time to see the booking confirmation.

The facilities routes use the authenticated user's numeric ID in Flask's `session["user_id"]`. LMS-03 needs to set it on login and clear the session on logout. The booking table stores that ID so users can view their own confirmations. Add the foreign key to the user table when the authentication schema is integrated.

Booking times use the server's local time. A classroom can have one booking for a given start time.

To try the classroom flows before login and MySQL are set up, run the tests from the project folder with `python -m unittest discover -s tests -v`. The tests create a signed-in session and an in-memory database inside the test process.
