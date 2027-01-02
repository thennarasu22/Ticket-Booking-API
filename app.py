import os
from datetime import datetime, timedelta, timezone

import jwt
import mysql.connector
from flask import Flask, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)

def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="ticket_app",
        password=os.environ["DB_PASSWORD"],
        database="ticket_booking"
    )

def run_select(query, values=()):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute(query, values)
    rows = cursor.fetchall()
    db.close()
    return rows

def get_user_id():
    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        return None
    try:
        payload = jwt.decode(header[7:], os.environ["SECRET_KEY"], algorithms=["HS256"])
    except jwt.InvalidTokenError:
        return None
    return int(payload["sub"])

@app.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True)
    if not data or not data.get("username") or not data.get("password"):
        return jsonify({"error": "Username and password are required"}), 400

    password_hash = generate_password_hash(data["password"])
    db = get_db()
    cursor = db.cursor()
    try:
        cursor.execute(
            "INSERT INTO users (username, password_hash) VALUES (%s, %s)",
            (data["username"], password_hash)
        )
        db.commit()
    except mysql.connector.IntegrityError:
        return jsonify({"error": "Username already taken"}), 409
    finally:
        db.close()
    return jsonify({"message": "User registered"}), 201

@app.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True)
    if not data or not data.get("username") or not data.get("password"):
        return jsonify({"error": "Username and password are required"}), 400

    rows = run_select("SELECT * FROM users WHERE username = %s", (data["username"],))
    if not rows or not check_password_hash(rows[0]["password_hash"], data["password"]):
        return jsonify({"error": "Invalid username or password"}), 401

    token = jwt.encode(
        {
            "sub": str(rows[0]["id"]),
            "exp": datetime.now(timezone.utc) + timedelta(hours=1)
        },
        os.environ["SECRET_KEY"],
        algorithm="HS256"
    )
    return jsonify({"token": token})

@app.route("/events")
def get_events():
    return jsonify(run_select("SELECT * FROM events"))

@app.route("/events/<int:event_id>")
def get_event(event_id):
    rows = run_select("SELECT * FROM events WHERE id = %s", (event_id,))
    if rows:
        return jsonify(rows[0])
    return jsonify({"error": "Event not found"}), 404

@app.route("/events", methods=["POST"])
def add_event():
    if get_user_id() is None:
        return jsonify({"error": "Login required"}), 401

    data = request.get_json(silent=True)
    name = data.get("name") if isinstance(data, dict) else None
    if not isinstance(name, str) or not name.strip() or len(name.strip()) > 100:
        return jsonify({"error": "Name is required (max 100 characters)"}), 400
    name = name.strip()

    db = get_db()
    cursor = db.cursor()
    cursor.execute("INSERT INTO events (name) VALUES (%s)", (name,))
    db.commit()
    new_id = cursor.lastrowid
    db.close()
    return jsonify({"id": new_id, "name": name}), 201

@app.route("/events/<int:event_id>/seats")
def get_seats(event_id):
    return jsonify(run_select("SELECT * FROM seats WHERE event_id = %s", (event_id,)))

@app.route("/seats/<int:seat_id>/book", methods=["POST"])
def book_seat(seat_id):
    user_id = get_user_id()
    if user_id is None:
        return jsonify({"error": "Login required"}), 401

    data = request.get_json(silent=True)
    if not data or not data.get("name"):
        return jsonify({"error": "Name is required"}), 400

    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "UPDATE seats SET is_booked = TRUE WHERE id = %s AND is_booked = FALSE",
        (seat_id,)
    )
    if cursor.rowcount == 0:
        db.close()
        return jsonify({"error": "Seat not available"}), 409

    cursor.execute(
        "INSERT INTO bookings (seat_id, customer_name, user_id) VALUES (%s, %s, %s)",
        (seat_id, data["name"], user_id)
    )
    db.commit()
    db.close()
    return jsonify({"message": "Seat booked"})

@app.route("/seats/<int:seat_id>/book", methods=["DELETE"])
def cancel_booking(seat_id):
    user_id = get_user_id()
    if user_id is None:
        return jsonify({"error": "Login required"}), 401

    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "DELETE FROM bookings WHERE seat_id = %s AND user_id = %s",
        (seat_id, user_id)
    )
    if cursor.rowcount == 0:
        db.close()
        return jsonify({"error": "Booking not found"}), 404

    cursor.execute("UPDATE seats SET is_booked = FALSE WHERE id = %s", (seat_id,))
    db.commit()
    db.close()
    return jsonify({"message": "Booking cancelled"})

if __name__ == "__main__":
    app.run(debug=True)