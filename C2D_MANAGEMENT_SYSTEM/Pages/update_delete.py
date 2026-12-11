import customtkinter as ctk
from tkinter import messagebox

from Database.database import get_patient_by_id, update_patient, delete_patient


def open_update_delete_window(app):
    win = ctk.CTkToplevel(app)
    win.title("Update / Delete Patient")
    win.geometry("460x420")
    win.resizable(False, False)
    win.configure(fg_color="#EAF3FA")

    win.lift()
    win.after(100, win.focus_force)
    win.after(150, win.grab_set)

    ctk.CTkLabel(win, text="Update / Delete Patient", font=("Arial", 18, "bold"),
                 text_color="#123B5D").grid(row=0, column=0, columnspan=3, pady=(20, 15))

    ctk.CTkLabel(win, text="Patient ID:").grid(row=1, column=0, padx=20, pady=8, sticky="w")
    id_entry = ctk.CTkEntry(win, width=150, placeholder_text="e.g. 3")
    id_entry.grid(row=1, column=1, sticky="w")

    ctk.CTkLabel(win, text="Name:").grid(row=2, column=0, padx=20, pady=8, sticky="w")
    name_entry = ctk.CTkEntry(win, width=260)
    name_entry.grid(row=2, column=1, columnspan=2, sticky="w")

    ctk.CTkLabel(win, text="Age:").grid(row=3, column=0, padx=20, pady=8, sticky="w")
    age_entry = ctk.CTkEntry(win, width=260)
    age_entry.grid(row=3, column=1, columnspan=2, sticky="w")

    ctk.CTkLabel(win, text="Gender:").grid(row=4, column=0, padx=20, pady=8, sticky="w")
    gender_box = ctk.CTkComboBox(win, values=["Male", "Female", "Other"], width=260, state="readonly")
    gender_box.set("")
    gender_box.grid(row=4, column=1, columnspan=2, sticky="w")

    ctk.CTkLabel(win, text="Phone:").grid(row=5, column=0, padx=20, pady=8, sticky="w")
    phone_entry = ctk.CTkEntry(win, width=260)
    phone_entry.grid(row=5, column=1, columnspan=2, sticky="w")

    def clear_form():
        name_entry.delete(0, "end")
        age_entry.delete(0, "end")
        phone_entry.delete(0, "end")
        gender_box.set("")

    def get_id():
        pid = id_entry.get().strip()
        if not pid.isdigit():
            messagebox.showwarning("Invalid ID", "Sahi numeric Patient ID daaliye.", parent=win)
            return None
        return int(pid)

    def load_patient():
        pid = get_id()
        if pid is None:
            return
        patient = get_patient_by_id(pid)
        clear_form()
        if patient is None:
            messagebox.showinfo("Not found", f"ID {pid} ka koi patient nahi mila.", parent=win)
            return
        name_entry.insert(0, patient[1])
        age_entry.insert(0, str(patient[2]))
        gender_box.set(patient[3])
        phone_entry.insert(0, patient[4])

    def do_update():
        pid = get_id()
        if pid is None:
            return
        name = name_entry.get().strip()
        age = age_entry.get().strip()
        gender = gender_box.get()
        phone = phone_entry.get().strip()

        if not name or not age or not gender or not phone:
            messagebox.showwarning("Missing data", "Saari fields bhariye.", parent=win)
            return
        if not age.isdigit() or not (0 < int(age) < 120):
            messagebox.showwarning("Invalid age", "Age 1 se 119 ke beech honi chahiye.", parent=win)
            return
        if not (phone.isdigit() and len(phone) == 10):
            messagebox.showwarning("Invalid phone", "Phone number 10 digits ka hona chahiye.", parent=win)
            return

        if update_patient(pid, name, int(age), gender, phone):
            messagebox.showinfo("Success", "Patient details update ho gayi.", parent=win)
        else:
            messagebox.showerror("Error", f"ID {pid} ka patient nahi mila.", parent=win)

    def do_delete():
        pid = get_id()
        if pid is None:
            return
        if not messagebox.askyesno("Confirm", f"Kya aap sach mein Patient ID {pid} delete karna chahti hain?",
                                   parent=win):
            return
        if delete_patient(pid):
            messagebox.showinfo("Deleted", "Patient record delete ho gaya.", parent=win)
            id_entry.delete(0, "end")
            clear_form()
        else:
            messagebox.showerror("Error", f"ID {pid} ka patient nahi mila.", parent=win)

    ctk.CTkButton(win, text="Load", width=90, fg_color="#123B5D",
                  command=load_patient).grid(row=1, column=2, padx=10, sticky="w")

    btn_frame = ctk.CTkFrame(win, fg_color="transparent")
    btn_frame.grid(row=6, column=0, columnspan=3, pady=30)
    ctk.CTkButton(btn_frame, text="Update", width=110, fg_color="#2E7D32", hover_color="#1B5E20",
                  command=do_update).pack(side="left", padx=8)
    ctk.CTkButton(btn_frame, text="Delete", width=110, fg_color="#C62828", hover_color="#8E0000",
                  command=do_delete).pack(side="left", padx=8)
    ctk.CTkButton(btn_frame, text="Clear", width=110, fg_color="gray50", hover_color="gray35",
                  command=clear_form).pack(side="left", padx=8)