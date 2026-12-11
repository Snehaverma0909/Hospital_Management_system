import customtkinter as ctk
from tkinter import messagebox
from dashboard import create_dashboard
from Database.database import create_table
from Pages.signup import open_signup
from Database.database import verify_admin


# Window Settings
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

app = ctk.CTk()
app.title("C2D Hospital Management System")
app.state("zoomed")
app.resizable(True,True)
app.geometry("1100*650")

# Main Background
app.configure(fg_color="#EAF3FA")

# Left Panel
left_frame = ctk.CTkFrame(
    app,
    width=480,
    height=650,
    corner_radius=0,
    fg_color="#12618D"
)
left_frame.pack(side="left", fill="y")
left_frame.pack_propagate(False)

# Hospital Branding
logo = ctk.CTkLabel(
    left_frame,
    text="✚",
    font=("Arial", 65, "bold"),
    text_color="white"
)
logo.pack(pady=(115, 10))

hospital_name = ctk.CTkLabel(
    left_frame,
    text="C2D HOSPITAL",
    font=("Arial", 32, "bold"),
    text_color="white"
)
hospital_name.pack(pady=5)

tagline = ctk.CTkLabel(
    left_frame,
    text="CONNECT TO DOCTOR",
    font=("Arial", 16),
    text_color="#D8ECFA"
)
tagline.pack(pady=5)

description = ctk.CTkLabel(
    left_frame,
    text="Your Health, Our Priority.",
    font=("Arial", 20),
    text_color="white"
)
description.pack(pady=45)

# Right Login Panel
right_frame = ctk.CTkFrame(
    app,
    fg_color="white",
    corner_radius=20
)
right_frame.place(
    relx=0.72,
    rely=0.5,
    anchor="center",
    relwidth=0.42,
    relheight=0.75
)

# Login Heading
heading = ctk.CTkLabel(
    right_frame,
    text="Welcome Back!",
    font=("Arial", 29, "bold"),
    text_color="#12618D"
)
heading.pack(pady=(65, 5))

subheading = ctk.CTkLabel(
    right_frame,
    text="Login to your hospital dashboard",
    font=("Arial", 13),
    text_color="gray"
)
subheading.pack(pady=(0, 35))

# Username
username_label = ctk.CTkLabel(
    right_frame,
    text="Username",
    font=("Arial", 14, "bold"),
    text_color="#23445A"
)
username_label.pack(anchor="w", padx=38)

username_entry = ctk.CTkEntry(
    right_frame,
    placeholder_text="Enter your username",
    height=45,
    width=300,
    corner_radius=10
)
username_entry.pack(pady=(8, 20))

# Password
password_label = ctk.CTkLabel(
    right_frame,
    text="Password",
    font=("Arial", 14, "bold"),
    text_color="#23445A"
)
password_label.pack(anchor="w", padx=38)

password_entry = ctk.CTkEntry(
    right_frame,
    placeholder_text="Enter your password",
    show="*",
    height=45,
    width=300,
    corner_radius=10
)
password_entry.pack(pady=(8, 25))

# Login Function
def login():
    username = username_entry.get()
    password = password_entry.get()

    if verify_admin(username, password):

        left_frame.pack_forget()
        right_frame.place_forget()

        app.state("zoomed")

        create_dashboard(app, on_logout=show_login_again)

    else:
        messagebox.showerror(
            "Login Failed",
            "Please enter correct username and password."
        )
        # Logout ke baad: login screen wapas dikhao
def show_login_again():
    username_entry.delete(0, "end")
    password_entry.delete(0, "end")
    username_entry.configure(placeholder_text="Enter your username")
    password_entry.configure(placeholder_text="Enter your password")

    left_frame.pack(side="left", fill="y")
    right_frame.place(
        relx=0.72,
        rely=0.5,
        anchor="center",
        relwidth=0.42,
        relheight=0.75
    )

# Login Button

login_button = ctk.CTkButton(
    right_frame,
    text="LOGIN",
    command=login,
    width=300,
    height=45,
    fg_color="#0B5A9C",
    hover_color="#123B5D",
    font=("Arial", 16, "bold")
)
login_button.pack(pady=(25, 0))

# Sign Up Button
signup_button = ctk.CTkButton(
    right_frame,
    text="New user? Create an account",
    width=300,
    fg_color="transparent",
    hover_color="#EAF3FA",
    text_color="#12618D",
    font=("Arial", 13, "underline"),
    command=lambda: open_signup(app)      # ← button dabane par signup window khulegi
)
signup_button.pack(pady=(0, 5))


# Footer
footer = ctk.CTkLabel(
    right_frame,
    text="C2D Hospital | Secure Admin Access",
    font=("Arial", 11),
    text_color="gray"
)
footer.pack(side="bottom", pady=25)

# Run Application
create_table()
app.mainloop()




