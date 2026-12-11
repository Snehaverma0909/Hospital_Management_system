
import sqlite3

def connect_db():
    conn = sqlite3.connect("hospital.db")
    return conn

def create_table():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER,
            gender TEXT,
            phone TEXT
        )
    """)

    conn.commit()
    conn.close()

def add_patient(name, age, gender, phone):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO patients (name, age, gender, phone)
        VALUES (?, ?, ?, ?)
    """, (name, age, gender, phone))

    conn.commit()
    conn.close()

def get_patient_by_id(patient_id):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, age, gender, phone FROM patients WHERE id = ?", (patient_id,))
    row = cursor.fetchone()
    conn.close()
    return row
def get_patients():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM patients")
    data = cursor.fetchall()
    conn.close()
    return data

def search_patients(keyword):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM patients
        WHERE name LIKE ? OR CAST(id AS TEXT) LIKE ?
    """, ('%' + keyword + '%', '%' + keyword + '%'))

    data = cursor.fetchall()
    conn.close()

    return data

def update_patient(patient_id, name, age, gender, phone):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE patients
        SET name = ?, age = ?, gender = ?, phone = ?
        WHERE id = ?
    """, (name, age, gender, phone, patient_id))

    conn.commit()
    updated = cursor.rowcount   # kitni rows badli
    conn.close()
    return updated > 0          # True = update hua, False = ID nahi mili


def delete_patient(patient_id):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM patients WHERE id = ?", (patient_id,))

    conn.commit()
    deleted = cursor.rowcount
    conn.close()
    return deleted > 0

# ===================== DOCTORS =====================
# Ye saare functions Database/database.py ke END mein paste kijiye.
# (connect_db() aapki file mein pehle se hai, wahi use hoga.)

def create_doctors_table():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS doctors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            specialization TEXT NOT NULL,
            phone TEXT NOT NULL,
            fee INTEGER NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def add_doctor(name, specialization, phone, fee):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO doctors (name, specialization, phone, fee) VALUES (?, ?, ?, ?)",
        (name, specialization, phone, fee)
    )
    conn.commit()
    conn.close()


def get_doctors():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, specialization, phone, fee FROM doctors")
    data = cursor.fetchall()
    conn.close()
    return data


def search_doctors(keyword):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, name, specialization, phone, fee FROM doctors
        WHERE name LIKE ? OR specialization LIKE ? OR CAST(id AS TEXT) = ?
    """, ('%' + keyword + '%', '%' + keyword + '%', keyword))
    data = cursor.fetchall()
    conn.close()
    return data


def get_doctor_by_id(doctor_id):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, name, specialization, phone, fee FROM doctors WHERE id = ?",
        (doctor_id,)
    )
    row = cursor.fetchone()
    conn.close()
    return row


def update_doctor(doctor_id, name, specialization, phone, fee):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE doctors
        SET name = ?, specialization = ?, phone = ?, fee = ?
        WHERE id = ?
    """, (name, specialization, phone, fee, doctor_id))
    conn.commit()
    updated = cursor.rowcount
    conn.close()
    return updated > 0


def delete_doctor(doctor_id):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM doctors WHERE id = ?", (doctor_id,))
    conn.commit()
    deleted = cursor.rowcount
    conn.close()
    return deleted > 0


# ===================== APPOINTMENTS =====================
# Ye saare functions Database/database.py ke END mein paste kijiye.

def create_appointments_table():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER NOT NULL,
            doctor_id INTEGER NOT NULL,
            appt_date TEXT NOT NULL,
            appt_time TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Scheduled',
            FOREIGN KEY (patient_id) REFERENCES patients(id),
            FOREIGN KEY (doctor_id) REFERENCES doctors(id)
        )
    """)
    conn.commit()
    conn.close()


def add_appointment(patient_id, doctor_id, appt_date, appt_time):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO appointments (patient_id, doctor_id, appt_date, appt_time, status)
        VALUES (?, ?, ?, ?, 'Scheduled')
    """, (patient_id, doctor_id, appt_date, appt_time))
    conn.commit()
    conn.close()


def is_slot_booked(doctor_id, appt_date, appt_time):
    # Same doctor, same date, same time par pehle se (cancel na hua) appointment hai?
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT COUNT(*) FROM appointments
        WHERE doctor_id = ? AND appt_date = ? AND appt_time = ? AND status != 'Cancelled'
    """, (doctor_id, appt_date, appt_time))
    count = cursor.fetchone()[0]
    conn.close()
    return count > 0


# JOIN se patient aur doctor ka naam bhi saath mein aata hai
APPOINTMENT_SELECT = """
    SELECT a.id, p.name, d.name, d.specialization, a.appt_date, a.appt_time, a.status
    FROM appointments a
    JOIN patients p ON a.patient_id = p.id
    JOIN doctors d ON a.doctor_id = d.id
