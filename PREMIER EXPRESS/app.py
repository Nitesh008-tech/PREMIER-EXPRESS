from flask import Flask, render_template, request
import razorpay
import uuid

app = Flask(__name__)

# Razorpay TEST MODE keys
# Replace these with your own TEST API keys
RAZORPAY_KEY_ID = "rzp_test_TGmPyIFFUKJ3qJ"
RAZORPAY_KEY_SECRET = "aLaZerxar4lYOBw9mou85HHi"

client = razorpay.Client(
    auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET)
)

FARES = {
    "Anantapur": 1100,
    "Gooty": 1200,
    "Kurnool": 1300,
    "Mehdipatnam": 1450,
    "Gachibowli": 1450,
    "Hyderabad": 1500
}

SEATS = [
    "A1", "A2", "A3", "A4",
    "B1", "B2", "B3", "B4",
    "C1", "C2", "C3", "C4",
    "D1", "D2", "D3", "D4",
    "E1", "E2", "E3", "E4",
    "F1", "F2", "F3", "F4",
    "G1", "G2", "G3", "G4",
    "H1", "H2", "H3", "H4",
    "I1", "I2", "I3", "I4",
    "J1", "J2", "J3", "J4"
]

booked_seats = []


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/routes")
def routes():
    return render_template("routes.html")


@app.route("/fleet")
def fleet():
    return render_template("fleet.html")


@app.route("/booking", methods=["GET", "POST"])
def booking():

    if request.method == "POST":

        name = request.form.get("name")
        phone = request.form.get("phone")
        boarding = request.form.get("boarding")
        destination = request.form.get("destination")
        travel_date = request.form.get("date")
        seat = request.form.get("seat")

        fare = FARES.get(destination, 0)

        if seat in booked_seats:
            return "Seat already booked. Please go back and select another seat."

        booking_id = "PE" + str(uuid.uuid4().int)[:8]

        # Razorpay amount is in paise
        amount = fare * 100

        razorpay_order = client.order.create({
            "amount": amount,
            "currency": "INR",
            "receipt": booking_id,
            "payment_capture": 1
        })

        return render_template(
            "payment.html",
            key_id=RAZORPAY_KEY_ID,
            order_id=razorpay_order["id"],
            amount=amount,
            booking_id=booking_id,
            name=name,
            phone=phone,
            boarding=boarding,
            destination=destination,
            travel_date=travel_date,
            seat=seat,
            fare=fare
        )

    return render_template(
        "booking.html",
        seats=SEATS,
        booked_seats=booked_seats
    )


@app.route("/payment-success", methods=["POST"])
def payment_success():

    payment_id = request.form.get("razorpay_payment_id")
    order_id = request.form.get("razorpay_order_id")
    signature = request.form.get("razorpay_signature")

    try:

        client.utility.verify_payment_signature({
            "razorpay_order_id": order_id,
            "razorpay_payment_id": payment_id,
            "razorpay_signature": signature
        })

        name = request.form.get("name")
        phone = request.form.get("phone")
        boarding = request.form.get("boarding")
        destination = request.form.get("destination")
        travel_date = request.form.get("travel_date")
        seat = request.form.get("seat")
        fare = request.form.get("fare")
        booking_id = request.form.get("booking_id")

        if seat not in booked_seats:
            booked_seats.append(seat)

        return render_template(
            "ticket.html",
            booking_id=booking_id,
            name=name,
            phone=phone,
            boarding=boarding,
            destination=destination,
            travel_date=travel_date,
            seat=seat,
            fare=fare,
            payment_id=payment_id
        )

    except Exception:
        return "Payment verification failed. Ticket was not confirmed."


@app.route("/contact")
def contact():
    return render_template("contacts.html")


if __name__ == "__main__":
    app.run(debug=True)