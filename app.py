# app.py
from flask import Flask, request, jsonify, abort
from models import db, Airport, Airplane, Flight, Passenger, Booking
from datetime import datetime
import uuid
import os

DATABASE_URL = os.environ.get('DATABASE_URL', 'sqlite:///airline.db')

def create_app():
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = DATABASE_URL
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    db.init_app(app)

    @app.route('/health')
    def health():
        return jsonify({"status":"ok"})

    # --- Flights ---
    @app.route('/flights', methods=['GET'])
    def list_flights():
        origin = request.args.get('origin')
        destination = request.args.get('destination')
        date = request.args.get('date')  # optional filter (YYYY-MM-DD)
        q = Flight.query
        if origin:
            q = q.join(Airport, Flight.origin).filter(Airport.code == origin.upper())
        if destination:
            q = q.join(Airport, Flight.destination).filter(Airport.code == destination.upper())
        if date:
            q = q.filter(Flight.depart_time.like(f"{date}%"))
        flights = q.all()
        return jsonify([f.to_dict() for f in flights])

    @app.route('/flights/<int:flight_id>', methods=['GET'])
    def get_flight(flight_id):
        f = Flight.query.get_or_404(flight_id)
        return jsonify(f.to_dict())

    @app.route('/flights', methods=['POST'])
    def create_flight():
        data = request.json or {}
        required = ['flight_number','airplane_id','origin_id','destination_id','depart_time','arrive_time','base_price']
        for r in required:
            if r not in data:
                return jsonify({"error":f"missing {r}"}), 400
        flight = Flight(
            flight_number=data['flight_number'],
            airplane_id=data['airplane_id'],
            origin_id=data['origin_id'],
            destination_id=data['destination_id'],
            depart_time=data['depart_time'],
            arrive_time=data['arrive_time'],
            base_price=float(data['base_price']),
            status=data.get('status','scheduled')
        )
        db.session.add(flight)
        db.session.commit()
        return jsonify(flight.to_dict()), 201

    # --- Passengers ---
    @app.route('/passengers', methods=['POST'])
    def create_passenger():
        data = request.json or {}
        if not data.get('first_name') or not data.get('last_name'):
            return jsonify({"error":"first_name and last_name required"}), 400
        p = Passenger(first_name=data['first_name'], last_name=data['last_name'],
                      email=data.get('email'), phone=data.get('phone'))
        db.session.add(p)
        db.session.commit()
        return jsonify(p.to_dict()), 201

    # --- Bookings ---
    @app.route('/book', methods=['POST'])
    def book_flight():
        data = request.json or {}
        required = ['passenger_id','flight_id']
        for r in required:
            if r not in data:
                return jsonify({"error":f"missing {r}"}), 400
        passenger = Passenger.query.get(data['passenger_id'])
        flight = Flight.query.get(data['flight_id'])
        if not passenger or not flight:
            return jsonify({"error":"invalid passenger_id or flight_id"}), 404

        # basic seat availability check
        booked_count = Booking.query.filter_by(flight_id=flight.id, status='confirmed').count()
        if flight.airplane and booked_count >= flight.airplane.capacity:
            return jsonify({"error":"flight full"}), 400

        booking_code = str(uuid.uuid4())[:8].upper()
        price = float(data.get('price_paid', flight.base_price))
        seat = data.get('seat_number')

        booking = Booking(
            booking_code=booking_code,
            passenger_id=passenger.id,
            flight_id=flight.id,
            seat_number=seat,
            price_paid=price,
            status='confirmed',
            booked_at=datetime.utcnow().isoformat()
        )
        db.session.add(booking)
        db.session.commit()
        return jsonify(booking.to_dict()), 201

    @app.route('/bookings/<string:code>/cancel', methods=['POST'])
    def cancel_booking(code):
        b = Booking.query.filter_by(booking_code=code).first()
        if not b:
            return jsonify({"error":"not found"}), 404
        if b.status == 'cancelled':
            return jsonify({"message":"already cancelled"}), 400
        b.status = 'cancelled'
        db.session.commit()
        return jsonify({"message":"cancelled", "booking": b.to_dict()})

    @app.route('/bookings/passenger/<int:passenger_id>', methods=['GET'])
    def bookings_for_passenger(passenger_id):
        bs = Booking.query.filter_by(passenger_id=passenger_id).all()
        return jsonify([b.to_dict() for b in bs])

    # --- Admin endpoints for airports/airplanes simple CRUD (examples) ---
    @app.route('/airports', methods=['GET','POST'])
    def airports():
        if request.method == 'GET':
            return jsonify([a.to_dict() for a in Airport.query.all()])
        data = request.json or {}
        if not data.get('code') or not data.get('name'):
            return jsonify({"error":"code and name required"}), 400
        a = Airport(code=data['code'].upper(), name=data['name'], city=data.get('city'), country=data.get('country'))
        db.session.add(a)
        db.session.commit()
        return jsonify(a.to_dict()), 201

    @app.route('/airplanes', methods=['GET','POST'])
    def airplanes():
        if request.method == 'GET':
            return jsonify([ap.to_dict() for ap in Airplane.query.all()])
        data = request.json or {}
        if not data.get('model') or not data.get('registration') or not data.get('capacity'):
            return jsonify({"error":"model, registration, capacity required"}), 400
        ap = Airplane(model=data['model'], registration=data['registration'], capacity=int(data['capacity']))
        db.session.add(ap)
        db.session.commit()
        return jsonify(ap.to_dict()), 201

    return app

if __name__ == '__main__':
    app = create_app()
    with app.app_context():
        db.create_all()
    app.run(debug=True, host='0.0.0.0', port=5000)
