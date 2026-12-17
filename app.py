
import tkinter as tk
from tkinter import ttk, messagebox

from models import auth, bus, booking


class BusApp(tk.Tk):

    def __init__(self):

        super().__init__()

        self.title("Bus Ticket Management System")
        self.geometry("1100x700")
        self.minsize(900, 600)

        self.user = None

        style = ttk.Style(self)
        style.theme_use("clam")

        style.configure(
            "Treeview",
            rowheight=28,
            font=("Arial", 10)
        )

        style.configure(
            "Treeview.Heading",
            font=("Arial", 10, "bold")
        )

        self.show_login()

    def clear(self):

        for widget in self.winfo_children():
            widget.destroy()

    def heading(self, parent, title):

        ttk.Label(
            parent,
            text=title,
            font=("Arial", 20, "bold")
        ).pack(pady=15)

    # ---------------- LOGIN ----------------

    def show_login(self):

        self.clear()

        frame = ttk.Frame(self, padding=35)
        frame.place(relx=0.5, rely=0.5, anchor="center")

        self.heading(
            frame,
            "BUS TICKET MANAGEMENT SYSTEM"
        )

        ttk.Label(frame, text="Email").pack(anchor="w")

        email = ttk.Entry(frame, width=38)
        email.pack(pady=5)

        ttk.Label(frame, text="Password").pack(anchor="w")

        password = ttk.Entry(frame, width=38, show="*")
        password.pack(pady=5)

        def do_login():

            user = auth.login(
                email.get(),
                password.get()
            )

            if not user:

                messagebox.showerror(
                    "Login Failed",
                    "Email or password is incorrect"
                )

                return

            self.user = user
            self.show_dashboard()

        ttk.Button(
            frame,
            text="Login",
            command=do_login
        ).pack(fill="x", pady=10)

        ttk.Button(
            frame,
            text="Create Passenger Account",
            command=self.show_register
        ).pack(fill="x")

        ttk.Label(
            frame,
            text="Admin: admin@bus.com / admin123"
        ).pack(pady=12)

    # ---------------- REGISTER ----------------

    def show_register(self):

        self.clear()

        frame = ttk.Frame(self, padding=30)
        frame.place(relx=0.5, rely=0.5, anchor="center")

        self.heading(frame, "Passenger Registration")

        fields = {}

        for label in ("Full Name", "Email", "Password"):

            ttk.Label(
                frame,
                text=label
            ).pack(anchor="w")

            entry = ttk.Entry(
                frame,
                width=40,
                show="*" if label == "Password" else ""
            )

            entry.pack(pady=5)

            fields[label] = entry

        def save():

            try:

                auth.register(
                    fields["Full Name"].get(),
                    fields["Email"].get(),
                    fields["Password"].get()
                )

                messagebox.showinfo(
                    "Success",
                    "Account created successfully"
                )

                self.show_login()

            except Exception as e:

                messagebox.showerror(
                    "Registration Error",
                    str(e)
                )

        ttk.Button(
            frame,
            text="Register",
            command=save
        ).pack(fill="x", pady=10)

        ttk.Button(
            frame,
            text="Back to Login",
            command=self.show_login
        ).pack(fill="x")

    # ---------------- DASHBOARD ----------------

    def show_dashboard(self):

        self.clear()

        top = ttk.Frame(self, padding=12)
        top.pack(fill="x")

        ttk.Label(
            top,
            text=f"Welcome, {self.user['name']}",
            font=("Arial", 16, "bold")
        ).pack(side="left")

        ttk.Button(
            top,
            text="Logout",
            command=self.show_login
        ).pack(side="right")

        nav = ttk.Frame(self, padding=8)
        nav.pack(fill="x")

        body = ttk.Frame(self, padding=15)
        body.pack(fill="both", expand=True)

        def page(title):

            for widget in body.winfo_children():
                widget.destroy()

            self.heading(body, title)

        ttk.Button(
            nav,
            text="Available Buses",
            command=lambda: self.bus_page(body, page)
        ).pack(side="left", padx=4)

        ttk.Button(
            nav,
            text="My Bookings",
            command=lambda: self.my_bookings_page(body, page)
        ).pack(side="left", padx=4)

        if self.user["role"] == "admin":

            ttk.Button(
                nav,
                text="Manage Buses",
                command=lambda: self.manage_buses_page(body, page)
            ).pack(side="left", padx=4)

            ttk.Button(
                nav,
                text="All Bookings / Revenue",
                command=lambda: self.admin_report_page(body, page)
            ).pack(side="left", padx=4)

        self.bus_page(body, page)

    # ---------------- TABLE ----------------

    def tree(self, parent, columns, headings):

        frame = ttk.Frame(parent)
        frame.pack(fill="both", expand=True, pady=8)

        table = ttk.Treeview(
            frame,
            columns=columns,
            show="headings"
        )

        for col, heading in zip(columns, headings):

            table.heading(col, text=heading)

            table.column(
                col,
                width=105,
                anchor="center"
            )

        scrollbar = ttk.Scrollbar(
            frame,
            orient="vertical",
            command=table.yview
        )

        table.configure(yscrollcommand=scrollbar.set)

        table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        return table

    # ---------------- AVAILABLE BUSES ----------------

    def bus_page(self, body, page):

        page("Available Buses")

        bar = ttk.Frame(body)
        bar.pack(fill="x")

        source = ttk.Entry(bar, width=18)
        destination = ttk.Entry(bar, width=18)

        ttk.Label(bar, text="From").pack(side="left")
        source.pack(side="left", padx=5)

        ttk.Label(bar, text="To").pack(side="left")
        destination.pack(side="left", padx=5)

        table = self.tree(
            body,
            ("id", "name", "number", "from", "to",
             "date", "time", "seats", "fare"),
            ("ID", "Bus", "Bus No", "From", "To",
             "Date", "Time", "Available", "Fare")
        )

        def load():

            table.delete(*table.get_children())

            for b in bus.all_buses():

                if source.get().strip():

                    if source.get().lower() not in b["source"].lower():
                        continue

                if destination.get().strip():

                    if destination.get().lower() not in b["destination"].lower():
                        continue

                seats = len(bus.available_seats(b["id"]))

                table.insert(
                    "",
                    "end",
                    values=(
                        b["id"],
                        b["bus_name"],
                        b["bus_number"],
                        b["source"],
                        b["destination"],
                        b["travel_date"],
                        b["departure_time"],
                        seats,
                        b["fare"]
                    )
                )

        ttk.Button(
            bar,
            text="Search",
            command=load
        ).pack(side="left", padx=5)

        ttk.Button(
            bar,
            text="Reset",
            command=lambda: (
                source.delete(0, "end"),
                destination.delete(0, "end"),
                load()
            )
        ).pack(side="left")

        load()

        if self.user["role"] == "passenger":

            ttk.Label(
                body,
                text="Book Selected Bus"
            ).pack(anchor="w", pady=(8, 0))

            row = ttk.Frame(body)
            row.pack(fill="x")

            name = ttk.Entry(row, width=25)
            name.insert(0, self.user["name"])

            seat = ttk.Entry(row, width=8)

            ttk.Label(row, text="Passenger Name").pack(side="left")
            name.pack(side="left", padx=5)

            ttk.Label(row, text="Seat Number").pack(side="left")
            seat.pack(side="left", padx=5)

            def do_book():

                selected = table.selection()

                if not selected:

                    messagebox.showwarning(
                        "Select Bus",
                        "Please select a bus"
                    )

                    return

                try:

                    bus_id = int(
                        table.item(selected[0], "values")[0]
                    )

                    booking.book(
                        self.user["id"],
                        bus_id,
                        int(seat.get()),
                        name.get()
                    )

                    messagebox.showinfo(
                        "Success",
                        "Ticket booked successfully"
                    )

                    load()

                except Exception as e:

                    messagebox.showerror(
                        "Booking Error",
                        str(e)
                    )

            ttk.Button(
                row,
                text="Book Ticket",
                command=do_book
            ).pack(side="left", padx=8)

    # ---------------- MY BOOKINGS ----------------

    def my_bookings_page(self, body, page):

        page("My Booking History")

        table = self.tree(
            body,
            ("id", "bus", "route", "date",
             "time", "seat", "fare", "status"),
            ("Booking ID", "Bus", "Route", "Date",
             "Time", "Seat", "Fare", "Status")
        )

        def load():

            table.delete(*table.get_children())

            for r in booking.my_bookings(self.user["id"]):

                table.insert(
                    "",
                    "end",
                    values=(
                        r["id"],
                        r["bus_name"],
                        r["source"] + " → " + r["destination"],
                        r["travel_date"],
                        r["departure_time"],
                        r["seat_no"],
                        r["fare"],
                        r["status"]
                    )
                )

        load()

        def cancel_selected():

            selected = table.selection()

            if not selected:
                messagebox.showwarning("Select", "Select a booking")
                return

            try:

                booking.cancel(
                    int(table.item(selected[0], "values")[0]),
                    self.user["id"]
                )

                messagebox.showinfo(
                    "Success",
                    "Ticket cancelled"
                )

                load()

            except Exception as e:

                messagebox.showerror("Error", str(e))

        ttk.Button(
            body,
            text="Cancel Selected Ticket",
            command=cancel_selected
        ).pack(anchor="w")

    # ---------------- BUS MANAGEMENT ----------------

    def manage_buses_page(self, body, page):

        page("Bus Management (Admin)")

        fields = {}

        form = ttk.Frame(body)
        form.pack(fill="x")

        labels = [
            ("Bus Name", "name"),
            ("Bus Number", "number"),
            ("Source", "source"),
            ("Destination", "destination"),
            ("Travel Date YYYY-MM-DD", "date"),
            ("Departure HH:MM", "time"),
            ("Total Seats", "seats"),
            ("Fare", "fare")
        ]

        for i, (label, key) in enumerate(labels):

            ttk.Label(
                form,
                text=label
            ).grid(
                row=(i // 4) * 2,
                column=i % 4,
                sticky="w",
                padx=5,
                pady=2
            )

            entry = ttk.Entry(form, width=20)

            entry.grid(
                row=(i // 4) * 2 + 1,
                column=i % 4,
                padx=5,
                pady=2
            )

            fields[key] = entry

        table = self.tree(
            body,
            ("id", "name", "number", "from", "to",
             "date", "time", "seats", "fare"),
            ("ID", "Bus", "Bus No", "From", "To",
             "Date", "Time", "Seats", "Fare")
        )

        selected_id = [None]

        def load():

            table.delete(*table.get_children())

            for b in bus.all_buses():

                table.insert(
                    "",
                    "end",
                    values=(
                        b["id"], b["bus_name"],
                        b["bus_number"], b["source"],
                        b["destination"], b["travel_date"],
                        b["departure_time"],
                        b["total_seats"], b["fare"]
                    )
                )

        def select_bus(event=None):

            selected = table.selection()

            if not selected:
                return

            values = table.item(
                selected[0], "values"
            )

            selected_id[0] = int(values[0])

            for key, value in zip(fields, values[1:]):

                fields[key].delete(0, "end")
                fields[key].insert(0, str(value))

        table.bind("<<TreeviewSelect>>", select_bus)

        def get_values():

            data = [
                fields[key].get().strip()
                for key in fields
            ]

            if any(value == "" for value in data):
                raise ValueError("Fill all fields")

            return (
                data[0], data[1], data[2], data[3],
                data[4], data[5], int(data[6]),
                float(data[7])
            )

        def add():

            try:

                bus.add_bus(get_values())
                load()

                messagebox.showinfo(
                    "Success",
                    "Bus added successfully"
                )

            except Exception as e:

                messagebox.showerror("Error", str(e))

        def update():

            try:

                if not selected_id[0]:
                    raise ValueError("Select a bus first")

                bus.update_bus(
                    selected_id[0],
                    get_values()
                )

                load()

                messagebox.showinfo(
                    "Success",
                    "Bus updated successfully"
                )

            except Exception as e:

                messagebox.showerror("Error", str(e))

        def delete():

            try:

                if not selected_id[0]:
                    raise ValueError("Select a bus first")

                bus.delete_bus(selected_id[0])

                selected_id[0] = None

                load()

                messagebox.showinfo(
                    "Success",
                    "Bus deleted successfully"
                )

            except Exception as e:

                messagebox.showerror("Error", str(e))

        buttons = ttk.Frame(body)
        buttons.pack(fill="x", pady=6)

        ttk.Button(
            buttons,
            text="Add Bus",
            command=add
        ).pack(side="left", padx=4)

        ttk.Button(
            buttons,
            text="Update Selected",
            command=update
        ).pack(side="left", padx=4)

        ttk.Button(
            buttons,
            text="Delete Selected",
            command=delete
        ).pack(side="left", padx=4)

        def clear_form():

            selected_id[0] = None

            for entry in fields.values():
                entry.delete(0, "end")

            table.selection_remove(table.selection())

        ttk.Button(
            buttons,
            text="Clear Form",
            command=clear_form
        ).pack(side="left", padx=4)

        load()

    # ---------------- ADMIN REPORT ----------------

    def admin_report_page(self, body, page):

        page("All Bookings & Revenue")

        ttk.Label(
            body,
            text=f"Current Revenue: ৳ {booking.revenue():,.2f}",
            font=("Arial", 15, "bold")
        ).pack(anchor="w", pady=8)

        table = self.tree(
            body,
            ("id", "passenger", "email", "bus",
             "route", "date", "seat", "fare", "status"),
            ("Booking", "Passenger", "Email", "Bus",
             "Route", "Date", "Seat", "Fare", "Status")
        )

        for r in booking.all_bookings():

            table.insert(
                "",
                "end",
                values=(
                    r["id"],
                    r["passenger_name"],
                    r["email"],
                    r["bus_name"],
                    r["source"] + " → " + r["destination"],
                    r["travel_date"],
                    r["seat_no"],
                    r["fare"],
                    r["status"]
                )
            )
