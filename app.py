from flask import Flask, render_template, request, redirect, url_for, session, flash
from datetime import datetime

app = Flask(__name__)
app.secret_key = "secretkey"

# ---------------- SAMPLE USERS ----------------
# username : password
users = {
    "admin": "1234",
    "user1": "pass123"
}

# ---------------- SAMPLE CARS ----------------
cars = [
    {"id": 1, "name": "Hyundai Creta", "price": 2000, "image": "creta.jpg"},
    {"id": 2, "name": "Toyota Innova", "price": 3000, "image": "innova.jpg"},
    {"id": 3, "name": "Honda City", "price": 2500, "image": "city.jpg"},
    {"id": 4, "name": "Mahindra Thar Roxx", "price": 3500, "image": "roxx.jpg"},
    {"id": 5, "name": "Mahindra xev 9e", "price": 4000, "image": "xev.jpg"},
]

# ---------------- BOOKINGS ----------------
bookings = []

# ---------------- HOME ----------------
@app.route('/')
def home():
    return redirect(url_for("login"))

# ---------------- LOGIN ----------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username in users and users[username] == password:
            session["user"] = username
            return redirect(url_for("index"))
        else:
            flash("Invalid username or password")

    return render_template("login.html")

# ---------------- INDEX ----------------
@app.route('/index')
def index():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("index.html", user=session["user"])

# ---------------- LOGOUT ----------------
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for("login"))

# ---------------- CARS ----------------
@app.route('/cars')
def cars_page():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("cars.html", cars=cars)

# ---------------- BOOK ----------------
@app.route('/book/<int:car_id>', methods=['GET', 'POST'])
def book(car_id):
    if "user" not in session:
        return redirect(url_for("login"))

    car = next((c for c in cars if c["id"] == car_id), None)

    if request.method == "POST":
        start = datetime.strptime(request.form["start_date"], "%Y-%m-%d")
        end = datetime.strptime(request.form["end_date"], "%Y-%m-%d")

        if end <= start:
            return "End date must be after start date"

        # Prevent double booking
        for b in bookings:
            if b["car_id"] == car_id and not (
                end < b["start"] or start > b["end"]
            ):
                return "Car already booked for selected dates!"

        days = (end - start).days
        total = days * car["price"]

        booking = {
            "id": len(bookings) + 1,
            "user": session["user"],
            "car_id": car_id,
            "car_name": car["name"],
            "start": start,
            "end": end,
            "total": total,
            "status": "Pending"
        }

        bookings.append(booking)

        return redirect(url_for("payment", booking_id=booking["id"]))

    return render_template("book.html", car=car)

# ---------------- PAYMENT ----------------
@app.route('/payment/<int:booking_id>')
def payment(booking_id):
    booking = next((b for b in bookings if b["id"] == booking_id), None)
    if not booking:
        return "Booking not found"

    car = next((c for c in cars if c["id"] == booking["car_id"]), None)

    return render_template("payment.html",
                           booking=booking,
                           car=car,
                           total=booking["total"])

# ---------------- PAYMENT SUCCESS ----------------
@app.route('/pay_success/<int:booking_id>')
def pay_success(booking_id):
    booking = next((b for b in bookings if b["id"] == booking_id), None)
    if booking:
        booking["status"] = "Confirmed"
    return redirect(url_for("success"))

# ---------------- SUCCESS ----------------
@app.route('/success')
def success():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("success.html")

# ---------------- CANCEL BOOKING ----------------
@app.route('/cancel_payment/<int:booking_id>')
def cancel_payment(booking_id):
    booking = next((b for b in bookings if b["id"] == booking_id), None)
    if booking:
        booking["status"] = "Cancelled"
    return redirect(url_for("cars_page"))

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)
