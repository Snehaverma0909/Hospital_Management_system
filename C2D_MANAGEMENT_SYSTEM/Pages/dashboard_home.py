import customtkinter as ctk
from tkinter import ttk
from datetime import date, datetime, timedelta
from Database.database import (
    create_doctors_table, create_appointments_table, create_bills_table,
    get_dashboard_counts, get_appointment_status_counts, get_specialization_counts,
    get_daily_revenue, get_patient_age_gender_groups, get_todays_appointments
)

# matplotlib na ho toh bhi dashboard ke cards chalte rahein
try:
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False

NAVY = "#123B5D"
BLUE = "#1685B8"
GREEN = "#2E7D32"
RED = "#C62828"
ORANGE = "#E67E22"
PURPLE = "#6C3483"
STATUS_COLORS = {"Completed": GREEN, "Scheduled": BLUE, "Cancelled": RED}


def money(amount):
    return f"{amount:,.0f}"


# ===================== Charts (matplotlib Figure) =====================

def _style(ax, title):
    ax.set_title(title, fontsize=11, fontweight="bold", color=NAVY, pad=10)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.spines["left"].set_color("#BBBBBB")
    ax.spines["bottom"].set_color("#BBBBBB")
    ax.tick_params(colors="#444444", labelsize=8)


def _empty(ax, title):
    _style(ax, title)
    ax.text(0.5, 0.5, "Abhi data nahi hai", ha="center", va="center",
            color="gray", fontsize=10, transform=ax.transAxes)
    ax.set_xticks([])
    ax.set_yticks([])


def status_chart():
    fig = Figure(figsize=(4.6, 3.1), dpi=100)
    ax = fig.add_subplot(111)
    data = get_appointment_status_counts()
    if not data:
        _empty(ax, "Appointments by Status")
        return fig

    labels = [d[0] for d in data]
    values = [d[1] for d in data]
    colors = [STATUS_COLORS.get(name, NAVY) for name in labels]

    wedges, _, autotexts = ax.pie(
        values, colors=colors, startangle=90, autopct="%1.0f%%", pctdistance=0.78,
        wedgeprops={"width": 0.42, "edgecolor": "white"}
    )
    for t in autotexts:
        t.set_color("white")
        t.set_fontsize(8)
        t.set_fontweight("bold")
    ax.text(0, 0, f"{sum(values)}\nTotal", ha="center", va="center",
            fontsize=11, fontweight="bold", color=NAVY)
    ax.legend(wedges, [f"{name} ({v})" for name, v in zip(labels, values)],
              loc="center left", bbox_to_anchor=(1, 0.5), frameon=False, fontsize=8)
    ax.set_title("Appointments by Status", fontsize=11, fontweight="bold", color=NAVY)
    ax.set_aspect("equal")
    fig.tight_layout()
    return fig


def department_chart():
    fig = Figure(figsize=(4.6, 3.1), dpi=100)
    ax = fig.add_subplot(111)
    data = get_specialization_counts()
    if not data:
        _empty(ax, "Appointments by Department")
        return fig

    data = list(reversed(data))  # sabse zyada wala upar dikhe
    names = [d[0] for d in data]
    values = [d[1] for d in data]
    bars = ax.barh(names, values, color=BLUE, height=0.6)
    ax.bar_label(bars, padding=3, fontsize=8, color=NAVY)
    _style(ax, "Appointments by Department")
    ax.set_xlabel("Appointments", fontsize=8, color="#444444")
    ax.margins(x=0.15)
    fig.tight_layout()
    return fig


def revenue_chart(days=14):
    fig = Figure(figsize=(4.6, 3.1), dpi=100)
    ax = fig.add_subplot(111)
    rows = dict(get_daily_revenue(days))

    today = date.today()
    day_list = [today - timedelta(days=i) for i in range(days - 1, -1, -1)]
    values = [rows.get(d.strftime("%Y-%m-%d"), 0) for d in day_list]

    if not any(values):
        _empty(ax, f"Revenue - Last {days} Days")
        return fig

    labels = [d.strftime("%d %b") for d in day_list]
    ax.bar(range(days), values, color=GREEN, width=0.65)
    ax.set_xticks(range(days))
    ax.set_xticklabels(labels, rotation=45, ha="right")
    ax.yaxis.set_major_formatter(lambda v, _: f"{v / 1000:g}k" if v >= 1000 else f"{v:.0f}")
    _style(ax, f"Revenue (Paid) - Last {days} Days  |  Rs. {money(sum(values))}")
    ax.grid(axis="y", color="#EEEEEE")
    ax.set_axisbelow(True)
    fig.tight_layout()
    return fig


