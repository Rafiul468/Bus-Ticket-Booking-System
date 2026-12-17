
from database import connect


def all_buses():

    with connect() as con:

        return con.execute("""
            SELECT * FROM buses
            ORDER BY travel_date, departure_time
        """).fetchall()


def add_bus(data):

    with connect() as con:

        con.execute("""
            INSERT INTO buses(
                bus_name,bus_number,source,destination,
                travel_date,departure_time,total_seats,fare
            )
            VALUES(?,?,?,?,?,?,?,?)
        """, data)


def update_bus(bus_id, data):

    with connect() as con:

        con.execute("""
            UPDATE buses
            SET bus_name=?, bus_number=?, source=?,
                destination=?, travel_date=?,
                departure_time=?, total_seats=?, fare=?
            WHERE id=?
        """, (*data, bus_id))


def delete_bus(bus_id):

    with connect() as con:

        used = con.execute("""
            SELECT COUNT(*) AS n
            FROM bookings WHERE bus_id=?
        """, (bus_id,)).fetchone()["n"]

        if used:
            raise ValueError("This bus has booking records")

        con.execute(
            "DELETE FROM buses WHERE id=?",
            (bus_id,)
        )


def available_seats(bus_id):

    with connect() as con:

        bus = con.execute("""
            SELECT total_seats FROM buses WHERE id=?
        """, (bus_id,)).fetchone()

        if not bus:
            return []

        booked = {
            row["seat_no"]
            for row in con.execute("""
                SELECT seat_no FROM bookings
                WHERE bus_id=? AND status='BOOKED'
            """, (bus_id,))
        }

        return [
            seat for seat in range(1, bus["total_seats"] + 1)
            if seat not in booked
        ]
