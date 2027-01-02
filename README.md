# Ticket Booking API

REST API built with Flask and MySQL with JWT login that prevents double booking of seats.

## Features
- User registration and login (hashed passwords, JWT)
- List, view and add events (login required to add)
- View seats of an event
- Book a seat (login required)
- Cancel your own booking
- Save booking details in one transaction
- Concurrency test with 50 simultaneous requests

## Endpoints
| Method | URL | Purpose |
|---|---|---|
| POST | /register | Create a user |
| POST | /login | Get a token |
| GET | /events | List events |
| GET | /events/<id> | View one event |
| POST | /events | Add an event (token required) |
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
