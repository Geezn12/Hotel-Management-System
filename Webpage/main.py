from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector

app = Flask(__name__)
CORS(app)

# DB Connection
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="hotel"
    )

# -------- ROOMS --------
@app.route("/api/rooms", methods=["GET", "POST"])
def rooms():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    if request.method == "POST":
        data = request.json
        cursor.execute("INSERT INTO rooms (room_number, room_type, price) VALUES (%s, %s, %s)",
                       (data["room_number"], data["room_type"], data["price"]))
        conn.commit()
        return jsonify({"message": "Room added"})
    else:
        cursor.execute("SELECT * FROM rooms")
        return jsonify(cursor.fetchall())

# -------- CUSTOMERS --------
@app.route("/api/customers", methods=["GET", "POST"])
def customers():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    if request.method == "POST":
        data = request.json
        cursor.execute("INSERT INTO customers (name, email, phone) VALUES (%s, %s, %s)",
                       (data["name"], data["email"], data["phone"]))
        conn.commit()
        return jsonify({"message": "Customer added"})
    else:
        cursor.execute("SELECT * FROM customers")
        return jsonify(cursor.fetchall())

# -------- BOOKINGS --------
@app.route("/api/bookings", methods=["GET", "POST"])
def bookings():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    if request.method == "POST":
        data = request.json
        cursor.execute("INSERT INTO bookings (customer_id, room_id, check_in, check_out) VALUES (%s, %s, %s, %s)",
                       (data["customer_id"], data["room_id"], data["check_in"], data["check_out"]))
        conn.commit()
        return jsonify({"message": "Booking created"})
    else:
        cursor.execute("SELECT * FROM bookings")
        return jsonify(cursor.fetchall())

# -------- BILLS --------
@app.route("/api/bills", methods=["GET", "POST"])
def bills():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    if request.method == "POST":
        data = request.json
        # Simple bill calculation: price * days
        cursor.execute("SELECT b.id, r.price, DATEDIFF(b.check_out, b.check_in) as days "
                       "FROM bookings b JOIN rooms r ON b.room_id = r.id WHERE b.id = %s", (data["booking_id"],))
        result = cursor.fetchone()
        if not result:
            return jsonify({"error": "Booking not found"}), 404
        amount = result["price"] * result["days"]
        cursor.execute("INSERT INTO bills (booking_id, amount) VALUES (%s, %s)",
                       (data["booking_id"], amount))
        conn.commit()
        return jsonify({"message": "Bill generated"})
    else:
        cursor.execute("SELECT * FROM bills")
        return jsonify(cursor.fetchall())

# -------- REPORTS --------
@app.route("/api/reports", methods=["GET"])
def reports():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT COUNT(*) as total_customers FROM customers")
    total_customers = cursor.fetchone()["total_customers"]
    cursor.execute("SELECT COUNT(*) as total_bookings FROM bookings")
    total_bookings = cursor.fetchone()["total_bookings"]
    cursor.execute("SELECT SUM(amount) as total_revenue FROM bills")
    total_revenue = cursor.fetchone()["total_revenue"] or 0
    return jsonify({
        "total_customers": total_customers,
        "total_bookings": total_bookings,
        "total_revenue": total_revenue
    })

if __name__ == "__main__":
    app.run(debug=True)
