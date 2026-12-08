INSERT INTO courses (course_code, course_name, description)
VALUES
('CSE101', 'Introduction to Programming', 'Learn the fundamentals of programming.'),
('CSE201', 'Data Structures', 'Study data structures and basic algorithms.'),
('CSE301', 'Database Systems', 'Learn database design and SQL.'),
('CSE302', 'Computer Networks', 'Understand computer networks and communication protocols.'),
('CSE401', 'Artificial Intelligence', 'Explore fundamental artificial intelligence concepts.')
ON DUPLICATE KEY UPDATE
course_name = VALUES(course_name),
description = VALUES(description);