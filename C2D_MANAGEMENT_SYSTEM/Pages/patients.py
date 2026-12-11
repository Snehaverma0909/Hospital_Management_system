import customtkinter as ctk
from tkinter import messagebox, ttk
from Database.database import add_patient, get_patients, search_patients


def show_patients(app):

    # Poora page scrollable (mouse wheel se upar-neeche)
    page = ctk.CTkScrollableFrame(app, fg_color="transparent")
    page.pack(fill="both", expand=True)
    app = page

    # Patient Records Section
    records = get_patients()

    ctk.CTkLabel(
        app,
        text="Registered Patients",
        font=("Arial", 24, "bold"),
        text_color="#123B5D"
    ).pack(pady=20)

    # Search Section
    search_frame = ctk.CTkFrame(app, fg_color="transparent")
    search_frame.pack(pady=10)

    search_entry = ctk.CTkEntry(
        search_frame,
        placeholder_text="Search by Patient Name or ID",
        width=300
    )
    search_entry.pack(side="left", padx=10)

    # ---------------- Patients Table ----------------
    style = ttk.Style()
    style.theme_use("clam")
    style.configure(
        "Patients.Treeview",
        font=("Arial", 12),
        rowheight=32,
        background="white",
        fieldbackground="white",
        foreground="#123B5D",
        borderwidth=0
    )
    style.configure(
        "Patients.Treeview.Heading",
        font=("Arial", 12, "bold"),
        background="#123B5D",
        foreground="white",
        relief="flat",
        padding=6
    )
    style.map("Patients.Treeview.Heading", background=[("active", "#1685B8")])
    style.map("Patients.Treeview", background=[("selected", "#1685B8")],
              foreground=[("selected", "white")])

    count_label = ctk.CTkLabel(
        app, text="", font=("Arial", 14, "bold"), text_color="#123B5D"
    )
    count_label.pack(pady=(5, 5))

    table_frame = ctk.CTkFrame(app, fg_color="white", corner_radius=10)
    table_frame.pack(fill="x", padx=40, pady=(0, 10))

    columns = ("id", "name", "age", "gender", "phone")
    tree = ttk.Treeview(
        table_frame,
        columns=columns,
        show="headings",
        height=12,
        style="Patients.Treeview"
    )

    tree.heading("id", text="ID")
    tree.heading("name", text="Patient Name")
    tree.heading("age", text="Age")
    tree.heading("gender", text="Gender")
    tree.heading("phone", text="Phone Number")

    tree.column("id", width=70, anchor="center")
    tree.column("name", width=260, anchor="w")
    tree.column("age", width=80, anchor="center")
    tree.column("gender", width=120, anchor="center")
    tree.column("phone", width=180, anchor="center")

    # Ek row white, ek row halki blue (padhne mein aasaan)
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

    def display_patients(patient_records):
        tree.delete(*tree.get_children())

        for i, patient in enumerate(patient_records):
            tag = "even" if i % 2 == 0 else "odd"
            tree.insert("", "end", values=patient[:5], tags=(tag,))

        if patient_records:
            count_label.configure(text=f"Total Patients: {len(patient_records)}")
        else:
            count_label.configure(text="No Patient Found")

    def search_patient():
        keyword = search_entry.get().strip()

        if keyword:
            results = search_patients(keyword)
        else:
            results = get_patients()

        display_patients(results)

    ctk.CTkButton(
        search_frame,
        text="Search",
        command=search_patient
    ).pack(side="left")

    display_patients(records)

    # Header
    header = ctk.CTkFrame(app, fg_color="#123B5D", height=80)
    header.pack(fill="x", pady=(20, 0))

    ctk.CTkLabel(
        header,
        text="Patient Management",
        font=("Arial", 26, "bold"),
        text_color="white"
    ).pack(pady=20)

    # Registration Form
    form = ctk.CTkFrame(app, fg_color="white", corner_radius=15)
    form.pack(padx=40, pady=10, fill="x")

    ctk.CTkLabel(
        form,
        text="Register New Patient",
        font=("Arial", 22, "bold"),
        text_color="#123B5D"
    ).pack(pady=(10, 8))

    name_entry = ctk.CTkEntry(
        form, placeholder_text="Patient Name", width=350, height=35
    )
    name_entry.pack(pady=5)

    age_entry = ctk.CTkEntry(
        form, placeholder_text="Age", width=350, height=35
    )
    age_entry.pack(pady=5)

    gender_entry = ctk.CTkEntry(
        form, placeholder_text="Gender", width=350, height=35
    )
    gender_entry.pack(pady=5)

    phone_entry = ctk.CTkEntry(
        form, placeholder_text="Phone Number", width=350, height=35
    )
    phone_entry.pack(pady=5)

    def save_patient():
        name = name_entry.get()
        age = age_entry.get()
        gender = gender_entry.get()
        phone = phone_entry.get()

        if not all([name, age, gender, phone]):
            messagebox.showwarning("Warning", "Please fill all fields")
            return

        if not age.isdigit():
            messagebox.showwarning("Warning", "Enter valid age")
            return

        add_patient(name, int(age), gender, phone)

        messagebox.showinfo(
            "Success",
            "Patient details received successfully!"
        )

        name_entry.delete(0, "end")
        age_entry.delete(0, "end")
        gender_entry.delete(0, "end")
        phone_entry.delete(0, "end")

        # Naya patient turant list mein dikhe
        display_patients(get_patients())

    ctk.CTkButton(
        form,
        text="Save Patient",
        width=200,
        height=40,
        fg_color="#1685B8",
        command=save_patient
    ).pack(pady=(10, 15))
    
    


