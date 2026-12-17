
from database import connect


def book(user_id, bus_id, seat_no, passenger_name):

    with connect() as con:

        bus = con.execute("""
            SELECT total_seats FROM buses WHERE id=?
        """, (bus_id,)).fetchone()

        if not bus:
            raise ValueError("Bus not found")

        if seat_no < 1 or seat_no > bus["total_seats"]:
            raise ValueError("Invalid seat number")

        try:
            con.execute("""
                INSERT INTO bookings(
                    user_id, bus_id, seat_no, passenger_name
                )
                VALUES(?,?,?,?)
            """, (
                user_id,
                bus_id,
                seat_no,
                passenger_name
            ))

        except Exception as e:

            if "UNIQUE" in str(e):
                raise ValueError("Seat already booked")

            raise


def my_bookings(user_id):

    with connect() as con:

        return con.execute("""
            SELECT
                bk.id,
                bk.seat_no,
                bk.passenger_name,
                bk.booking_time,
                bk.status,
                b.bus_name,
                b.bus_number,
                b.source,
                b.destination,
                b.travel_date,
                b.departure_time,
                b.fare

            FROM bookings bk

            JOIN buses b ON b.id = bk.bus_id

            WHERE bk.user_id=?

            ORDER BY bk.id DESC
        """, (user_id,)).fetchall()


def cancel(booking_id, user_id=None):

    with connect() as con:

        if user_id is None:

            cur = con.execute("""
                UPDATE bookings
                SET status='CANCELLED'
                WHERE id=? AND status='BOOKED'
            """, (booking_id,))

        else:

            cur = con.execute("""
                UPDATE bookings
                SET status='CANCELLED'
                WHERE id=? AND user_id=? AND status='BOOKED'
            """, (booking_id, user_id))

        if cur.rowcount == 0:
            raise ValueError("Booking not found")


def all_bookings():

    with connect() as con:

        return con.execute("""
            SELECT
                bk.id,
                bk.passenger_name,
                bk.seat_no,
                bk.status,
                bk.booking_time,
                u.email,
                b.bus_name,
                b.bus_number,
                b.source,
                b.destination,
                b.travel_date,
                b.fare

            FROM bookings bk

            JOIN users u ON u.id = bk.user_id
            JOIN buses b ON b.id = bk.bus_id

            ORDER BY bk.id DESC
        """).fetchall()


def revenue():

    with connect() as con:

        result = con.execute("""
            SELECT COALESCE(SUM(b.fare), 0) AS total

            FROM bookings bk

            JOIN buses b ON b.id = bk.bus_id

            WHERE bk.status='BOOKED'
        """).fetchone()

        return result["total"]
