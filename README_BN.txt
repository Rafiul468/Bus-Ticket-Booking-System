BUS TICKET MANAGEMENT SYSTEM
============================

প্রয়োজন:
- Python 3.10 বা তার পরের version
- Tkinter (Windows Python installer-এ সাধারণত থাকে)
- কোনো external package বা MySQL server প্রয়োজন নেই।
  SQLite database প্রথমবার চালালে নিজে তৈরি হবে।

চালানোর নিয়ম (Windows / VS Code):
1. ZIP extract করুন।
2. VS Code-এ Bus_Ticket_Management_System folder Open করুন।
3. Terminal > New Terminal খুলুন।
4. চালান:
   python main.py
   অথবা:
   py main.py

Admin Login:
Email: admin@bus.com
Password: admin123

Passenger:
Login screen থেকে Create Passenger Account চাপুন।

নোট:
- Database file: bus_ticket.db (প্রথমবার চালালে তৈরি হবে)
- Date format: YYYY-MM-DD (যেমন 2027-01-15)
- Time format: HH:MM (যেমন 08:30)
- এটি শিক্ষামূলক project starter. Production ব্যবহারের আগে password hashing,
  stronger validation, role security, payment integration এবং automated tests যোগ করুন।
- Admin password demo হিসেবে plain text-এ রাখা আছে; বাস্তব ব্যবহারে এটি নিরাপদ নয়।
