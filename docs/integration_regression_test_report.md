cat > docs/integration_regression_test_report.md <<'EOF'
# Integration and Regression Testing Report

**Project:** University Management System (LMS)  
**Task:** LMS-22 – Integration and Regression Testing  
**Testing Type:** Automated Testing and Manual Integration Testing

---

## 1. Objective

The objective of this testing phase is to verify that the implemented modules work correctly, validate their main functionalities, and ensure that recent changes have not affected previously implemented features.

## 2. Automated Testing

Automated tests were executed using pytest.

**Command used:**

    python -m pytest -v

### Test Results

| Module | Number of Tests | Passed |
|---|---:|---:|
| Community | 8 | 8 |
| EAV | 29 | 29 |
| Facilities | 3 | 3 |
| Staff | 1 | 1 |
| **Total** | **41** | **41** |

**Final Result: 41 passed, 0 failed.**

### Community Tests

The tests covered:

- Viewing community messages.
- Posting community messages.
- Rejecting empty messages.
- Requiring login to access community messages.
- Restricting community messages to students.
- Viewing university announcements.
- Requiring login to view announcements.
- Restricting announcement creation to administrators.
- Rejecting empty announcements.

### EAV Tests

The tests covered:

- Attribute creation and deletion.
- Setting and retrieving attribute values.
- Updating existing attribute values.
- Duplicate attribute validation.
- Entity registration.
- Data type validation.
- Supported entity validation.
- Database validation and error handling.

### Facilities Tests

The tests covered:

- Viewing classrooms and room details.
- Login requirements.
- Classroom booking.
- Booking request and date validation.

### Staff Tests

The tests covered:

- Adding staff members.
- Preventing duplicate staff registration using the same email.

## 3. Manual Integration Testing

The application was tested manually through the browser using the running Flask application.

### Authentication and Student Dashboard

The following checks were performed:

- Logging out of the administrator session.
- Logging in using a student account.
- Accessing the student dashboard successfully.

### Curriculum Integration Testing

The following scenarios were manually tested:

| Test Scenario | Expected Result | Status |
|---|---|---|
| View course catalog | Available courses are displayed | PASSED |
| View enrolled courses | Enrolled courses are displayed | PASSED |
| Enroll in a course | Student is enrolled successfully | PASSED |
| Unenroll from a course | Student is removed from the course | PASSED |
| Verify enrollment in database | Enrollment is stored correctly | PASSED |

The course catalog displayed five courses. The student successfully enrolled in and unenrolled from a course.

### Community and Announcements

The University Announcements page was opened successfully and displayed its empty state when no announcements were available.

### Database Integration

Database operations were checked using MySQL.

The following were verified:

- Course records are available in the database.
- Student and administrator accounts are stored in the users table.
- Course enrollment records are stored in the enrollments table.
- Enrollment information can be retrieved by joining the users, courses, and enrollments tables.

## 4. Regression Testing

The complete automated test suite was executed after adding the Community tests.

All 41 tests passed successfully.

This confirms that the tested Community, EAV, Facilities, and Staff functionality continued to pass after the latest changes.

No automated regression failures were detected.

## 5. Testing Coverage and Limitations

Automated tests were available for the Community, EAV, Facilities, and Staff modules.

Curriculum functionality was checked manually through the browser and database.

Authentication, Student, and Admin modules did not have separate automated test files in this testing phase.

## 6. Testing Summary

| Testing Activity | Result |
|---|---|
| Community automated tests | PASSED |
| EAV automated tests | PASSED |
| Facilities automated tests | PASSED |
| Staff automated tests | PASSED |
| Complete automated test suite | PASSED |
| Student login and dashboard checks | SUCCESSFUL |
| Curriculum integration testing | PASSED |
| Database integration checks | SUCCESSFUL |
| Announcements page check | SUCCESSFUL |

## 7. Conclusion

The integration and regression testing phase was completed successfully.

A total of 41 automated tests were executed, and all 41 passed without failures.

Manual browser testing and database checks were also performed for the documented workflows.

The completed tests did not reveal any failures. The testing coverage and limitations are documented above.
EOF