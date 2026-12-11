import customtkinter as ctk
from tkinter import messagebox
from Pages.patients import show_patients
from Pages.update_delete import open_update_delete_window
from Pages.doctors import show_doctors
from Pages.appointments import show_appointments
from Pages.billing import show_billing
from Pages.dashboard_home import show_dashboard_home
from Pages.settings import show_settings


def create_dashboard(app,on_logout=None):

    app.configure(fg_color="#EAF3FA")

    # Sidebar
    sidebar = ctk.CTkFrame(
        app,
        width=220,
        fg_color="#123B5D",
        corner_radius=0
    )
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    ctk.CTkLabel(
        sidebar,
        text="C2D HOSPITAL",
        font=("Arial", 23, "bold"),
        text_color="white"
    ).pack(pady=35)

    # Main Content Area
    main_area = ctk.CTkFrame(
        app,
        fg_color="#EAF3FA",
        corner_radius=0
    )
    main_area.pack(side="right", fill="both", expand=True)

    # Clear Previous Page
    def clear_page():
        for widget in main_area.winfo_children():
            widget.destroy()

    # Dashboard Page
    def show_dashboard():

        clear_page()
        show_dashboard_home(main_area)

        # Patient Page
    def open_patients():

        clear_page()
        show_patients(main_area)

    # Doctor Page
    def open_doctors():

        clear_page()
        show_doctors(main_area)

    # Appointment Page
    def open_appointments():

        clear_page()
        show_appointments(main_area)

            # Billing Page
    def open_billing():

        clear_page()
        show_billing(main_area)

            # Settings Page
    def open_settings():

        clear_page()
        show_settings(main_area)

    # Sidebar Menu
    menu_items = [
        "Dashboard",
        "Patients",
        "Update/Delete",
        "Doctors",
        "Appointments",
        "Billing",
        "Settings"
    ]

    for item in menu_items:

        if item == "Dashboard":
            action = show_dashboard

        elif item =="Patients":
            action = open_patients

        elif item == "Doctors":
            action = open_doctors

        elif item == "Appointments":
            action = open_appointments

        elif item == "Billing":
            action = open_billing    

        elif item =="Update/Delete":
            def action():
                open_update_delete_window(app)

        elif item == "Settings":
            action = open_settings

        else:
            def menu_action(x=item):
                print(x+"clicked")

            action=menu_action

        ctk.CTkButton(
            sidebar,
            text=item,
            width=180,
            height=40,
            fg_color="transparent",
            hover_color="#24577A",
            anchor="w",
            command=action
        ).pack(pady=8, padx=15)



    # Logout: dashboard hata kar wapas login screen dikhao
    def logout():
        if not messagebox.askyesno("Logout", "Kya aap logout karna chahte hain?"):
            return

        sidebar.destroy()
        main_area.destroy()

        # Koi popup window khuli ho toh use bhi band karo
        for widget in app.winfo_children():
            if isinstance(widget, ctk.CTkToplevel):
                widget.destroy()

        if on_logout:
            on_logout()

    ctk.CTkButton(
        sidebar,
        text="Logout",
        width=180,
        height=40,
        fg_color="#C62828",
        hover_color="#8E1B1B",
        command=logout
    ).pack(side="bottom", pady=25, padx=15)

    # Open Dashboard First
    show_dashboard()
    
    



    

