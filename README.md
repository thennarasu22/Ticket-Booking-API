# Ticket Booking API

REST API built with Flask and MySQL with JWT login that prevents double booking of seats.

## Features
- User registration and login (hashed passwords, JWT)
- List, view and add events
- View seats of an event
- Book a seat (login required)
- Save booking details in one transaction
- Concurrency test with 50 simultaneous requests
- Cancel your own booking

## Endpoints
| Method | URL | Purpose |
|---|---|---|
| POST | /register | Create a user |
| POST | /login | Get a token |
| GET | /events | List events |
| GET | /events/<id> | View one event |
| POST | /events | Add an event |
| GET | /events/<id>/seats | List seats |
| POST | /seats/<id>/book | Book a seat (token required, body: {"name": "Arasu"}) |
| DELETE | /seats/<id>/book | Cancel your booking (token required) |

## How double booking is prevented
`UPDATE seats SET is_booked = TRUE WHERE id = %s AND is_booked = FALSE`

MySQL locks the row during the update, so only one request succeeds. Others get `409`.

## Test result
50 concurrent requests for one seat: 1 booked, 49 rejected.

## Setup (Windows PowerShell)
1. Run `events.sql` in MySQL.
2. Create a database user:
```sql
CREATE USER 'ticket_app'@'localhost' IDENTIFIED BY 'your_password';
GRANT SELECT, INSERT, UPDATE, DELETE ON ticket_booking.* TO 'ticket_app'@'localhost';
```
3. Install and run:
```
py -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:DB_PASSWORD="your_password"
$env:SECRET_KEY="a-long-random-secret-of-at-least-32-characters"
python app.py
```
4. In a second terminal, register the test user and run the test:
```
Invoke-RestMethod -Uri http://127.0.0.1:5000/register -Method Post -ContentType "application/json" -Body '{"username": "arasu", "password": "test1234"}'
python test_booking.py
```

## Author
Thennarasu R
