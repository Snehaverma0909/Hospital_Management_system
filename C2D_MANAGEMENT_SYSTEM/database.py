
import customtkinter as ctk


def create_dashboard(parent):

    # Main Dashboard
    dashboard = ctk.CTkFrame(
        parent,
        fg_color="#F0F5FA",
        corner_radius=0
    )
    dashboard.pack(fill="both", expand=True)

    # Sidebar
    sidebar = ctk.CTkFrame(
        dashboard,
        width=220,
        fg_color="#12618D",
        corner_radius=0
    )
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    # Hospital Logo and Name
    ctk.CTkLabel(
        sidebar,
        text="✚ C2D",
        font=("Arial", 30, "bold"),
        text_color="white"
    ).pack(pady=(40, 5))

    ctk.CTkLabel(
        sidebar,
        text="HOSPITAL MANAGEMENT",
        font=("Arial", 11),
        text_color="#D8ECFA"
    ).pack(pady=(0, 40))

    # Sidebar Menu
    menu_items = [
        "Dashboard",
        "Patients",
        "Doctors",
        "Appointments",
        "Billing",
        "Reports",
        "Settings"
    ]

    for item in menu_items:
        ctk.CTkButton(
            sidebar,
            text=item,
            height=42,
            fg_color="transparent",
            hover_color="#247DA9",
            text_color="white",
            font=("Arial", 14)
        ).pack(pady=5, padx=12, fill="x")

    # Main Content
    content = ctk.CTkFrame(
        dashboard,
        fg_color="#F0F5FA",
        corner_radius=0
    )
    content.pack(side="left", fill="both", expand=True)

    # Header
    header = ctk.CTkFrame(
        content,
        fg_color="white",
        height=80,
        corner_radius=12
    )
    header.pack(fill="x", padx=25, pady=20)

    ctk.CTkLabel(
        header,
        text="Sneha Dashboard",
        font=("Arial", 26, "bold"),
        text_color="#12618D"
    ).pack(side="left", padx=25, pady=20)

    ctk.CTkLabel(
        header,
        text="Welcome, Sneha",
        font=("Arial", 14),
        text_color="#34566B"
    ).pack(side="right", padx=25)

    # Overview
    ctk.CTkLabel(
        content,
        text="Hospital Overview",
        font=("Arial", 23, "bold"),
        text_color="#23445A"
    ).pack(anchor="w", padx=30, pady=10)

    # Dashboard Cards
    cards_frame = ctk.CTkFrame(
        content,
        fg_color="transparent"
    )
    cards_frame.pack(fill="x", padx=20)

    cards = [
        ("Total Patients", "150"),
        ("Total Doctors", "25"),
        ("Appointments", "48"),
        ("Revenue", "₹85,000")
    ]

    for i, (title, value) in enumerate(cards):

        card = ctk.CTkFrame(
            cards_frame,
            fg_color="white",
            corner_radius=15,
            height=125
        )

        card.grid(
            row=0,
            column=i,
            padx=7,
            pady=10,
            sticky="nsew"
        )

        ctk.CTkLabel(
            card,
            text=title,
            font=("Arial", 13),
            text_color="#34566B"
        ).pack(pady=(22, 5))

        ctk.CTkLabel(
            card,
            text=value,
            font=("Arial", 23, "bold"),
            text_color="#12618D"
        ).pack()

        cards_frame.grid_columnconfigure(i, weight=1)

    # Welcome Section
    welcome = ctk.CTkFrame(
        content,
        fg_color="white",
        corner_radius=15
    )
    welcome.pack(fill="both", expand=True, padx=28, pady=25)

    ctk.CTkLabel(
        welcome,
        text="Welcome to C2D Hospital!",
        font=("Arial", 25, "bold"),
        text_color="#12618D"
    ).pack(pady=(65, 15))

    ctk.CTkLabel(
        welcome,
        text="Your Hospital Management System",
        font=("Arial", 15),
        text_color="#34566B"
    ).pack(pady=10)

