# Ticket Booking API

REST API built with Flask and MySQL that prevents double booking of seats.

## Features
- List, view and add events
- View seats of an event
- Book a seat (a booked seat cannot be booked again)
- Concurrency test with 50 simultaneous requests
- Save booking details (customer name and time) in one transaction

## Endpoints
| Method | URL | Purpose |
|---|---|---|
| GET | /events | List events |
| GET | /events/<id> | View one event |
| POST | /events | Add an event |
| GET | /events/<id>/seats | List seats |
| POST | /seats/<id>/book | Book a seat (body: {"name": "Arasu"}) |

## How double booking is prevented
The seat is updated only if it is still free:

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
python app.py
```
4. In a second terminal, run `python test_booking.py`.

## Author
Thennarasu R
