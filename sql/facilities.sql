CREATE TABLE IF NOT EXISTS classrooms (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    location VARCHAR(150) NOT NULL,
    capacity INT UNSIGNED NOT NULL CHECK (capacity > 0),
    UNIQUE KEY uq_classroom_name_location (name, location)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS classroom_bookings (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    classroom_id INT UNSIGNED NOT NULL,
    user_id INT NOT NULL,
    starts_at DATETIME NOT NULL,
    UNIQUE KEY uq_classroom_start (classroom_id, starts_at),
    CONSTRAINT fk_booking_classroom FOREIGN KEY (classroom_id) REFERENCES classrooms (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
