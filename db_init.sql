-- db_init.sql
PRAGMA foreign_keys = ON;

CREATE TABLE airports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL UNIQUE,  -- e.g. "DEL", "BOM"
    name TEXT NOT NULL,
    city TEXT,
    country TEXT
);

CREATE TABLE airplanes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    model TEXT NOT NULL,
    registration TEXT NOT NULL UNIQUE,
    capacity INTEGER NOT NULL
);

CREATE TABLE flights (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    flight_number TEXT NOT NULL UNIQUE,
    airplane_id INTEGER NOT NULL,
    origin_id INTEGER NOT NULL,
    destination_id INTEGER NOT NULL,
    depart_time TEXT NOT NULL,   -- ISO timestamp string (UTC recommended)
    arrive_time TEXT NOT NULL,
    base_price REAL NOT NULL,
    status TEXT NOT NULL DEFAULT 'scheduled',
    FOREIGN KEY (airplane_id) REFERENCES airplanes(id) ON DELETE CASCADE,
    FOREIGN KEY (origin_id) REFERENCES airports(id) ON DELETE RESTRICT,
    FOREIGN KEY (destination_id) REFERENCES airports(id) ON DELETE RESTRICT
);

CREATE TABLE passengers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    email TEXT,
    phone TEXT
);

CREATE TABLE bookings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    booking_code TEXT NOT NULL UNIQUE,
    passenger_id INTEGER NOT NULL,
    flight_id INTEGER NOT NULL,
    seat_number TEXT, -- e.g. "12A"
    price_paid REAL NOT NULL,
    status TEXT NOT NULL DEFAULT 'confirmed', -- confirmed, cancelled
    booked_at TEXT NOT NULL,
    FOREIGN KEY (passenger_id) REFERENCES passengers(id) ON DELETE CASCADE,
    FOREIGN KEY (flight_id) REFERENCES flights(id) ON DELETE CASCADE
);

CREATE INDEX idx_flights_route ON flights(origin_id, destination_id, depart_time);