"""


def get_appointments():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(APPOINTMENT_SELECT + " ORDER BY a.id DESC")
    data = cursor.fetchall()
    conn.close()
    return data


def search_appointments(keyword):
    conn = connect_db()
    cursor = conn.cursor()
    like = '%' + keyword + '%'
    cursor.execute(APPOINTMENT_SELECT + """
        WHERE p.name LIKE ? OR d.name LIKE ? OR a.appt_date LIKE ?
              OR a.status LIKE ? OR CAST(a.id AS TEXT) = ?
        ORDER BY a.id DESC
    """, (like, like, like, like, keyword))
    data = cursor.fetchall()
    conn.close()
    return data

def update_appointment_status(appointment_id, status):
    # Status sirf "Scheduled" appointment ka badlega.
    # Aage ki date wala appointment "Completed" nahi ho sakta.
    from datetime import date

    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT status, appt_date FROM appointments WHERE id = ?",
        (appointment_id,)
    )
    row = cursor.fetchone()

    if row is None:
        conn.close()
        return False, f"Appointment ID {appointment_id} not found."

    current_status, appt_date = row

    if current_status != "Scheduled":
        conn.close()
        return False, f"This appointment is already {current_status}. Its status cannot be changed."

    if status == "Completed" and appt_date > date.today().isoformat():
        conn.close()
        return False, "A future appointment cannot be marked as Completed."

    cursor.execute(
        "UPDATE appointments SET status = ? WHERE id = ?",
        (status, appointment_id)
    )
    conn.commit()
    conn.close()
    return True, f"Appointment {appointment_id}: {status}"



# ===================== BILLING =====================
# Ye saare functions Database/database.py ke END mein paste kijiye.

def create_bills_table():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS bills (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            appointment_id INTEGER NOT NULL UNIQUE,
            consultation_fee REAL NOT NULL,
            medicine_charges REAL NOT NULL DEFAULT 0,
            lab_charges REAL NOT NULL DEFAULT 0,
            other_charges REAL NOT NULL DEFAULT 0,
            discount REAL NOT NULL DEFAULT 0,
            total REAL NOT NULL,
            payment_status TEXT NOT NULL DEFAULT 'Unpaid',
            payment_mode TEXT,
            bill_date TEXT NOT NULL,
            FOREIGN KEY (appointment_id) REFERENCES appointments(id)
        )
    """)
    conn.commit()
    conn.close()


def get_unbilled_appointments():
    # Sirf woh appointments jo Completed hain aur jinka bill abhi nahi bana
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT a.id, p.name, d.name, d.fee, a.appt_date
        FROM appointments a
        JOIN patients p ON a.patient_id = p.id
        JOIN doctors d ON a.doctor_id = d.id
        LEFT JOIN bills b ON b.appointment_id = a.id
        WHERE a.status = 'Completed' AND b.id IS NULL
        ORDER BY a.appt_date DESC
    """)
    data = cursor.fetchall()
    conn.close()
    return data


def add_bill(appointment_id, consultation_fee, medicine_charges, lab_charges,
             other_charges, discount, total, payment_status, payment_mode, bill_date):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO bills (appointment_id, consultation_fee, medicine_charges, lab_charges,
                           other_charges, discount, total, payment_status, payment_mode, bill_date)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (appointment_id, consultation_fee, medicine_charges, lab_charges,
          other_charges, discount, total, payment_status, payment_mode, bill_date))
    conn.commit()
    bill_id = cursor.lastrowid
    conn.close()
    return bill_id


BILL_SELECT = """
    SELECT b.id, p.name, d.name, a.appt_date, b.total, b.payment_status,
           b.payment_mode, b.bill_date
    FROM bills b
    JOIN appointments a ON b.appointment_id = a.id
    JOIN patients p ON a.patient_id = p.id
    JOIN doctors d ON a.doctor_id = d.id
