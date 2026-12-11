import calendar
import customtkinter as ctk
from tkinter import messagebox, ttk
from datetime import datetime, date
from Database.database import connect_db
from Database.database import (
    get_patients, get_doctors, create_doctors_table, create_appointments_table,
    add_appointment, is_slot_booked, get_appointments, search_appointments,
    update_appointment_status
)

TIME_SLOTS = [
    "09:00 AM", "09:30 AM", "10:00 AM", "10:30 AM", "11:00 AM", "11:30 AM",
    "12:00 PM", "12:30 PM", "02:00 PM", "02:30 PM", "03:00 PM", "03:30 PM",
    "04:00 PM", "04:30 PM", "05:00 PM", "05:30 PM"
]
PATIENT_PLACEHOLDER = "Select Patient"
DOCTOR_PLACEHOLDER = "Select Doctor"
TIME_PLACEHOLDER = "Select Time"

STATUS_COLORS = {
    "Scheduled": "#1685B8",
    "Completed": "#2E7D32",
    "Cancelled": "#C62828"
}


def open_date_picker(parent, target_entry):
    """Chhota calendar popup. Date par click karte hi entry mein bhar jaati hai."""
    try:
        selected = datetime.strptime(target_entry.get().strip(), "%d-%m-%Y").date()
    except ValueError:
        selected = date.today()

    state = {"year": selected.year, "month": selected.month}

    win = ctk.CTkToplevel(parent)
    win.title("Select Date")
    win.geometry("340x350")
    win.resizable(False, False)
    win.configure(fg_color="#EAF3FA")
    win.lift()
    win.after(100, win.focus_force)
    win.after(150, win.grab_set)

    # Upar: < Month Year >
    top = ctk.CTkFrame(win, fg_color="#123B5D", corner_radius=0)
    top.pack(fill="x")

    grid = ctk.CTkFrame(win, fg_color="transparent")
    grid.pack(padx=10, pady=10)

    def change_month(step):
        month = state["month"] + step
        year = state["year"]
        if month == 0:
            month, year = 12, year - 1
        elif month == 13:
            month, year = 1, year + 1
        state["month"], state["year"] = month, year
        draw()

    def pick(day):
        chosen = date(state["year"], state["month"], day)
        target_entry.delete(0, "end")
        target_entry.insert(0, chosen.strftime("%d-%m-%Y"))
        win.destroy()

    ctk.CTkButton(top, text="<", width=35, fg_color="transparent", hover_color="#24577A",
                  font=("Arial", 16, "bold"),
                  command=lambda: change_month(-1)).pack(side="left", padx=8, pady=8)
    ctk.CTkButton(top, text=">", width=35, fg_color="transparent", hover_color="#24577A",
                  font=("Arial", 16, "bold"),
                  command=lambda: change_month(1)).pack(side="right", padx=8, pady=8)
    title = ctk.CTkLabel(top, text="", font=("Arial", 16, "bold"), text_color="white")
    title.pack(expand=True)

    def draw():
        for widget in grid.winfo_children():
            widget.destroy()

        title.configure(text=f"{calendar.month_name[state['month']]} {state['year']}")

        for col, day_name in enumerate(["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]):
            ctk.CTkLabel(grid, text=day_name, width=40, font=("Arial", 12, "bold"),
                         text_color="#123B5D").grid(row=0, column=col, padx=1, pady=2)

        today = date.today()
        weeks = calendar.monthcalendar(state["year"], state["month"])
        for row, week in enumerate(weeks, start=1):
            for col, day in enumerate(week):
                if day == 0:
                    continue
                this_day = date(state["year"], state["month"], day)
                is_past = this_day < today          # purani date select nahi hogi
                is_today = this_day == today        # aaj ki date neeli
                is_selected = this_day == selected  # chuni hui date par hara border

                ctk.CTkButton(
                    grid, text=str(day), width=40, height=32,
                    fg_color="#1685B8" if is_today else ("gray85" if is_past else "white"),
                    text_color="white" if is_today else "#123B5D",
                    text_color_disabled="gray60",
                    hover_color="#D6EAF8",
                    border_width=2 if is_selected else 1,
                    border_color="#2E7D32" if is_selected else "gray80",
                    state="disabled" if is_past else "normal",
                    command=lambda d=day: pick(d)
                ).grid(row=row, column=col, padx=1, pady=1)

    draw()


def show_appointments(app):

    create_doctors_table()
    create_appointments_table()

    # Poora page scrollable
    page = ctk.CTkScrollableFrame(app, fg_color="transparent")
    page.pack(fill="both", expand=True)
    app = page

    # ---------------- Header ----------------
    header = ctk.CTkFrame(app, fg_color="#123B5D", height=80)
    header.pack(fill="x")

    ctk.CTkLabel(
        header,
        text="Appointment Management",
        font=("Arial", 26, "bold"),
        text_color="white"
    ).pack(pady=20)

    # ---------------- Booking Form ----------------
    form = ctk.CTkFrame(app, fg_color="white", corner_radius=15)
    form.pack(padx=40, pady=10, fill="x")

    ctk.CTkLabel(
        form,
        text="Book New Appointment",
        font=("Arial", 22, "bold"),
        text_color="#123B5D"
    ).pack(pady=(10, 8))

    # Dropdown values: "ID - Name" format, taaki ID nikaal sakein
    patients = get_patients()
    patient_values = [f"{p[0]} - {p[1]}" for p in patients]

    doctors = get_doctors()
    doctor_values = [f"{d[0]} - Dr. {d[1]} ({d[2]})" for d in doctors]

    patient_box = ctk.CTkComboBox(
        form, values=patient_values or ["No patients"], width=350, height=35, state="readonly"
    )
    patient_box.set(PATIENT_PLACEHOLDER)
    patient_box.pack(pady=5)

    doctor_box = ctk.CTkComboBox(
        form, values=doctor_values or ["No doctors"], width=350, height=35, state="readonly"
    )
    doctor_box.set(DOCTOR_PLACEHOLDER)
    doctor_box.pack(pady=5)

    # Date entry + calendar button ek hi line mein
    date_row = ctk.CTkFrame(form, fg_color="transparent")
    date_row.pack(pady=5)

    date_entry = ctk.CTkEntry(
        date_row, placeholder_text="Date (DD-MM-YYYY)", width=235, height=35
    )
    date_entry.insert(0, date.today().strftime("%d-%m-%Y"))
    date_entry.pack(side="left", padx=(0, 5))

    ctk.CTkButton(
        date_row, text="Pick Date", width=110, height=35,
        fg_color="#123B5D", hover_color="#24577A",
        command=lambda: open_date_picker(form, date_entry)
    ).pack(side="left")

    time_box = ctk.CTkComboBox(
        form, values=TIME_SLOTS, width=350, height=35, state="readonly"
    )
    time_box.set(TIME_PLACEHOLDER)
    time_box.pack(pady=5)

    def get_id_from_choice(choice):
        # "5 - Sneha Verma" -> 5
        try:
            return int(choice.split(" - ")[0])
        except ValueError:
            return None

    def clear_form():
        patient_box.set(PATIENT_PLACEHOLDER)
        doctor_box.set(DOCTOR_PLACEHOLDER)
        time_box.set(TIME_PLACEHOLDER)
        date_entry.delete(0, "end")
        date_entry.insert(0, date.today().strftime("%d-%m-%Y"))

    def book_appointment():
        patient_id = get_id_from_choice(patient_box.get())
        doctor_id = get_id_from_choice(doctor_box.get())
        appt_time = time_box.get()
        date_text = date_entry.get().strip()

        if patient_id is None or doctor_id is None or appt_time == TIME_PLACEHOLDER:
            messagebox.showwarning("Warning", "Patient, Doctor aur Time teeno select kijiye")
            return

        try:
            appt_date = datetime.strptime(date_text, "%d-%m-%Y").date()
        except ValueError:
            messagebox.showwarning("Warning", "Date DD-MM-YYYY format mein daaliye (jaise 15-12-2026)")
            return

        if appt_date < date.today():
            messagebox.showwarning("Warning", "Purani date par appointment nahi ban sakta")
            return

        # Database mein YYYY-MM-DD rakhte hain, taaki sorting sahi ho
        date_for_db = appt_date.strftime("%Y-%m-%d")

        if is_slot_booked(doctor_id, date_for_db, appt_time):
            messagebox.showwarning(
                "Slot Booked",
                "Is doctor ka ye time slot pehle se booked hai. Dusra time chuniye."
            )
            return

        add_appointment(patient_id, doctor_id, date_for_db, appt_time)
        messagebox.showinfo("Success", "Appointment booked successfully!")
        clear_form()
        refresh_list()

    btn_row = ctk.CTkFrame(form, fg_color="transparent")
    btn_row.pack(pady=(10, 15))

    ctk.CTkButton(btn_row, text="Book Appointment", width=170, height=40,
                  fg_color="#1685B8", command=book_appointment).pack(side="left", padx=5)
    ctk.CTkButton(btn_row, text="Clear", width=100, height=40,
                  fg_color="gray50", hover_color="gray35",
                  command=clear_form).pack(side="left", padx=5)

    # ---------------- Status change ----------------
    status_frame = ctk.CTkFrame(app, fg_color="white", corner_radius=15)
    status_frame.pack(padx=40, pady=10, fill="x")

    ctk.CTkLabel(
        status_frame,
        text="Update Appointment Status",
        font=("Arial", 18, "bold"),
        text_color="#123B5D"
    ).pack(pady=(10, 5))

    status_row = ctk.CTkFrame(status_frame, fg_color="transparent")
    status_row.pack(pady=(5, 15))

    appt_id_entry = ctk.CTkEntry(status_row, placeholder_text="Appointment ID", width=150, height=35)
    appt_id_entry.pack(side="left", padx=5)

    def get_status_and_date(appt_id):
        # Database se is appointment ka abhi ka status aur date
        conn = connect_db()
        row = conn.execute(
            "SELECT status, appt_date FROM appointments WHERE id = ?", (appt_id,)
        ).fetchone()
        conn.close()
        return row

    def change_status(new_status):
        appt_id = appt_id_entry.get().strip()
        if not appt_id.isdigit():
            messagebox.showwarning("Warning", "Please enter a valid Appointment ID.")
            return

        row = get_status_and_date(int(appt_id))
        if row is None:
            messagebox.showerror("Error", f"Appointment ID {appt_id} not found.")
            return

        current_status, appt_date = row

        # Sirf "Scheduled" appointment ka status badal sakta hai
        if current_status != "Scheduled":
            messagebox.showerror(
                "Error",
                f"This appointment is already {current_status}. Its status cannot be changed."
            )
            return

        # Aage ki date ka appointment "Completed" nahi ho sakta
        if new_status == "Completed" and appt_date > date.today().isoformat():
            messagebox.showerror("Error", "A future appointment cannot be marked as Completed.")
            return

        if new_status == "Cancelled" and not messagebox.askyesno(
                "Confirm", f"Cancel appointment ID {appt_id}?"):
            return

        result = update_appointment_status(int(appt_id), new_status)
        ok = result[0] if isinstance(result, tuple) else result
        if ok:
            messagebox.showinfo("Success", f"Appointment {appt_id}: {new_status}")
            appt_id_entry.delete(0, "end")
            refresh_list()
        else:
            messagebox.showerror("Error", f"Appointment ID {appt_id} not found.")

    ctk.CTkButton(status_row, text="Mark Completed", width=140, height=35,
                  fg_color="#2E7D32", hover_color="#1B5E20",
                  command=lambda: change_status("Completed")).pack(side="left", padx=5)
    ctk.CTkButton(status_row, text="Cancel", width=100, height=35,
                  fg_color="#C62828", hover_color="#8E0000",
                  command=lambda: change_status("Cancelled")).pack(side="left", padx=5)

    # ---------------- Appointment List ----------------
    ctk.CTkLabel(
        app,
        text="All Appointments",
        font=("Arial", 24, "bold"),
        text_color="#123B5D"
    ).pack(pady=(20, 10))

    search_frame = ctk.CTkFrame(app, fg_color="transparent")
    search_frame.pack(pady=5)

    search_entry = ctk.CTkEntry(
        search_frame,
        placeholder_text="Search by Patient, Doctor, Date or Status",
        width=300
    )
    search_entry.pack(side="left", padx=10)

    # ---------------- Appointments Table ----------------
    style = ttk.Style()
    style.theme_use("clam")
    style.configure(
        "Appts.Treeview",
        font=("Arial", 12),
        rowheight=32,
        background="white",
        fieldbackground="white",
        foreground="#123B5D",
        borderwidth=0
    )
    style.configure(
        "Appts.Treeview.Heading",
        font=("Arial", 12, "bold"),
        background="#123B5D",
        foreground="white",
        relief="flat",
        padding=6
    )
    style.map("Appts.Treeview.Heading", background=[("active", "#1685B8")])
    style.map("Appts.Treeview", background=[("selected", "#1685B8")],
              foreground=[("selected", "white")])

    count_label = ctk.CTkLabel(
        app, text="", font=("Arial", 14, "bold"), text_color="#123B5D"
    )
    count_label.pack(pady=(5, 0))

    ctk.CTkLabel(
        app,
        text="(Kisi row par double-click karein, uski ID upar 'Update Appointment Status' mein aa jaayegi)",
        font=("Arial", 12),
        text_color="gray40"
    ).pack(pady=(0, 5))

    table_frame = ctk.CTkFrame(app, fg_color="white", corner_radius=10)
    table_frame.pack(fill="x", padx=30, pady=(0, 20))

    columns = ("id", "patient", "doctor", "specialization", "date", "time", "status")
    tree = ttk.Treeview(
        table_frame,
        columns=columns,
        show="headings",
        height=12,
        style="Appts.Treeview"
    )

    tree.heading("id", text="ID")
    tree.heading("patient", text="Patient Name")
    tree.heading("doctor", text="Doctor Name")
    tree.heading("specialization", text="Specialization")
    tree.heading("date", text="Date")
    tree.heading("time", text="Time")
    tree.heading("status", text="Status")

    tree.column("id", width=50, anchor="center")
    tree.column("patient", width=170, anchor="w")
    tree.column("doctor", width=180, anchor="w")
    tree.column("specialization", width=150, anchor="w")
    tree.column("date", width=110, anchor="center")
    tree.column("time", width=100, anchor="center")
    tree.column("status", width=110, anchor="center")

    # Ek row white, ek row halki blue; status ke hisaab se text ka rang
    tree.tag_configure("even", background="white")
    tree.tag_configure("odd", background="#EAF4FB")
    for status_name, color in STATUS_COLORS.items():
        tree.tag_configure(status_name, foreground=color)

    scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scrollbar.set)

    tree.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=10)
    scrollbar.pack(side="right", fill="y", padx=(0, 10), pady=10)

    # Mouse wheel table ke upar ho toh sirf table scroll ho, poora page nahi
    def table_scroll(event):
        tree.yview_scroll(int(-1 * (event.delta / 120)), "units")
        return "break"

    tree.bind("<MouseWheel>", table_scroll)

    # Row par double-click: uski ID status wale box mein
    def on_row_double_click(event):
        selected = tree.focus()
        if not selected:
            return
        appt_id = tree.item(selected, "values")[0]
        appt_id_entry.delete(0, "end")
        appt_id_entry.insert(0, str(appt_id))

    tree.bind("<Double-1>", on_row_double_click)

    def display_appointments(records):
        tree.delete(*tree.get_children())

        counts = {"Scheduled": 0, "Completed": 0, "Cancelled": 0}
        for i, a in enumerate(records):
            # a = (id, patient_name, doctor_name, specialization, date, time, status)
            show_date = datetime.strptime(a[4], "%Y-%m-%d").strftime("%d-%m-%Y")
            stripe = "even" if i % 2 == 0 else "odd"
            tree.insert(
                "", "end",
                values=(a[0], a[1], f"Dr. {a[2]}", a[3], show_date, a[5], a[6]),
                tags=(stripe, a[6])
            )
            if a[6] in counts:
                counts[a[6]] += 1

        if records:
            count_label.configure(
                text=f"Total: {len(records)}   |   Scheduled: {counts['Scheduled']}   |   "
                     f"Completed: {counts['Completed']}   |   Cancelled: {counts['Cancelled']}"
            )
        else:
            count_label.configure(text="No Appointment Found")

    def refresh_list():
        display_appointments(get_appointments())

    def search_appointment():
        keyword = search_entry.get().strip()
        # User DD-MM-YYYY likhe toh database wale YYYY-MM-DD format mein badal do
        try:
            keyword = datetime.strptime(keyword, "%d-%m-%Y").strftime("%Y-%m-%d")
        except ValueError:
            pass
        if keyword:
            display_appointments(search_appointments(keyword))
        else:
            refresh_list()

    ctk.CTkButton(
        search_frame,
        text="Search",
        command=search_appointment
    ).pack(side="left")

    refresh_list()
    