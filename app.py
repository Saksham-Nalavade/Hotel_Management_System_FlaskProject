from flask import Flask, render_template, request, redirect, flash, session
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "hotel_secret_key"

# ====================== DATABASE CONNECTION ======================
def db():
    return sqlite3.connect("hotel.db", check_same_thread=False)

# ====================== AUTH ======================
@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        user = request.form["username"]
        pwd = generate_password_hash(request.form["password"])

        con = db()
        try:
            # Create users table if it doesn't exist
            con.execute("""
                CREATE TABLE IF NOT EXISTS users(
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL
                )
            """)
            # Insert user
            con.execute("INSERT INTO users(username,password) VALUES(?,?)", (user, pwd))
            con.commit()
            con.close()
            flash("Registered Successfully ✔ Login Now", "success")
            return redirect("/login")
        except sqlite3.IntegrityError:
            con.close()
            flash("Username already exists ❗", "danger")

    return render_template("register.html")


@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        user = request.form["username"]
        pwd = request.form["password"]

        con = db()
        data = con.execute("SELECT * FROM users WHERE username=?", (user,)).fetchone()
        con.close()

        if data is not None:  # Check if user exists
            # Adjust password index: data[2] if table has id, username, password
            stored_password = data[2] if len(data) == 3 else data[1]

            if check_password_hash(stored_password, pwd):
                session["user"] = user
                flash("Login Successful ✔", "success")
                return redirect("/")
        
        flash("Invalid Credentials ❗", "danger")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.pop("user", None)
    flash("Logged Out ✔", "info")
    return redirect("/login")


# ====================== HOME ======================
@app.route("/")
def index():
    return render_template("index.html")


# ====================== ROOMS ======================
@app.route("/rooms")
def rooms():
    if "user" not in session: 
        return redirect("/login")
    
    con = db()
    # Create rooms table if it doesn't exist
    con.execute("""
        CREATE TABLE IF NOT EXISTS rooms(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            room_number TEXT UNIQUE NOT NULL,
            type TEXT NOT NULL,
            price REAL NOT NULL,
            status TEXT DEFAULT 'Available'
        )
    """)
    con.commit()
    data = con.execute("SELECT * FROM rooms").fetchall()
    con.close()
    return render_template("rooms.html", rooms=data)


@app.route("/add-room", methods=["GET","POST"])
def add_room():
    if "user" not in session: 
        return redirect("/login")

    if request.method == "POST":
        num = request.form["room_number"]
        typ = request.form["type"]
        price = request.form["price"]

        con = db()
        try:
            con.execute("INSERT INTO rooms(room_number,type,price) VALUES(?,?,?)", (num, typ, price))
            con.commit()
            con.close()
            flash("Room Added ✔", "success")
            return redirect("/rooms")
        except sqlite3.IntegrityError:
            con.close()
            flash("Room number exists ❗", "danger")

    return render_template("add_room.html")


# ====================== BOOKING ======================
@app.route("/book-room/<int:id>", methods=["GET","POST"])
def book_room(id):
    if "user" not in session: 
        return redirect("/login")
    
    con = db()
    # Create customers table if it doesn't exist
    con.execute("""
        CREATE TABLE IF NOT EXISTS customers(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            mobile TEXT NOT NULL,
            room_id INTEGER NOT NULL,
            check_in TEXT NOT NULL,
            check_out TEXT,
            FOREIGN KEY(room_id) REFERENCES rooms(id)
        )
    """)
    con.commit()

    room = con.execute("SELECT * FROM rooms WHERE id=?", (id,)).fetchone()
    con.close()

    if request.method == "POST":
        name = request.form["name"]
        mob = request.form["mobile"]
        check = request.form["check_in"]

        con = db()
        con.execute("INSERT INTO customers(name,mobile,room_id,check_in) VALUES(?,?,?,?)", (name, mob, id, check))
        con.execute("UPDATE rooms SET status='Booked' WHERE id=?", (id,))
        con.commit()
        con.close()

        flash("Room Booked ✔", "success")
        return redirect("/bookings")

    return render_template("book_room.html", room=room)


@app.route("/bookings")
def bookings():
    if "user" not in session: 
        return redirect("/login")
    
    con = db()
    data = con.execute("""
        SELECT customers.id, customers.name, customers.mobile, rooms.room_number,
               customers.check_in, customers.check_out
        FROM customers 
        JOIN rooms ON customers.room_id = rooms.id
    """).fetchall()
    con.close()

    return render_template("bookings.html", bookings=data)


@app.route("/checkout/<int:id>")
def checkout(id):
    if "user" not in session: 
        return redirect("/login")

    con = db()
    room = con.execute("SELECT room_id FROM customers WHERE id=?", (id,)).fetchone()[0]

    con.execute("UPDATE rooms SET status='Available' WHERE id=?", (room,))
    con.execute("UPDATE customers SET check_out=DATE('now') WHERE id=?", (id,))
    con.commit()
    con.close()

    flash("Checkout Completed ✔", "info")
    return redirect("/bookings")


if __name__ == "__main__":
    app.run(debug=True)
