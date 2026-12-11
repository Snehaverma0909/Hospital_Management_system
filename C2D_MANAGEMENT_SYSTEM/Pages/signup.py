import customtkinter as ctk
from tkinter import messagebox
from Database.database import register_user


def open_signup(app):
    # Sign Up ki chhoti window
    win = ctk.CTkToplevel(app)
    win.title("Create Account - C2D Hospital")
    win.geometry("420x470")
    win.resizable(False, False)
    win.after(100, win.focus_force)
    win.after(150, win.grab_set)   # jab tak ye window khuli hai, peeche click nahi hoga

    ctk.CTkLabel(
        win,
        text="Create Account",
        font=("Arial", 24, "bold"),
        text_color="#12618D"
    ).pack(pady=(25, 20))

    def field(label, show=None):
        ctk.CTkLabel(win, text=label, font=("Arial", 13, "bold"),
                     text_color="#23445A").pack(anchor="w", padx=60)
        entry = ctk.CTkEntry(win, width=300, height=38, corner_radius=10, show=show)
        entry.pack(pady=(4, 12))
        return entry

    user_entry = field("Username")
    pass_entry = field("Password", show="*")
    confirm_entry = field("Confirm Password", show="*")

    def submit():
        username = user_entry.get().strip()
        password = pass_entry.get()
        confirm = confirm_entry.get()

        if not all([username, password, confirm]):
            messagebox.showwarning("Warning", "Saari fields bhariye", parent=win)
            return
        if " " in username:
            messagebox.showwarning("Warning", "Username mein space nahi hona chahiye", parent=win)
            return
        if len(password) < 6:
            messagebox.showwarning("Warning", "Password kam se kam 6 characters ka ho", parent=win)
            return
        if password != confirm:
            messagebox.showwarning("Warning", "Password aur Confirm Password match nahi kar rahe", parent=win)
            return

        ok, msg = register_user(username, password)
        if ok:
            messagebox.showinfo("Success", msg, parent=win)
            win.destroy()
        else:
            messagebox.showerror("Error", msg, parent=win)

    ctk.CTkButton(
        win,
        text="SIGN UP",
        width=300,
        height=42,
        corner_radius=10,
        font=("Arial", 14, "bold"),
        fg_color="#12618D",
        hover_color="#0B4569",
        command=submit
    ).pack(pady=10)
    