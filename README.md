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


To try the classroom flows before login and MySQL are set up, run the tests from the project folder with `python -m unittest discover -s tests -v`. The tests create a signed-in session and an in-memory database inside the test process.
