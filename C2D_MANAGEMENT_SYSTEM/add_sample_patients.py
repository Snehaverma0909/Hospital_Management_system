# 120 sample patients add karta hai.
# Project ke main folder mein rakhiye aur SIRF EK BAAR chalaiye:
#     python add_sample_patients.py

import random
from Database.database import add_patient

TOTAL = 120
random.seed(7)  # har baar same data bane

MALE_NAMES = [
    "Aarav", "Rohan", "Vivek", "Ankit", "Rahul", "Saurabh", "Aditya", "Harsh",
    "Kunal", "Nitin", "Ravi", "Suresh", "Mahesh", "Ramesh", "Gaurav", "Abhishek",
    "Pankaj", "Vishal", "Akash", "Yash", "Arjun", "Karan", "Mohit", "Deepak",
    "Ajay", "Vinod", "Shivam", "Ayush", "Prakash", "Dinesh"
]
FEMALE_NAMES = [
    "Ananya", "Priya", "Pooja", "Neha", "Kavya", "Riya", "Sakshi", "Shreya",
    "Anjali", "Divya", "Nidhi", "Swati", "Megha", "Komal", "Payal", "Aarti",
    "Sunita", "Rekha", "Seema", "Kiran", "Isha", "Tanvi", "Muskan", "Khushi",
    "Simran", "Jyoti", "Preeti", "Shalini", "Radhika", "Bhavna"
]
SURNAMES = [
    "Sharma", "Verma", "Gupta", "Patel", "Tiwari", "Mishra", "Dubey", "Jain",
    "Singh", "Yadav", "Chouhan", "Thakur", "Soni", "Agrawal", "Saxena",
    "Pandey", "Shukla", "Rajput", "Namdev", "Sahu", "Kushwaha", "Shrivastava"
]

used_names = set()
used_phones = set()
count = 0

while count < TOTAL:
    gender = random.choice(["Male", "Female"])
    first = random.choice(MALE_NAMES if gender == "Male" else FEMALE_NAMES)
    name = f"{first} {random.choice(SURNAMES)}"
    if name in used_names:
        continue

    # Age: bachche, jawaan aur buzurg sab mile
    age = random.choice([
        random.randint(1, 14),
        random.randint(15, 40),
        random.randint(15, 40),
        random.randint(41, 60),
        random.randint(61, 85),
    ])

    phone = str(random.choice([6, 7, 8, 9])) + "".join(str(random.randint(0, 9)) for _ in range(9))
    if phone in used_phones:
        continue

    add_patient(name, age, gender, phone)
    used_names.add(name)
    used_phones.add(phone)
    count += 1

print(f"{TOTAL} patients added!")
