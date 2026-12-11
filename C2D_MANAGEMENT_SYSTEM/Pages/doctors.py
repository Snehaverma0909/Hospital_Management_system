import customtkinter as ctk
from tkinter import messagebox, ttk
from Database.database import (
    create_doctors_table, add_doctor, get_doctors, search_doctors,
    get_doctor_by_id, update_doctor, delete_doctor
)

SPECIALIZATIONS = [
    "General Physician", "Cardiologist", "Orthopedic", "Pediatrician",
    "Gynecologist", "Dermatologist", "ENT", "Neurologist", "Dentist"
]
SPEC_PLACEHOLDER = "Select Specialization"


def show_doctors(app):

    # Table na ho toh bana do (pehli baar chalne par)
    create_doctors_table()

    # Poora page scrollable, taaki chhoti screen par bhi form ke buttons dikhein
    page = ctk.CTkScrollableFrame(app, fg_color="transparent")
    page.pack(fill="both", expand=True)
    app = page

    # ---------------- Doctor Records Section ----------------
    ctk.CTkLabel(
        app,
        text="Registered Doctors",
        font=("Arial", 24, "bold"),
        text_color="#123B5D"
    ).pack(pady=20)

    # Search Section
    search_frame = ctk.CTkFrame(app, fg_color="transparent")
    search_frame.pack(pady=10)

    search_entry = ctk.CTkEntry(
        search_frame,
        placeholder_text="Search by Name, Specialization or ID",
        width=300
    )
    search_entry.pack(side="left", padx=10)

    # ---------------- Doctors Table ----------------
    style = ttk.Style()
    style.theme_use("clam")
    style.configure(
        "Doctors.Treeview",
        font=("Arial", 12),
        rowheight=32,
        background="white",
        fieldbackground="white",
        foreground="#123B5D",
        borderwidth=0
    )
    style.configure(
        "Doctors.Treeview.Heading",
        font=("Arial", 12, "bold"),
        background="#123B5D",
        foreground="white",
        relief="flat",
        padding=6
    )
    style.map("Doctors.Treeview.Heading", background=[("active", "#1685B8")])
    style.map("Doctors.Treeview", background=[("selected", "#1685B8")],
              foreground=[("selected", "white")])

    count_label = ctk.CTkLabel(
        app, text="", font=("Arial", 14, "bold"), text_color="#123B5D"
    )
    count_label.pack(pady=(5, 0))

    ctk.CTkLabel(
        app,
        text="(Kisi row par double-click karein, uski details neeche form mein aa jaayengi)",
        font=("Arial", 12),
        text_color="gray40"
    ).pack(pady=(0, 5))

    table_frame = ctk.CTkFrame(app, fg_color="white", corner_radius=10)
    table_frame.pack(fill="x", padx=40, pady=(0, 15))

    columns = ("id", "name", "specialization", "phone", "fee")
    tree = ttk.Treeview(
        table_frame,
        columns=columns,
        show="headings",
        height=10,
        style="Doctors.Treeview"
    )

    tree.heading("id", text="ID")
    tree.heading("name", text="Doctor Name")
    tree.heading("specialization", text="Specialization")
    tree.heading("phone", text="Phone Number")
    tree.heading("fee", text="Fee (Rs.)")

    tree.column("id", width=60, anchor="center")
    tree.column("name", width=230, anchor="w")
    tree.column("specialization", width=180, anchor="w")
    tree.column("phone", width=160, anchor="center")
    tree.column("fee", width=100, anchor="center")

    # Ek row white, ek row halki blue
    tree.tag_configure("even", background="white")
    tree.tag_configure("odd", background="#EAF4FB")

    scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scrollbar.set)

    tree.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=10)
    scrollbar.pack(side="right", fill="y", padx=(0, 10), pady=10)

    # Mouse wheel table ke upar ho toh sirf table scroll ho, poora page nahi
    def table_scroll(event):
        tree.yview_scroll(int(-1 * (event.delta / 120)), "units")
        return "break"

    tree.bind("<MouseWheel>", table_scroll)

    def display_doctors(doctor_records):
        tree.delete(*tree.get_children())

        for i, doctor in enumerate(doctor_records):
            tag = "even" if i % 2 == 0 else "odd"
            tree.insert(
                "", "end",
                values=(doctor[0], f"Dr. {doctor[1]}", doctor[2], doctor[3], doctor[4]),
                tags=(tag,)
            )

        if doctor_records:
            count_label.configure(text=f"Total Doctors: {len(doctor_records)}")
        else:
            count_label.configure(text="No Doctor Found")

    def refresh_list():
        display_doctors(get_doctors())

    def search_doctor():
        keyword = search_entry.get().strip()
        if keyword:
            display_doctors(search_doctors(keyword))
        else:
            refresh_list()

    ctk.CTkButton(
        search_frame,
        text="Search",
        command=search_doctor
    ).pack(side="left")

    # ---------------- Header ----------------
    header = ctk.CTkFrame(app, fg_color="#123B5D", height=80)
    header.pack(fill="x")

    ctk.CTkLabel(
        header,
        text="Doctor Management",
        font=("Arial", 26, "bold"),
        text_color="white"
    ).pack(pady=20)

    # ---------------- Form ----------------
    form = ctk.CTkFrame(app, fg_color="white", corner_radius=15)
    form.pack(padx=40, pady=10, fill="x")

    ctk.CTkLabel(
        form,
        text="Add / Update Doctor",
        font=("Arial", 22, "bold"),
        text_color="#123B5D"
    ).pack(pady=(10, 8))

    # ID row (sirf Update / Delete ke liye)
    id_row = ctk.CTkFrame(form, fg_color="transparent")
    id_row.pack(pady=5)

    id_entry = ctk.CTkEntry(
        id_row, placeholder_text="Doctor ID (Update / Delete ke liye)", width=235, height=35
    )
    id_entry.pack(side="left", padx=(0, 5))

    name_entry = ctk.CTkEntry(
        form, placeholder_text="Doctor Name", width=350, height=35
    )
    name_entry.pack(pady=5)

    spec_box = ctk.CTkComboBox(
        form, values=SPECIALIZATIONS, width=350, height=35
    )
    spec_box.set(SPEC_PLACEHOLDER)
    spec_box.pack(pady=5)

    phone_entry = ctk.CTkEntry(
        form, placeholder_text="Phone Number", width=350, height=35
    )
    phone_entry.pack(pady=5)

    fee_entry = ctk.CTkEntry(
        form, placeholder_text="Consultation Fee (Rs.)", width=350, height=35
    )
    fee_entry.pack(pady=5)

    # ---------------- Helper functions ----------------
    def clear_form():
        id_entry.delete(0, "end")
        name_entry.delete(0, "end")
        phone_entry.delete(0, "end")
        fee_entry.delete(0, "end")
        spec_box.set(SPEC_PLACEHOLDER)

    def get_id():
        doctor_id = id_entry.get().strip()
        if not doctor_id.isdigit():
            messagebox.showwarning("Warning", "Pehle sahi Doctor ID daaliye")
            return None
        return int(doctor_id)

    def get_form_data():
        name = name_entry.get().strip()
        specialization = spec_box.get().strip()
        phone = phone_entry.get().strip()
        fee = fee_entry.get().strip()

        if not name or not phone or not fee or specialization in ("", SPEC_PLACEHOLDER):
            messagebox.showwarning("Warning", "Please fill all fields")
            return None
        if not (phone.isdigit() and len(phone) == 10):
            messagebox.showwarning("Warning", "Phone number 10 digits ka hona chahiye")
            return None
        if not fee.isdigit():
            messagebox.showwarning("Warning", "Fee sirf number mein daaliye")
            return None

        return name, specialization, phone, int(fee)

    # ---------------- Button actions ----------------
    def save_doctor():
        data = get_form_data()
        if data is None:
            return
        add_doctor(*data)
        messagebox.showinfo("Success", "Doctor added successfully!")
        clear_form()
        refresh_list()

    def load_doctor():
        doctor_id = get_id()
        if doctor_id is None:
            return
        doctor = get_doctor_by_id(doctor_id)
        if doctor is None:
            messagebox.showinfo("Not Found", f"ID {doctor_id} ka koi doctor nahi mila")
            return
        name_entry.delete(0, "end")
        phone_entry.delete(0, "end")
        fee_entry.delete(0, "end")
        name_entry.insert(0, doctor[1])
        spec_box.set(doctor[2])
        phone_entry.insert(0, doctor[3])
        fee_entry.insert(0, str(doctor[4]))

    def update_doctor_details():
        doctor_id = get_id()
        if doctor_id is None:
            return
        data = get_form_data()
        if data is None:
            return
        if update_doctor(doctor_id, *data):
            messagebox.showinfo("Success", "Doctor details updated!")
            refresh_list()
        else:
            messagebox.showerror("Error", f"ID {doctor_id} ka koi doctor nahi mila")

    def delete_doctor_record():
        doctor_id = get_id()
        if doctor_id is None:
            return
        if not messagebox.askyesno("Confirm", f"Kya aap Doctor ID {doctor_id} delete karna chahti hain?"):
            return
        if delete_doctor(doctor_id):
            messagebox.showinfo("Deleted", "Doctor record deleted")
            clear_form()
            refresh_list()
        else:
            messagebox.showerror("Error", f"ID {doctor_id} ka koi doctor nahi mila")

    # ---------------- Buttons ----------------
    ctk.CTkButton(
        id_row, text="Load", width=110, height=35,
        fg_color="#123B5D", command=load_doctor
    ).pack(side="left")

    btn_row = ctk.CTkFrame(form, fg_color="transparent")
    btn_row.pack(pady=(10, 15))

    ctk.CTkButton(btn_row, text="Save New", width=100, height=40,
                  fg_color="#1685B8", command=save_doctor).pack(side="left", padx=5)
    ctk.CTkButton(btn_row, text="Update", width=100, height=40,
                  fg_color="#2E7D32", hover_color="#1B5E20",
                  command=update_doctor_details).pack(side="left", padx=5)
    ctk.CTkButton(btn_row, text="Delete", width=100, height=40,
                  fg_color="#C62828", hover_color="#8E0000",
                  command=delete_doctor_record).pack(side="left", padx=5)
    ctk.CTkButton(btn_row, text="Clear", width=100, height=40,
                  fg_color="gray50", hover_color="gray35",
                  command=clear_form).pack(side="left", padx=5)

    # Table ki row par double-click: us doctor ki details form mein
    def on_row_double_click(event):
        selected = tree.focus()
        if not selected:
            return
        doctor_id = tree.item(selected, "values")[0]
        id_entry.delete(0, "end")
        id_entry.insert(0, str(doctor_id))
        load_doctor()

    tree.bind("<Double-1>", on_row_double_click)

    # Shuru mein saare doctors dikhao
    refresh_list()
    

