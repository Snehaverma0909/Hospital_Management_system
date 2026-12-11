import os
import customtkinter as ctk
from tkinter import messagebox, filedialog
from Database.database import (
    create_settings_tables, get_setting, save_setting,
    get_admin_username, change_admin_password,
    backup_database, restore_database, get_table_counts
)

NAVY = "#123B5D"
BLUE = "#1685B8"
GREEN = "#2E7D32"
RED = "#C62828"


def section(parent, title):
    frame = ctk.CTkFrame(parent, fg_color="white", corner_radius=15)
    frame.pack(padx=40, pady=10, fill="x")
    ctk.CTkLabel(frame, text=title, font=("Arial", 20, "bold"),
                 text_color=NAVY).pack(pady=(12, 8))
    return frame


def labeled_entry(parent, label, value="", show=None):
    row = ctk.CTkFrame(parent, fg_color="transparent")
    row.pack(pady=4)
    ctk.CTkLabel(row, text=label, width=160, anchor="w",
                 font=("Arial", 14)).pack(side="left")
    entry = ctk.CTkEntry(row, width=280, height=35, show=show)
    entry.insert(0, value)
    entry.pack(side="left")
    return entry


def show_settings(app):

    create_settings_tables()

    page = ctk.CTkScrollableFrame(app, fg_color="transparent")
    page.pack(fill="both", expand=True)
    app = page

    # ---------------- Header ----------------
    header = ctk.CTkFrame(app, fg_color=NAVY, height=80)
    header.pack(fill="x")
    ctk.CTkLabel(header, text="Settings", font=("Arial", 26, "bold"),
                 text_color="white").pack(pady=20)

    # ---------------- 1. Hospital Details ----------------
    info = section(app, "Hospital Details")
    ctk.CTkLabel(info, text="Ye details bill ki receipt par chhapti hain",
                 font=("Arial", 12), text_color="gray40").pack()

    name_entry = labeled_entry(info, "Hospital Name", get_setting("hospital_name", "C2D Hospital"))
    address_entry = labeled_entry(info, "Address", get_setting("hospital_address"))
    phone_entry = labeled_entry(info, "Phone", get_setting("hospital_phone"))

    def save_details():
        name = name_entry.get().strip()
        phone = phone_entry.get().strip()
        if not name:
            messagebox.showwarning("Warning", "Hospital ka naam khaali nahi ho sakta")
            return
        if phone and not phone.replace("-", "").replace(" ", "").isdigit():
            messagebox.showwarning("Warning", "Phone mein sirf number daaliye")
            return
        save_setting("hospital_name", name)
        save_setting("hospital_address", address_entry.get().strip())
        save_setting("hospital_phone", phone)
        messagebox.showinfo("Saved", "Hospital details save ho gayi")

    ctk.CTkButton(info, text="Save Details", width=160, height=38, fg_color=BLUE,
                  command=save_details).pack(pady=(8, 15))

    # ---------------- 2. Change Password ----------------
    pw = section(app, "Change Admin Password")

    user_entry = labeled_entry(pw, "Username", get_admin_username())
    old_entry = labeled_entry(pw, "Current Password", show="*")
    new_entry = labeled_entry(pw, "New Password", show="*")
    confirm_entry = labeled_entry(pw, "Confirm Password", show="*")

    def toggle_show():
        mode = "" if show_var.get() else "*"
        for e in (old_entry, new_entry, confirm_entry):
            e.configure(show=mode)

    show_var = ctk.BooleanVar(value=False)
    ctk.CTkCheckBox(pw, text="Password dikhaiye", variable=show_var,
                    command=toggle_show).pack(pady=4)

    def update_password():
        username = user_entry.get().strip()
        old = old_entry.get()
        new = new_entry.get()
        confirm = confirm_entry.get()

        if not all([username, old, new, confirm]):
            messagebox.showwarning("Warning", "Saari fields bhariye")
            return
        if len(new) < 6:
            messagebox.showwarning("Warning", "Naya password kam se kam 6 characters ka ho")
            return
        if new != confirm:
            messagebox.showwarning("Warning", "New aur Confirm password match nahi kar rahe")
            return
        if new == old:
            messagebox.showwarning("Warning", "Naya password purane se alag hona chahiye")
            return

        if change_admin_password(username, old, new):
            messagebox.showinfo("Success", "Password badal gaya")
            for e in (old_entry, new_entry, confirm_entry):
                e.delete(0, "end")
        else:
            messagebox.showerror("Error", "Username ya current password galat hai")

    ctk.CTkButton(pw, text="Update Password", width=160, height=38,
                  fg_color=GREEN, hover_color="#1B5E20",
                  command=update_password).pack(pady=(8, 15))

    # ---------------- 3. Backup & Restore ----------------
    bk = section(app, "Backup & Restore")
    ctk.CTkLabel(
        bk,
        text="Backup se poore database (patients, doctors, appointments, bills) ki copy banti hai.\n"
             "Kuch galti se delete ho jaaye toh Restore se wapas la sakte hain.",
        font=("Arial", 12), text_color="gray40", justify="center"
    ).pack(pady=(0, 8))

    last_label = ctk.CTkLabel(bk, text="", font=("Arial", 12), text_color=GREEN,
                              wraplength=500)
    last_label.pack()

    def make_backup():
        try:
            path = backup_database()
        except Exception as e:
            messagebox.showerror("Error", f"Backup nahi ban paya:\n{e}")
            return
        last_label.configure(text=f"Last backup: {path}")
        messagebox.showinfo("Backup Ready", f"Backup ban gaya:\n{path}")

    def restore_backup():
        folder = os.path.abspath("backups")
        path = filedialog.askopenfilename(
            title="Backup file chuniye",
            initialdir=folder if os.path.isdir(folder) else os.getcwd(),
            filetypes=[("Database backup", "*.db")]
        )
        if not path:
            return
        if not messagebox.askyesno(
                "Confirm Restore",
                "Abhi ka saara data is backup se BADAL jayega.\n"
                "Pehle abhi ka backup bana lena behtar hai.\n\nRestore karein?"):
            return
        try:
            restore_database(path)
        except Exception as e:
            messagebox.showerror("Error", f"Restore nahi ho paya:\n{e}")
            return
        messagebox.showinfo("Restored", "Data restore ho gaya.\nApp band karke dobara kholiye.")

    btn_row = ctk.CTkFrame(bk, fg_color="transparent")
    btn_row.pack(pady=(8, 15))
    ctk.CTkButton(btn_row, text="Create Backup", width=160, height=38, fg_color=BLUE,
                  command=make_backup).pack(side="left", padx=5)
    ctk.CTkButton(btn_row, text="Restore Backup", width=160, height=38,
                  fg_color=RED, hover_color="#8E0000",
                  command=restore_backup).pack(side="left", padx=5)

    # ---------------- 4. About ----------------
    about = section(app, "About Project")
    counts = get_table_counts()
    lines = [
        "C2D Hospital Management System",
        "Language: Python  |  GUI: CustomTkinter  |  Database: SQLite  |  Charts: Matplotlib",
        "",
        f"Records: {counts['patients']} Patients  |  {counts['doctors']} Doctors  |  "
        f"{counts['appointments']} Appointments  |  {counts['bills']} Bills",
    ]
    ctk.CTkLabel(about, text="\n".join(lines), font=("Arial", 14),
                 text_color=NAVY, justify="center").pack(pady=(0, 15))