"""


def get_bills():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(BILL_SELECT + " ORDER BY b.id DESC")
    data = cursor.fetchall()
    conn.close()
    return data


def search_bills(keyword):
    conn = connect_db()
    cursor = conn.cursor()
    like = '%' + keyword + '%'
    cursor.execute(BILL_SELECT + """
        WHERE p.name LIKE ? OR d.name LIKE ? OR LOWER(b.payment_status) = LOWER(?)
              OR b.bill_date LIKE ? OR CAST(b.id AS TEXT) = ?
        ORDER BY b.id DESC
    """, (like, like, keyword, like, keyword))
    data = cursor.fetchall()
    conn.close()
    return data


def get_bill_details(bill_id):
    # Receipt ke liye poori jaankari
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT b.id, b.bill_date, p.id, p.name, p.age, p.gender, p.phone,
               d.name, d.specialization, a.id, a.appt_date, a.appt_time,
               b.consultation_fee, b.medicine_charges, b.lab_charges, b.other_charges,
               b.discount, b.total, b.payment_status, b.payment_mode
        FROM bills b
        JOIN appointments a ON b.appointment_id = a.id
        JOIN patients p ON a.patient_id = p.id
        JOIN doctors d ON a.doctor_id = d.id
        WHERE b.id = ?
    """, (bill_id,))
    row = cursor.fetchone()
    conn.close()
    return row


def mark_bill_paid(bill_id, payment_mode):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE bills SET payment_status = 'Paid', payment_mode = ? WHERE id = ?",
        (payment_mode, bill_id)
    )
    conn.commit()
    updated = cursor.rowcount
    conn.close()
    return updated > 0


def get_billing_summary():
    # (Kul paid amount, Kul pending amount)
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            COALESCE(SUM(CASE WHEN payment_status = 'Paid' THEN total END), 0),
            COALESCE(SUM(CASE WHEN payment_status = 'Unpaid' THEN total END), 0)
        FROM bills
    """)
    row = cursor.fetchone()
    conn.close()
    return row

# ===================== DASHBOARD STATS =====================
# Ye saare functions Database/database.py ke END mein paste kijiye.

def get_dashboard_counts():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM patients")
    total_patients = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM doctors")
    total_doctors = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM appointments
        WHERE appt_date = date('now', 'localtime') AND status != 'Cancelled'
    """)
    today_appointments = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM appointments
        WHERE appt_date >= date('now', 'localtime') AND status = 'Scheduled'
    """)
    upcoming = cursor.fetchone()[0]

    cursor.execute("""
        SELECT
            COALESCE(SUM(CASE WHEN payment_status = 'Paid' THEN total END), 0),
            COALESCE(SUM(CASE WHEN payment_status = 'Unpaid' THEN total END), 0)
        FROM bills
    """)
    collected, pending = cursor.fetchone()

    conn.close()
    return {
        "patients": total_patients,
        "doctors": total_doctors,
        "today": today_appointments,
        "upcoming": upcoming,
        "collected": collected,
        "pending": pending,
    }


def get_appointment_status_counts():
    # [('Completed', 19), ('Scheduled', 11), ('Cancelled', 5)]
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT status, COUNT(*) FROM appointments GROUP BY status")
    data = cursor.fetchall()
    conn.close()
    return data


def get_specialization_counts():
    # Kis department mein kitne appointments (cancelled chhod kar)
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT d.specialization, COUNT(*) AS total
        FROM appointments a
        JOIN doctors d ON a.doctor_id = d.id
        WHERE a.status != 'Cancelled'
        GROUP BY d.specialization
        ORDER BY total DESC
    """)
    data = cursor.fetchall()
    conn.close()
    return data


def get_daily_revenue(days=14):
    # Pichhle 'days' din ki rozana paid kamai: [('2026-11-21', 2300.0), ...]
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT bill_date, SUM(total)
        FROM bills
        WHERE payment_status = 'Paid'
          AND bill_date >= date('now', 'localtime', ?)
          AND bill_date <= date('now', 'localtime')
        GROUP BY bill_date
        ORDER BY bill_date
    """, (f"-{days - 1} days",))
    data = cursor.fetchall()
    conn.close()
    return data


def get_patient_age_gender_groups():
    # [('0-14', 'Female', 8), ('0-14', 'Male', 10), ...]
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            CASE
                WHEN age <= 14 THEN '0-14'
                WHEN age <= 40 THEN '15-40'
                WHEN age <= 60 THEN '41-60'
                ELSE '60+'
            END AS age_group,
            gender,
            COUNT(*)
        FROM patients
        GROUP BY age_group, gender
    """)
    data = cursor.fetchall()
    conn.close()
    return data


