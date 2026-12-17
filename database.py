
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).with_name("bus_ticket.db")


def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize():

    with connect() as con:

        con.executescript("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'passenger'
        );

        CREATE TABLE IF NOT EXISTS buses(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            bus_name TEXT NOT NULL,
            bus_number TEXT NOT NULL UNIQUE,
            source TEXT NOT NULL,
            destination TEXT NOT NULL,
            travel_date TEXT NOT NULL,
            departure_time TEXT NOT NULL,
            total_seats INTEGER NOT NULL,
            fare REAL NOT NULL
        );

        CREATE TABLE IF NOT EXISTS bookings(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            bus_id INTEGER NOT NULL,
            seat_no INTEGER NOT NULL,
            passenger_name TEXT NOT NULL,
            booking_time TEXT DEFAULT CURRENT_TIMESTAMP,
            status TEXT DEFAULT 'BOOKED',

            FOREIGN KEY(user_id) REFERENCES users(id),
            FOREIGN KEY(bus_id) REFERENCES buses(id)
        );
        """)

        admin = con.execute(
            "SELECT id FROM users WHERE email=?",
            ("admin@bus.com",)
        ).fetchone()

        if not admin:
            con.execute("""
                INSERT INTO users(name,email,password,role)
                VALUES(?,?,?,?)
            """, (
                "Administrator",
                "admin@bus.com",
                "admin123",
                "admin"
            ))

        count = con.execute(
            "SELECT COUNT(*) AS n FROM buses"
        ).fetchone()["n"]

        if count == 0:
            con.executemany("""
                INSERT INTO buses(
                    bus_name,bus_number,source,destination,
                    travel_date,departure_time,total_seats,fare
                )
                VALUES(?,?,?,?,?,?,?,?)
            """, [
                ("Green Line", "DHA-111", "Dhaka",
                 "Chattogram", "2027-01-15", "08:00", 36, 850),

                ("Hanif Enterprise", "DHA-222", "Dhaka",
                 "Rajshahi", "2027-01-15", "21:00", 40, 650)
            ])
