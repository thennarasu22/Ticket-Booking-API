import os
import mysql.connector
from flask import Flask, jsonify, request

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
    data = request.get_json()
    db = get_db()
    cursor = db.cursor()
    cursor.execute("INSERT INTO events (name) VALUES (%s)", (data["name"],))
    db.commit()
    new_id = cursor.lastrowid
    db.close()
    return jsonify({"id": new_id, "name": data["name"]}), 201

@app.route("/events/<int:event_id>/seats")
def get_seats(event_id):
    return jsonify(run_select("SELECT * FROM seats WHERE event_id = %s", (event_id,)))

@app.route("/seats/<int:seat_id>/book", methods=["POST"])
def book_seat(seat_id):
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "UPDATE seats SET is_booked = TRUE WHERE id = %s AND is_booked = FALSE",
        (seat_id,)
    )
    db.commit()
    booked = cursor.rowcount
    db.close()
    if booked == 1:
        return jsonify({"message": "Seat booked"})
    return jsonify({"error": "Seat not available"}), 409

if __name__ == "__main__":
    app.run(debug=True)