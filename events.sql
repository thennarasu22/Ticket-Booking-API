CREATE DATABASE ticket_booking;
USE ticket_booking;

CREATE TABLE events (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL
);

CREATE TABLE seats (
    id INT AUTO_INCREMENT PRIMARY KEY,
    event_id INT NOT NULL,
    seat_no VARCHAR(10) NOT NULL,
    is_booked BOOLEAN NOT NULL DEFAULT FALSE,
    UNIQUE (event_id, seat_no),
    FOREIGN KEY (event_id) REFERENCES events(id)
);

CREATE TABLE bookings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    seat_id INT NOT NULL UNIQUE,
    customer_name VARCHAR(100) NOT NULL,
    booked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (seat_id) REFERENCES seats(id)
);

INSERT INTO events (name)
VALUES ('Music Concert'), ('Arasu Tech Fest');

INSERT INTO seats (event_id, seat_no)
VALUES (1, 'A1'), (1, 'A2'), (1, 'A3');