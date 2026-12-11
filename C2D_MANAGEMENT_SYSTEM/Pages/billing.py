import os
import customtkinter as ctk
from tkinter import messagebox, ttk
from datetime import date, datetime
from Database.database import (
    create_doctors_table, create_appointments_table, create_bills_table,
    get_unbilled_appointments, add_bill, get_bills, search_bills,
    get_bill_details, mark_bill_paid, get_billing_summary,
    create_settings_tables, get_setting
)

APPT_PLACEHOLDER = "Select Completed Appointment"
PAYMENT_MODES = ["Cash", "UPI", "Card"]
STATUS_COLORS = {"Paid": "#2E7D32", "Unpaid": "#C62828"}


def to_display_date(db_date):
    # "2026-12-04" -> "04-12-2026"
    return datetime.strptime(db_date, "%Y-%m-%d").strftime("%d-%m-%Y")


def money(amount):
    # 1500.0 -> "1,500.00"
    return f"{amount:,.2f}"


def build_receipt_text(bill):
    (bill_id, bill_date, patient_id, patient_name, age, gender, phone,
     doctor_name, specialization, appt_id, appt_date, appt_time,
     consultation, medicine, lab, other, discount, total, status, mode) = bill

    subtotal = consultation + medicine + lab + other
    line = "-" * 44

    # Hospital ka naam/address/phone Settings page se aata hai
    width = len(line)
    header = [get_setting("hospital_name", "C2D Hospital").upper().center(width)]
    for key in ("hospital_address", "hospital_phone"):
        value = get_setting(key)
        if value:
            header.append((("Ph: " if key == "hospital_phone" else "") + value).center(width))

    return "\n".join(header + [
        "Patient Bill / Receipt".center(width),
        line,
        f"Bill No     : {bill_id}",
        f"Bill Date   : {to_display_date(bill_date)}",
        line,
        f"Patient     : {patient_name} (ID {patient_id})",
        f"Age/Gender  : {age} / {gender}",
        f"Phone       : {phone}",
        f"Doctor      : Dr. {doctor_name}",
        f"Department  : {specialization}",
        f"Appointment : #{appt_id}, {to_display_date(appt_date)} {appt_time}",
        line,
        f"{'Consultation Fee':<28}Rs. {money(consultation):>10}",
        f"{'Medicine Charges':<28}Rs. {money(medicine):>10}",
        f"{'Lab / Test Charges':<28}Rs. {money(lab):>10}",
        f"{'Other Charges':<28}Rs. {money(other):>10}",
        line,
        f"{'Subtotal':<28}Rs. {money(subtotal):>10}",
        f"{'Discount':<28}- Rs. {money(discount):>8}",
        line,
        f"{'TOTAL':<28}Rs. {money(total):>10}",
        line,
        f"Payment     : {status}" + (f" ({mode})" if mode else ""),
        "",
        "        Thank you! Get well soon.",
    ])


def open_receipt_window(parent, bill_id):
    bill = get_bill_details(bill_id)
    if bill is None:
        messagebox.showerror("Error", f"Bill No. {bill_id} nahi mila")
        return

    text = build_receipt_text(bill)

    win = ctk.CTkToplevel(parent)
    win.title(f"Bill No. {bill_id}")
    win.geometry("480x620")
    win.resizable(False, False)
    win.lift()
    win.after(100, win.focus_force)
    win.after(150, win.grab_set)

    box = ctk.CTkTextbox(win, font=("Courier New", 13), width=440, height=500)
    box.pack(padx=20, pady=(20, 10))
    box.insert("1.0", text)
    box.configure(state="disabled")

    def save_receipt():
        os.makedirs("receipts", exist_ok=True)
        path = os.path.join("receipts", f"Bill_{bill_id}.txt")
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        messagebox.showinfo("Saved", f"Receipt save ho gayi:\n{os.path.abspath(path)}", parent=win)

    btn_row = ctk.CTkFrame(win, fg_color="transparent")
    btn_row.pack(pady=5)
    ctk.CTkButton(btn_row, text="Save Receipt", width=140, fg_color="#1685B8",
                  command=save_receipt).pack(side="left", padx=5)
    ctk.CTkButton(btn_row, text="Close", width=100, fg_color="gray50", hover_color="gray35",
                  command=win.destroy).pack(side="left", padx=5)


