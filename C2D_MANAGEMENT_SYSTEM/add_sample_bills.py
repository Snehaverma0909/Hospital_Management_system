# Completed appointments ke liye sample bills banata hai.
# Pehle add_sample_appointments.py chal chuki honi chahiye.
# Project ke main folder mein rakhiye aur SIRF EK BAAR chalaiye:
#     python add_sample_bills.py

import random
from Database.database import (
    create_bills_table, get_unbilled_appointments, add_bill
)

random.seed(11)
create_bills_table()

appointments = get_unbilled_appointments()
if not appointments:
    print("Koi completed appointment nahi mila. Pehle add_sample_appointments.py chalaiye.")
    raise SystemExit

count = 0
for appt_id, patient, doctor, fee, appt_date in appointments:
    medicine = random.choice([0, 0, 150, 250, 400, 650, 900, 1200])
    lab = random.choice([0, 0, 0, 300, 500, 800, 1500])
    other = random.choice([0, 0, 0, 50, 100, 200])
    subtotal = fee + medicine + lab + other
    discount = random.choice([0, 0, 0, 0, 50, 100, round(subtotal * 0.1)])
    total = subtotal - discount

    # Zyadatar bill paid, kuch pending
    if random.random() < 0.8:
        status, mode = "Paid", random.choice(["Cash", "UPI", "UPI", "Card"])
    else:
        status, mode = "Unpaid", None

    # Bill appointment wale din hi bana
    add_bill(appt_id, fee, medicine, lab, other, discount, total, status, mode, appt_date)
    count += 1

print(f"{count} bills added!")
