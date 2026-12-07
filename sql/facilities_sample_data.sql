INSERT INTO classrooms (name, location, capacity) VALUES
    ('Room A101', 'Building A, Floor 1', 30),
    ('Room A204', 'Building A, Floor 2', 45),
    ('Room B105', 'Building B, Floor 1', 24)
ON DUPLICATE KEY UPDATE id = id;
