# 🏥 C2D Hospital Management System

**C2D Hospital — "Connect To Doctor"**

A desktop application to manage the daily work of a hospital — patients, doctors, appointments and billing — built with **Python, CustomTkinter and SQLite**.

This project was made as the **MCA Minor Project** (3rd Semester) at **GGITS, Jabalpur** (RGPV).

---

## ✨ Features

### 🔐 Login, Sign-up & Logout
- Secure login for hospital staff
- **Sign-up** — new users can create their own account
- **Logout** — returns to the login screen without closing the app
- Passwords are never stored as plain text; they are saved as a **salted hash (PBKDF2-SHA256)**

### 📊 Dashboard
- Summary cards: Total Patients, Total Doctors, Today's Appointments, Upcoming Appointments, Revenue Collected, Pending Payments
- Charts (Matplotlib): appointment status, doctors by specialization, daily revenue, patient age & gender groups
- List of today's appointments

### 🧑‍🤝‍🧑 Patients
- Add new patients (name, age, gender, phone)
- Search patients
- Update or delete patient records

### 👨‍⚕️ Doctors
- Add doctors with specialization, phone and consultation fee
- Search, update and delete doctors

### 📅 Appointments
- Book an appointment for a patient with a doctor on a date and time
- **Prevents double booking** — the same doctor cannot be booked twice in one time slot
- Update status: Scheduled / Completed / Cancelled

### 💳 Billing
- Generate bills with consultation fee, medicine charges and lab charges
- Mark bills as Paid / Unpaid with payment mode
- Bill receipt is saved as a text file in the `receipts` folder
- Billing summary (total, paid and pending amounts)

### ⚙️ Settings
- Edit hospital details (name, address, phone) that are printed on receipts
- Change password
- **Backup** the full database and **restore** it later

---

## 🛠️ Tech Stack

| Part | Technology |
|---|---|
| Language | Python 3 |
| GUI | CustomTkinter (modern Tkinter) |
| Database | SQLite |
| Charts | Matplotlib |
| Password security | hashlib (PBKDF2 with salt) |

---

## 📁 Project Structure

```
C2D_MANAGEMENT_SYSTEM/
│
├── main.py                 # App starts here: login & sign-up screen
├── dashboard.py            # Sidebar menu, page switching and logout
├── set_admin.py            # Set or reset the admin account
├── hospital.db             # SQLite database
│
├── Database/
│   └── database.py         # All database functions (tables, add, search, update, delete)
│
├── Pages/
│   ├── dashboard_home.py   # Dashboard cards and charts
│   ├── patients.py         # Add and search patients
│   ├── update_delete.py    # Update / delete patient
│   ├── doctors.py          # Doctors module
│   ├── appointments.py     # Appointments module
│   ├── billing.py          # Billing module
│   ├── settings.py         # Settings, password, backup & restore
│   └── signup.py           # Sign-up window
│
├── receipts/               # Saved bill receipts
└── backups/                # Database backups
```

---

## ▶️ How to Run

1. Install **Python 3** (3.10 or newer).
2. Download or clone this repository:
   ```bash
   git clone https://github.com/Snehaverma0909/Hospital_Management_system.git
   ```
3. Open the project folder:
   ```bash
   cd Hospital_Management_system/C2D_MANAGEMENT_SYSTEM
   ```
4. Install the required libraries:
   ```bash
   pip install customtkinter matplotlib
   ```
5. Run the application:
   ```bash
   python main.py
   ```
6. On the login screen, click **"New user? Create an account"** to sign up, then log in with your new username and password.

---

## 🗄️ Database Tables

| Table | What it stores |
|---|---|
| `patients` | Patient details |
| `doctors` | Doctor details, specialization and fee |
| `appointments` | Patient–doctor bookings with date, time and status |
| `bills` | Charges, total amount, payment status and mode |
| `settings` | Hospital name, address and phone |
| `admin` | Login accounts (username + password hash) |

---

## 🚀 Future Scope

- Separate roles for Admin, Doctor and Receptionist
- Admin approval for new sign-ups
- Reports module (monthly patients, revenue reports)
- Printable PDF bills
- Email / SMS reminders for appointments
- Online version (web application)

---

## 👩‍💻 Developer

**Sneha Verma**
MCA, 3rd Semester — GGITS, Jabalpur

GitHub: [Snehaverma0909](https://github.com/Snehaverma0909)
