import sqlite3

# ======================================================
# CONNECT DATABASE
# ======================================================

conn = sqlite3.connect("helmet.db")

cursor = conn.cursor()

print("Database Connected ✅")

# ======================================================
# CREATE OFFICERS TABLE
# ======================================================

cursor.execute("""

CREATE TABLE IF NOT EXISTS officers (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    full_name TEXT NOT NULL,

    officer_id TEXT UNIQUE NOT NULL,

    email TEXT UNIQUE NOT NULL,

    phone TEXT,

    station TEXT NOT NULL,

    district TEXT NOT NULL,

    rank TEXT NOT NULL,

    department TEXT NOT NULL,

    password TEXT NOT NULL,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)

""")

print("Officers Table Ready ✅")

# ======================================================
# CREATE VEHICLES TABLE
# ======================================================

cursor.execute("""

CREATE TABLE IF NOT EXISTS vehicles (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    vehicle_number TEXT UNIQUE,
    owner_name TEXT,
    phone TEXT,
    email TEXT,
    address TEXT

)

""")

print("Vehicles Table Ready ✅")

# ======================================================
# CREATE ALERTS TABLE
# ======================================================

cursor.execute("""

CREATE TABLE IF NOT EXISTS alerts (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    vehicle_number TEXT,

    owner_name TEXT,

    owner_email TEXT,

    violation TEXT,

    image_path TEXT,

    email_status TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

)

""")

print("Alerts Table Ready ✅")

# ======================================================
# INSERT VEHICLE DATA
# ======================================================

vehicles = [

    ("AP09BN5809", "Arun Kumar", "9876543210", "arun@gmail.com", "Trivandrum"),

    ("AP21GQ0298", "Rahul Nair", "9123456789", "rahul@gmail.com", "Kollam"),

    ("GA03AK3638", "Anjali Menon", "9988776655", "anjali@gmail.com", "Kochi"),

    ("PY01CJ4389", "Suresh Babu", "9876512345", "suresh@gmail.com", "Thrissur"),

    ("MH14GT0866", "Vijay Kumar", "9123487654", "vijay@gmail.com", "Kozhikode")

]

cursor.executemany("""

INSERT OR IGNORE INTO vehicles
(
    vehicle_number,
    owner_name,
    phone,
    email,
    address
)

VALUES (?, ?, ?, ?, ?)

""", vehicles)

print("Vehicle Data Inserted ✅")

# ======================================================
# SHOW OFFICERS DATA
# ======================================================

cursor.execute("SELECT * FROM officers")

officers = cursor.fetchall()

print("\n===== OFFICERS DATA =====\n")

for officer in officers:

    print(officer)

# ======================================================
# SHOW VEHICLES DATA
# ======================================================

cursor.execute("SELECT * FROM vehicles")

vehicle_data = cursor.fetchall()

print("\n===== VEHICLES DATA =====\n")

for vehicle in vehicle_data:

    print(vehicle)

# ======================================================
# SAVE & CLOSE
# ======================================================

conn.commit()

conn.close()

print("\nDatabase Closed ✅")
print("Setup Completed Successfully 🚀")