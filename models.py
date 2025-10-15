# models.py
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Airport(db.Model):
    __tablename__ = 'airports'
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String, unique=True, nullable=False)
    name = db.Column(db.String, nullable=False)
    city = db.Column(db.String)
    country = db.Column(db.String)

    def to_dict(self):
        return {"id": self.id, "code": self.code, "name": self.name, "city": self.city, "country": self.country}

class Airplane(db.Model):
    __tablename__ = 'airplanes'
    id = db.Column(db.Integer, primary_key=True)
    model = db.Column(db.String, nullable=False)
    registration = db.Column(db.String, unique=True, nullable=False)
    capacity = db.Column(db.Integer, nullable=False)

    def to_dict(self):
        return {"id": self.id, "model": self.model, "registration": self.registration, "capacity": self.capacity}

class Flight(db.Model):
    __tablename__ = 'flights'
    id = db.Column(db.Integer, primary_key=True)
    flight_number = db.Column(db.String, unique=True, nullable=False)
    airplane_id = db.Column(db.Integer, db.ForeignKey('airplanes.id'), nullable=False)
    origin_id = db.Column(db.Integer, db.ForeignKey('airports.id'), nullable=False)
    destination_id = db.Column(db.Integer, db.ForeignKey('airports.id'), nullable=False)
    depart_time = db.Column(db.String, nullable=False)
    arrive_time = db.Column(db.String, nullable=False)
    base_price = db.Column(db.Float, nullable=False)
    status = db.Column(db.String, default='scheduled', nullable=False)

    airplane = db.relationship('Airplane', backref='flights')
    origin = db.relationship('Airport', foreign_keys=[origin_id])
    destination = db.relationship('Airport', foreign_keys=[destination_id])

    def to_dict(self):
        return {
            "id": self.id,
            "flight_number": self.flight_number,
            "airplane": self.airplane.to_dict() if self.airplane else None,
            "origin": self.origin.to_dict() if self.origin else None,
            "destination": self.destination.to_dict() if self.destination else None,
            "depart_time": self.depart_time,
            "arrive_time": self.arrive_time,
            "base_price": self.base_price,
            "status": self.status
        }

class Passenger(db.Model):
    __tablename__ = 'passengers'
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String, nullable=False)
    last_name = db.Column(db.String, nullable=False)
    email = db.Column(db.String)
    phone = db.Column(db.String)

    def to_dict(self):
        return {"id": self.id, "first_name": self.first_name, "last_name": self.last_name, "email": self.email, "phone": self.phone}

class Booking(db.Model):
    __tablename__ = 'bookings'
    id = db.Column(db.Integer, primary_key=True)
    booking_code = db.Column(db.String, unique=True, nullable=False)
    passenger_id = db.Column(db.Integer, db.ForeignKey('passengers.id'), nullable=False)
    flight_id = db.Column(db.Integer, db.ForeignKey('flights.id'), nullable=False)
    seat_number = db.Column(db.String)
    price_paid = db.Column(db.Float, nullable=False)
    status = db.Column(db.String, default='confirmed', nullable=False)
    booked_at = db.Column(db.String, nullable=False)

    passenger = db.relationship('Passenger', backref='bookings')
    flight = db.relationship('Flight', backref='bookings')

    def to_dict(self):
        return {
            "id": self.id,
            "booking_code": self.booking_code,
            "passenger": self.passenger.to_dict() if self.passenger else None,
            "flight": self.flight.to_dict() if self.flight else None,
            "seat_number": self.seat_number,
            "price_paid": self.price_paid,
            "status": self.status,
            "booked_at": self.booked_at
        }
