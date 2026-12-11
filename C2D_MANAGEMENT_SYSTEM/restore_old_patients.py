# Purane 5 patients ko unki asli ID (1 se 5) par wapas daalta hai.
# Project ke main folder mein rakhiye aur ek baar chalaiye:
#     python restore_old_patients.py

from Database.database import connect_db

old_patients = [
    (1, "Prince Verma", 20, "Male", "7000967326"),
    (2, "Test Patient", 25, "Female", "9165961444"),
    (3, "Shriva Verma", 8, "Female", "9165961444"),
    (4, "Shruti Verma", 28, "Female", "8085961888"),
    (5, "Sneha Verma", 22, "Female", "7000437457"),
]

conn = connect_db()
cursor = conn.cursor()

added = 0
for p in old_patients:
    # INSERT OR IGNORE: agar ye ID pehle se hai toh chhod do, error mat do
    cursor.execute(
        "INSERT OR IGNORE INTO patients (id, name, age, gender, phone) VALUES (?, ?, ?, ?, ?)",
        p
    )
    added += cursor.rowcount

conn.commit()
conn.close()

print(f"{added} patients wapas add hue (ID 1-5)")