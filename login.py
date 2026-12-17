
from database import connect


def register(name, email, password):

    if not name.strip() or not email.strip():
        raise ValueError("Name and email required")

    if len(password) < 4:
        raise ValueError("Password must be at least 4 characters")

    try:
        with connect() as con:

            con.execute("""
                INSERT INTO users(name,email,password,role)
                VALUES(?,?,?,'passenger')
            """, (
                name.strip(),
                email.strip().lower(),
                password
            ))

    except Exception as e:

        if "UNIQUE" in str(e):
            raise ValueError("Email already exists")

        raise


def login(email, password):

    with connect() as con:

        user = con.execute("""
            SELECT * FROM users
            WHERE email=? AND password=?
        """, (
            email.strip().lower(),
            password
        )).fetchone()

        return user