def show_billing(app):

    create_doctors_table()
    create_appointments_table()
    create_bills_table()
    create_settings_tables()

    # Poora page scrollable
    page = ctk.CTkScrollableFrame(app, fg_color="transparent")
    page.pack(fill="both", expand=True)
    app = page

    # ---------------- Header ----------------
    header = ctk.CTkFrame(app, fg_color="#123B5D", height=80)
    header.pack(fill="x")

    ctk.CTkLabel(
        header,
        text="Billing",
        font=("Arial", 26, "bold"),
        text_color="white"
    ).pack(pady=20)

    # ---------------- Summary cards ----------------
    summary_row = ctk.CTkFrame(app, fg_color="transparent")
    summary_row.pack(pady=(15, 5))

    paid_label = ctk.CTkLabel(summary_row, text="", font=("Arial", 16, "bold"),
                              text_color="white", fg_color="#2E7D32",
                              corner_radius=10, width=260, height=60)
    paid_label.pack(side="left", padx=10)

    pending_label = ctk.CTkLabel(summary_row, text="", font=("Arial", 16, "bold"),
                                 text_color="white", fg_color="#C62828",
                                 corner_radius=10, width=260, height=60)
    pending_label.pack(side="left", padx=10)

    def refresh_summary():
        paid, pending = get_billing_summary()
        paid_label.configure(text=f"Collected\nRs. {money(paid)}")
        pending_label.configure(text=f"Pending\nRs. {money(pending)}")

    # ---------------- Generate Bill form ----------------
    form = ctk.CTkFrame(app, fg_color="white", corner_radius=15)
    form.pack(padx=40, pady=10, fill="x")

    ctk.CTkLabel(
        form,
        text="Generate New Bill",
        font=("Arial", 22, "bold"),
        text_color="#123B5D"
    ).pack(pady=(10, 8))

    appt_map = {}  # "dropdown text" -> (appointment_id, doctor_fee)

    def on_appt_select(choice):
        fee_entry.configure(state="normal")
        fee_entry.delete(0, "end")
        if choice in appt_map:
            fee_entry.insert(0, f"{appt_map[choice][1]:g}")
        fee_entry.configure(state="disabled")
        update_total()

    appt_box = ctk.CTkComboBox(form, values=[APPT_PLACEHOLDER], width=420, height=35,
                               state="readonly", command=on_appt_select)
    appt_box.pack(pady=5)

    def load_appointments():
        appt_map.clear()
        for a in get_unbilled_appointments():
            # a = (appt_id, patient_name, doctor_name, fee, appt_date)
            text = f"#{a[0]} - {a[1]} | Dr. {a[2]} | {to_display_date(a[4])}"
            appt_map[text] = (a[0], a[3])
        values = list(appt_map.keys()) or ["Koi completed appointment baaki nahi"]
        appt_box.configure(values=values)
        appt_box.set(APPT_PLACEHOLDER)

    def labeled_entry(label_text, placeholder):
        row = ctk.CTkFrame(form, fg_color="transparent")
        row.pack(pady=4)
        ctk.CTkLabel(row, text=label_text, width=170, anchor="w",
                     font=("Arial", 14)).pack(side="left")
        entry = ctk.CTkEntry(row, placeholder_text=placeholder, width=250, height=35)
        entry.pack(side="left")
        return entry

    fee_entry = labeled_entry("Consultation Fee (Rs.)", "Appointment chuniye")
    fee_entry.configure(state="disabled")
    medicine_entry = labeled_entry("Medicine Charges (Rs.)", "0")
    lab_entry = labeled_entry("Lab / Test Charges (Rs.)", "0")
    other_entry = labeled_entry("Other Charges (Rs.)", "0")
    discount_entry = labeled_entry("Discount (Rs.)", "0")

    total_label = ctk.CTkLabel(form, text="Total: Rs. 0.00", font=("Arial", 20, "bold"),
                               text_color="#123B5D")
    total_label.pack(pady=(10, 5))

    pay_row = ctk.CTkFrame(form, fg_color="transparent")
    pay_row.pack(pady=5)

    status_box = ctk.CTkComboBox(pay_row, values=["Paid", "Unpaid"], width=150,
                                 height=35, state="readonly")
    status_box.set("Paid")
    status_box.pack(side="left", padx=5)

    mode_box = ctk.CTkComboBox(pay_row, values=PAYMENT_MODES, width=150,
                               height=35, state="readonly")
    mode_box.set("Cash")
    mode_box.pack(side="left", padx=5)

    def read_amount(entry, name):
        # Khaali = 0. Galat value par None aur warning.
        value = entry.get().strip()
        if value == "":
            return 0.0
        try:
            amount = float(value)
        except ValueError:
            messagebox.showwarning("Warning", f"{name} mein sirf number daaliye")
            return None
        if amount < 0:
            messagebox.showwarning("Warning", f"{name} minus mein nahi ho sakta")
            return None
        return amount

    def calculate(show_errors=False):
        # (fee, medicine, lab, other, discount, total) ya None
        choice = appt_box.get()
        fee = appt_map[choice][1] if choice in appt_map else 0.0
        values = []
        for entry, name in [(medicine_entry, "Medicine Charges"), (lab_entry, "Lab Charges"),
                            (other_entry, "Other Charges"), (discount_entry, "Discount")]:
            if show_errors:
                amount = read_amount(entry, name)
            else:
                try:
                    amount = max(float(entry.get().strip() or 0), 0)
                except ValueError:
                    amount = 0.0
            if amount is None:
                return None
            values.append(amount)
        medicine, lab, other, discount = values
        total = fee + medicine + lab + other - discount
        return fee, medicine, lab, other, discount, total

    def update_total(event=None):
        result = calculate()
        total = result[5] if result else 0
        total_label.configure(text=f"Total: Rs. {money(total)}",
                              text_color="#C62828" if total < 0 else "#123B5D")

    for e in (medicine_entry, lab_entry, other_entry, discount_entry):
        e.bind("<KeyRelease>", update_total)

    def clear_form():
        load_appointments()
        fee_entry.configure(state="normal")
        fee_entry.delete(0, "end")
        fee_entry.configure(state="disabled")
        for e in (medicine_entry, lab_entry, other_entry, discount_entry):
            e.delete(0, "end")
        status_box.set("Paid")
        mode_box.set("Cash")
        update_total()

    def generate_bill():
        choice = appt_box.get()
        if choice not in appt_map:
            messagebox.showwarning("Warning", "Pehle ek completed appointment chuniye")
            return

        result = calculate(show_errors=True)
        if result is None:
            return
        fee, medicine, lab, other, discount, total = result

        if total < 0:
            messagebox.showwarning("Warning", "Discount total se zyada nahi ho sakta")
            return

        status = status_box.get()
        mode = mode_box.get() if status == "Paid" else None

        bill_id = add_bill(appt_map[choice][0], fee, medicine, lab, other, discount,
                           total, status, mode, date.today().strftime("%Y-%m-%d"))

        messagebox.showinfo("Success", f"Bill No. {bill_id} ban gaya!\nTotal: Rs. {money(total)}")
        clear_form()
        refresh_all()
        open_receipt_window(app, bill_id)

    btn_row = ctk.CTkFrame(form, fg_color="transparent")
    btn_row.pack(pady=(10, 15))
    ctk.CTkButton(btn_row, text="Generate Bill", width=160, height=40,
                  fg_color="#1685B8", command=generate_bill).pack(side="left", padx=5)
    ctk.CTkButton(btn_row, text="Clear", width=100, height=40,
                  fg_color="gray50", hover_color="gray35",
                  command=clear_form).pack(side="left", padx=5)

    # ---------------- Bill actions ----------------
    action_frame = ctk.CTkFrame(app, fg_color="white", corner_radius=15)
    action_frame.pack(padx=40, pady=10, fill="x")

    ctk.CTkLabel(
        action_frame,
        text="View Receipt / Mark as Paid",
        font=("Arial", 18, "bold"),
        text_color="#123B5D"
    ).pack(pady=(10, 5))

    action_row = ctk.CTkFrame(action_frame, fg_color="transparent")
    action_row.pack(pady=(5, 15))

    bill_id_entry = ctk.CTkEntry(action_row, placeholder_text="Bill No.", width=110, height=35)
    bill_id_entry.pack(side="left", padx=5)

    def get_bill_id():
        value = bill_id_entry.get().strip()
        if not value.isdigit():
            messagebox.showwarning("Warning", "Sahi Bill No. daaliye")
            return None
        return int(value)

    def view_receipt():
        bill_id = get_bill_id()
        if bill_id is not None:
            open_receipt_window(app, bill_id)

    pay_mode_box = ctk.CTkComboBox(action_row, values=PAYMENT_MODES, width=110,
                                   height=35, state="readonly")
    pay_mode_box.set("Cash")

    def mark_paid():
        bill_id = get_bill_id()
        if bill_id is None:
            return
        if mark_bill_paid(bill_id, pay_mode_box.get()):
            messagebox.showinfo("Success", f"Bill No. {bill_id} Paid ho gaya")
            bill_id_entry.delete(0, "end")
            refresh_all()
        else:
            messagebox.showerror("Error", f"Bill No. {bill_id} nahi mila")

    ctk.CTkButton(action_row, text="View Receipt", width=130, height=35,
                  fg_color="#123B5D", command=view_receipt).pack(side="left", padx=5)
    pay_mode_box.pack(side="left", padx=5)
    ctk.CTkButton(action_row, text="Mark Paid", width=120, height=35,
                  fg_color="#2E7D32", hover_color="#1B5E20",
                  command=mark_paid).pack(side="left", padx=5)

    # ---------------- All Bills ----------------
    ctk.CTkLabel(
        app,
        text="All Bills",
        font=("Arial", 24, "bold"),
        text_color="#123B5D"
    ).pack(pady=(20, 10))

    search_frame = ctk.CTkFrame(app, fg_color="transparent")
    search_frame.pack(pady=5)

    search_entry = ctk.CTkEntry(
        search_frame,
        placeholder_text="Search by Patient, Doctor, Paid/Unpaid or Bill No.",
        width=320
    )
    search_entry.pack(side="left", padx=10)

    # ---------------- Bills Table ----------------
    style = ttk.Style()
    style.theme_use("clam")
    style.configure(
        "Bills.Treeview",
        font=("Arial", 12),
        rowheight=32,
        background="white",
        fieldbackground="white",
        foreground="#123B5D",
        borderwidth=0
    )
    style.configure(
        "Bills.Treeview.Heading",
        font=("Arial", 12, "bold"),
        background="#123B5D",
        foreground="white",
        relief="flat",
        padding=6
    )
    style.map("Bills.Treeview.Heading", background=[("active", "#1685B8")])
    style.map("Bills.Treeview", background=[("selected", "#1685B8")],
              foreground=[("selected", "white")])

    count_label = ctk.CTkLabel(
        app, text="", font=("Arial", 14, "bold"), text_color="#123B5D"
    )
    count_label.pack(pady=(5, 0))

    ctk.CTkLabel(
        app,
        text="(Kisi row par double-click karein, us bill ki receipt khul jaayegi)",
        font=("Arial", 12),
        text_color="gray40"
    ).pack(pady=(0, 5))

    table_frame = ctk.CTkFrame(app, fg_color="white", corner_radius=10)
    table_frame.pack(fill="x", padx=30, pady=(0, 20))

    columns = ("bill", "patient", "doctor", "date", "amount", "status", "mode")
    tree = ttk.Treeview(
        table_frame,
        columns=columns,
        show="headings",
        height=12,
        style="Bills.Treeview"
    )

    tree.heading("bill", text="Bill No.")
    tree.heading("patient", text="Patient Name")
    tree.heading("doctor", text="Doctor Name")
    tree.heading("date", text="Bill Date")
    tree.heading("amount", text="Amount (Rs.)")
    tree.heading("status", text="Status")
    tree.heading("mode", text="Payment Mode")

    tree.column("bill", width=70, anchor="center")
    tree.column("patient", width=170, anchor="w")
    tree.column("doctor", width=170, anchor="w")
    tree.column("date", width=110, anchor="center")
    tree.column("amount", width=120, anchor="e")
    tree.column("status", width=90, anchor="center")
    tree.column("mode", width=120, anchor="center")

    # Ek row white, ek row halki blue; Paid hara, Unpaid laal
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

    # Row par double-click: Bill No. upar wale box mein aur receipt khul jaaye
    def on_row_double_click(event):
        selected = tree.focus()
        if not selected:
            return
        bill_id = tree.item(selected, "values")[0]
        bill_id_entry.delete(0, "end")
        bill_id_entry.insert(0, str(bill_id))
        open_receipt_window(app, int(bill_id))

    tree.bind("<Double-1>", on_row_double_click)

    def display_bills(records):
        tree.delete(*tree.get_children())

        paid = unpaid = 0
        total_amount = 0
        for i, b in enumerate(records):
            # b = (id, patient, doctor, appt_date, total, status, mode, bill_date)
            stripe = "even" if i % 2 == 0 else "odd"
            tree.insert(
                "", "end",
                values=(b[0], b[1], f"Dr. {b[2]}", to_display_date(b[7]),
                        money(b[4]), b[5], b[6] if b[6] else "-"),
                tags=(stripe, b[5])
            )
            total_amount += b[4]
            if b[5] == "Paid":
                paid += 1
            else:
                unpaid += 1

        if records:
            count_label.configure(
                text=f"Total Bills: {len(records)}   |   Paid: {paid}   |   "
                     f"Unpaid: {unpaid}   |   Amount: Rs. {money(total_amount)}"
            )
        else:
            count_label.configure(text="No Bill Found")

    def search_bill():
        keyword = search_entry.get().strip()
        try:
            keyword = datetime.strptime(keyword, "%d-%m-%Y").strftime("%Y-%m-%d")
        except ValueError:
            pass
        display_bills(search_bills(keyword) if keyword else get_bills())

    ctk.CTkButton(search_frame, text="Search", command=search_bill).pack(side="left")

    def refresh_all():
        refresh_summary()
        display_bills(get_bills())

    load_appointments()
    refresh_all()
    