def age_gender_chart():
    fig = Figure(figsize=(4.6, 3.1), dpi=100)
    ax = fig.add_subplot(111)
    data = get_patient_age_gender_groups()
    if not data:
        _empty(ax, "Patients by Age & Gender")
        return fig

    groups = ["0-14", "15-40", "41-60", "60+"]
    counts = {(g, s): c for g, s, c in data}
    male = [counts.get((g, "Male"), 0) for g in groups]
    female = [counts.get((g, "Female"), 0) for g in groups]

    x = range(len(groups))
    w = 0.38
    b1 = ax.bar([i - w / 2 for i in x], male, w, label="Male", color=BLUE)
    b2 = ax.bar([i + w / 2 for i in x], female, w, label="Female", color=ORANGE)
    ax.bar_label(b1, fontsize=8, color=NAVY)
    ax.bar_label(b2, fontsize=8, color=NAVY)
    ax.set_xticks(list(x))
    ax.set_xticklabels([f"{g} yrs" for g in groups])
    ax.legend(frameon=False, fontsize=8)
    _style(ax, "Patients by Age & Gender")
    ax.margins(y=0.15)
    fig.tight_layout()
    return fig


# ===================== Page =====================

def show_dashboard_home(app):

    create_doctors_table()
    create_appointments_table()
    create_bills_table()

    page = ctk.CTkScrollableFrame(app, fg_color="transparent")
    page.pack(fill="both", expand=True)
    app = page

    # ---------------- Header ----------------
    header = ctk.CTkFrame(app, fg_color=NAVY, height=80)
    header.pack(fill="x")

    ctk.CTkLabel(
        header,
        text="Dashboard",
        font=("Arial", 26, "bold"),
        text_color="white"
    ).pack(pady=(15, 0))

    ctk.CTkLabel(
        header,
        text=datetime.now().strftime("%A, %d %B %Y"),
        font=("Arial", 13),
        text_color="#D6EAF8"
    ).pack(pady=(0, 12))

    # ---------------- Stat cards ----------------
    counts = get_dashboard_counts()
    cards = [
        ("Total Patients", str(counts["patients"]), BLUE),
        ("Total Doctors", str(counts["doctors"]), NAVY),
        ("Today's Appointments", str(counts["today"]), PURPLE),
        ("Upcoming Appointments", str(counts["upcoming"]), ORANGE),
        ("Revenue Collected", f"Rs. {money(counts['collected'])}", GREEN),
        ("Pending Payments", f"Rs. {money(counts['pending'])}", RED),
    ]

    cards_frame = ctk.CTkFrame(app, fg_color="transparent")
    cards_frame.pack(pady=15)

    for i, (title, value, color) in enumerate(cards):
        card = ctk.CTkFrame(cards_frame, fg_color=color, corner_radius=12,
                            width=230, height=95)
        card.grid(row=i // 3, column=i % 3, padx=10, pady=8)
        card.pack_propagate(False)

        ctk.CTkLabel(card, text=value, font=("Arial", 26, "bold"),
                     text_color="white").pack(pady=(14, 0))
        ctk.CTkLabel(card, text=title, font=("Arial", 13),
                     text_color="white").pack()

    # ---------------- Charts ----------------
    ctk.CTkLabel(
        app,
        text="Hospital Analytics",
        font=("Arial", 22, "bold"),
        text_color=NAVY
    ).pack(pady=(15, 5))

    if HAS_MATPLOTLIB:
        charts_frame = ctk.CTkFrame(app, fg_color="transparent")
        charts_frame.pack(pady=5)

        builders = [status_chart, department_chart, revenue_chart, age_gender_chart]
        for i, build in enumerate(builders):
            holder = ctk.CTkFrame(charts_frame, fg_color="white", corner_radius=12)
            holder.grid(row=i // 2, column=i % 2, padx=8, pady=8)
            canvas = FigureCanvasTkAgg(build(), master=holder)
            canvas.draw()
            canvas.get_tk_widget().pack(padx=8, pady=8)
    else:
        ctk.CTkLabel(
            app,
            text="Charts dikhane ke liye terminal mein chalaiye:  pip install matplotlib",
            font=("Arial", 14),
            text_color=RED
        ).pack(pady=10)

    # ---------------- Today's appointments ----------------
    ctk.CTkLabel(
        app,
        text="Today's Appointments",
        font=("Arial", 22, "bold"),
        text_color=NAVY
    ).pack(pady=(20, 5))

    todays = get_todays_appointments()
    # "09:30 AM" ko sahi time order mein lagana
    todays.sort(key=lambda a: datetime.strptime(a[4], "%I:%M %p"))

    if not todays:
        empty = ctk.CTkFrame(app, fg_color="white", corner_radius=12)
        empty.pack(padx=40, pady=(5, 25), fill="x")
        ctk.CTkLabel(empty, text="Aaj koi appointment nahi hai",
                     font=("Arial", 14)).pack(pady=15)
        return

    style = ttk.Style()
    style.theme_use("clam")
    style.configure(
        "Today.Treeview",
        font=("Arial", 12),
        rowheight=32,
        background="white",
        fieldbackground="white",
        foreground=NAVY,
        borderwidth=0
    )
    style.configure(
        "Today.Treeview.Heading",
        font=("Arial", 12, "bold"),
        background=NAVY,
        foreground="white",
        relief="flat",
        padding=6
    )
    style.map("Today.Treeview.Heading", background=[("active", "#1685B8")])
    style.map("Today.Treeview", background=[("selected", "#1685B8")],
              foreground=[("selected", "white")])

    today_frame = ctk.CTkFrame(app, fg_color="white", corner_radius=12)
    today_frame.pack(padx=40, pady=(5, 25), fill="x")

    columns = ("time", "id", "patient", "doctor", "specialization", "status")
    tree = ttk.Treeview(
        today_frame,
        columns=columns,
        show="headings",
        height=min(len(todays), 8),   # jitne appointments, utni rows (max 8)
        style="Today.Treeview"
    )

    tree.heading("time", text="Time")
    tree.heading("id", text="Appt. ID")
    tree.heading("patient", text="Patient Name")
    tree.heading("doctor", text="Doctor Name")
    tree.heading("specialization", text="Specialization")
    tree.heading("status", text="Status")

    tree.column("time", width=100, anchor="center")
    tree.column("id", width=80, anchor="center")
    tree.column("patient", width=180, anchor="w")
    tree.column("doctor", width=190, anchor="w")
    tree.column("specialization", width=160, anchor="w")
    tree.column("status", width=110, anchor="center")

    # Ek row white, ek row halki blue; status ke hisaab se text ka rang
    tree.tag_configure("even", background="white")
    tree.tag_configure("odd", background="#EAF4FB")
    for status_name, color in STATUS_COLORS.items():
        tree.tag_configure(status_name, foreground=color)

    for i, a in enumerate(todays):
        # a = (id, patient, doctor, specialization, time, status)
        stripe = "even" if i % 2 == 0 else "odd"
        tree.insert(
            "", "end",
            values=(a[4], a[0], a[1], f"Dr. {a[2]}", a[3], a[5]),
            tags=(stripe, a[5])
        )

    tree.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=10)

    # 8 se zyada appointments hon toh scrollbar
    if len(todays) > 8:
        scrollbar = ttk.Scrollbar(today_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y", padx=(0, 10), pady=10)

        def table_scroll(event):
            tree.yview_scroll(int(-1 * (event.delta / 120)), "units")
            return "break"

        tree.bind("<MouseWheel>", table_scroll)
    else:
        tree.pack_configure(padx=10)
        