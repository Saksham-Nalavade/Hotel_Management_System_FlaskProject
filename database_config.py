import sqlite3

def create_database():
    conn = sqlite3.connect("hotel.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS rooms(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        room_number TEXT UNIQUE,
        type TEXT,
        price REAL,
        status TEXT DEFAULT 'Available'
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS customers(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        mobile TEXT,
        room_id INTEGER,
        check_in DATE,
        check_out DATE,
        FOREIGN KEY(room_id) REFERENCES rooms(id)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT
    )
    """)

    # Insert sample rooms only first time
    if cursor.execute("SELECT COUNT(*) FROM rooms").fetchone()[0] == 0:
        sample_rooms = [
            ('101','Single',1200,'Available'),('102','Single',1200,'Available'),
            ('201','Double',2000,'Available'),('202','Double',2000,'Available'),
            ('301','Deluxe',3500,'Available'),('302','Deluxe',3500,'Available')
        ]
        cursor.executemany("INSERT INTO rooms(room_number,type,price,status) VALUES(?,?,?,?)", sample_rooms)

    conn.commit()
    conn.close()
    print("Database created successfully ✔")

if __name__ == "__main__":
    create_database()