def get_todays_appointments():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT a.id, p.name, d.name, d.specialization, a.appt_time, a.status
        FROM appointments a
        JOIN patients p ON a.patient_id = p.id
        JOIN doctors d ON a.doctor_id = d.id
        WHERE a.appt_date = date('now', 'localtime')
    """)
    data = cursor.fetchall()
    conn.close()
    return data

# ===================== SETTINGS =====================
# Ye saare functions Database/database.py ke END mein paste kijiye.

def create_settings_tables():
    conn = connect_db()
    cursor = conn.cursor()

    # Hospital ki details (key -> value)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT
        )
    """)
    defaults = [
        ("hospital_name", "C2D Hospital"),
        ("hospital_address", ""),
        ("hospital_phone", ""),
    ]
    cursor.executemany("INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)", defaults)

    # Admin login (password seedha save nahi hota, uska hash save hota hai)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS admin (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL
        )
    """)
    conn.commit()

    # Pehli baar: default admin bana do
    cursor.execute("SELECT COUNT(*) FROM admin")
    if cursor.fetchone()[0] == 0:
        salt, password_hash = hash_password("admin123")
        cursor.execute(
            "INSERT INTO admin (username, password_hash, salt) VALUES (?, ?, ?)",
            ("admin", password_hash, salt)
        )
        conn.commit()

    conn.close()


def get_setting(key, default=""):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT value FROM settings WHERE key = ?", (key,))
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else default


def save_setting(key, value):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO settings (key, value) VALUES (?, ?) "
        "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
        (key, value)
    )
    conn.commit()
    conn.close()


def hash_password(password, salt=None):
    # PBKDF2 + salt: same password ka bhi har baar alag hash banta hai
    import hashlib
    import os
    if salt is None:
        salt = os.urandom(16).hex()
    password_hash = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), bytes.fromhex(salt), 100000
    ).hex()
    return salt, password_hash


def verify_admin(username, password):
    # Login ke waqt use hoga: sahi ho toh True
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT password_hash, salt FROM admin WHERE username = ?", (username,))
    row = cursor.fetchone()
    conn.close()
    if row is None:
        return False
    _, check_hash = hash_password(password, row[1])
    return check_hash == row[0]


def get_admin_username():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT username FROM admin ORDER BY id LIMIT 1")
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else "admin"


def change_admin_password(username, old_password, new_password):
    if not verify_admin(username, old_password):
        return False
    salt, password_hash = hash_password(new_password)
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE admin SET password_hash = ?, salt = ? WHERE username = ?",
        (password_hash, salt, username)
    )
    conn.commit()
    conn.close()
    return True


def backup_database(folder="backups"):
    # Poore database ki copy: backups/hospital_backup_2026-12-05_21-30-00.db
    import os
    import sqlite3
    from datetime import datetime
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, f"hospital_backup_{datetime.now():%Y-%m-%d_%H-%M-%S}.db")
    source = connect_db()
    target = sqlite3.connect(path)
    source.backup(target)
    target.close()
    source.close()
    return os.path.abspath(path)


def restore_database(backup_path):
    # Backup file ka data wapas main database mein
    import sqlite3
    source = sqlite3.connect(backup_path)
    target = connect_db()
    source.backup(target)
    target.close()
    source.close()


def get_table_counts():
    conn = connect_db()
    cursor = conn.cursor()
    counts = {}
    for table in ("patients", "doctors", "appointments", "bills"):
        try:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            counts[table] = cursor.fetchone()[0]
        except Exception:
            counts[table] = 0
    conn.close()
    return counts

# ===================== SIGNUP (NEW ACCOUNT) =====================
# Ye dono functions Database/database.py ke END mein paste kijiye.
# hash_password() aur connect_db() aapki file mein pehle se hain, wahi use honge.

def username_exists(username):
    # "Sneha" aur "sneha" ko ek hi naam maana jaayega
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT 1 FROM admin WHERE LOWER(username) = LOWER(?)", (username,))
    row = cursor.fetchone()
    conn.close()
    return row is not None


def register_admin(username, password):
    # Naya account banata hai. Sahi ho toh True, naam pehle se ho toh False
    if username_exists(username):
        return False
    salt, password_hash = hash_password(password)
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO admin (username, password_hash, salt) VALUES (?, ?, ?)",
        (username, password_hash, salt)
    )
    conn.commit()
    conn.close()
    return True

# ===================== SIGN UP =====================
def register_user(username, password):
    # Naya account "admin" table mein save hota hai
    create_settings_tables()
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM admin WHERE username = ?", (username,))
    if cursor.fetchone():
        conn.close()
        return False, "Ye username pehle se liya hua hai, koi aur chuniye"

    salt, password_hash = hash_password(password)
    cursor.execute(
        "INSERT INTO admin (username, password_hash, salt) VALUES (?, ?, ?)",
        (username, password_hash, salt)
    )
    conn.commit()
    conn.close()
    return True, "Account ban gaya! Ab is username aur password se login kijiye."
