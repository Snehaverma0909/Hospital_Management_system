# 35 sample appointments add karta hai.
# Project ke main folder mein rakhiye aur SIRF EK BAAR chalaiye:
#     python add_sample_appointments.py

import random
from datetime import date, timedelta
from Database.database import (
    connect_db, get_patients, get_doctors, is_slot_booked,
    create_doctors_table, create_appointments_table
)

TOTAL = 35
TIME_SLOTS = [
    "09:00 AM", "09:30 AM", "10:00 AM", "10:30 AM", "11:00 AM", "11:30 AM",
    "12:00 PM", "12:30 PM", "02:00 PM", "02:30 PM", "03:00 PM", "03:30 PM",
    "04:00 PM", "04:30 PM", "05:00 PM", "05:30 PM"
]

random.seed(42)  # har baar same data bane

create_doctors_table()
create_appointments_table()

patient_ids = [p[0] for p in get_patients()]
doctor_ids = [d[0] for d in get_doctors()]

if not patient_ids or not doctor_ids:
    print("Pehle kuch patients aur doctors add kijiye.")
    raise SystemExit

today = date.today()
used_slots = set()
rows = []

while len(rows) < TOTAL:
    # Pichhle 20 din se agle 15 din ke beech ki date
    appt_date = today + timedelta(days=random.randint(-20, 15))
    doctor_id = random.choice(doctor_ids)
    appt_time = random.choice(TIME_SLOTS)

    slot = (doctor_id, appt_date, appt_time)
    if slot in used_slots or is_slot_booked(doctor_id, appt_date.strftime("%Y-%m-%d"), appt_time):
        continue  # same doctor + date + time dobara nahi
    used_slots.add(slot)

    # Purani date: zyadatar Completed, kuch Cancelled
    # Aaj ya aage ki date: zyadatar Scheduled, kuch Cancelled
    if appt_date < today:
        status = "Completed" if random.random() < 0.85 else "Cancelled"
    else:
        status = "Scheduled" if random.random() < 0.9 else "Cancelled"

    rows.append((random.choice(patient_ids), doctor_id,
                 appt_date.strftime("%Y-%m-%d"), appt_time, status))

rows.sort(key=lambda r: (r[2], r[3]))  # date ke order mein

conn = connect_db()
cursor = conn.cursor()
cursor.executemany("""
    INSERT INTO appointments (patient_id, doctor_id, appt_date, appt_time, status)
    VALUES (?, ?, ?, ?, ?)
""", rows)
conn.commit()
conn.close()

done = sum(1 for r in rows if r[4] == "Completed")
sched = sum(1 for r in rows if r[4] == "Scheduled")
canc = sum(1 for r in rows if r[4] == "Cancelled")
print(f"{TOTAL} appointments added!  Completed: {done} | Scheduled: {sched} | Cancelled: {canc}")
