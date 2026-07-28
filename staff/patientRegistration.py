import tkinter as tk
from tkinter import ttk, messagebox
from connection import get_connection

class AddPatient:
    def __init__(self, root):
        self.root = root
        self.root.title("Patient Registration")
        self.root.resizable(False, False)

        window_width, window_height = 500, 500
        self.center_window(window_width, window_height)

        main_frame = ttk.Frame(self.root, padding="0")
        main_frame.pack(fill="both", expand=True)

        header = tk.Frame(main_frame, bg="#2c3e50", height=60)
        header.pack(fill="x", pady=(0, 15))
        tk.Label(header, text="🧑‍🤝‍🧑 Patient Registration", font=("Arial", 18, "bold"),
                 bg="#2c3e50", fg="white").pack(pady=10)

        form = ttk.Frame(main_frame, padding="20")
        form.pack(fill="both", expand=True)

        ttk.Label(form, text="Name:").grid(row=0, column=0, sticky="e", pady=5, padx=5)
        self.name_entry = ttk.Entry(form, width=30)
        self.name_entry.grid(row=0, column=1, pady=5)

        ttk.Label(form, text="Age:").grid(row=1, column=0, sticky="e", pady=5, padx=5)
        self.age_entry = ttk.Entry(form, width=30)
        self.age_entry.grid(row=1, column=1, pady=5)

        ttk.Label(form, text="Gender:").grid(row=2, column=0, sticky="e", pady=5, padx=5)
        self.gender_combo = ttk.Combobox(form, values=["Male", "Female", "Other"], width=28, state="readonly")
        self.gender_combo.grid(row=2, column=1, pady=5)
        self.gender_combo.current(0)

        ttk.Label(form, text="Phone:").grid(row=3, column=0, sticky="e", pady=5, padx=5)
        self.phone_entry = ttk.Entry(form, width=30)
        self.phone_entry.grid(row=3, column=1, pady=5)

        ttk.Label(form, text="Address:").grid(row=4, column=0, sticky="e", pady=5, padx=5)
        self.address_entry = ttk.Entry(form, width=30)
        self.address_entry.grid(row=4, column=1, pady=5)

        ttk.Label(form, text="Blood Group:").grid(row=5, column=0, sticky="e", pady=5, padx=5)
        self.blood_combo = ttk.Combobox(
            form, values=["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"],
            width=28, state="readonly"
        )
        self.blood_combo.grid(row=5, column=1, pady=5)
        self.blood_combo.current(0)

        ttk.Label(form, text="Medical History:").grid(row=6, column=0, sticky="e", pady=5, padx=5)
        self.history_entry = ttk.Entry(form, width=30)
        self.history_entry.grid(row=6, column=1, pady=5)

        ttk.Label(form, text="Status:").grid(row=7, column=0, sticky="e", pady=5, padx=5)
        self.status_combo = ttk.Combobox(form, values=["Active", "Inactive"], width=28, state="readonly")
        self.status_combo.grid(row=7, column=1, pady=5)
        self.status_combo.current(0)

        btn_frame = ttk.Frame(form)
        btn_frame.grid(row=8, column=0, columnspan=2, pady=20)
        for text, cmd, color in [("Patient Registration", self.save_patient, "#28a745"),
                                 ("Clear", self.clear_fields, "#007bff"),
                                 ("Close", self.root.destroy, "#dc3545")]:
            btn = tk.Button(btn_frame, text=text, command=cmd, bg=color, fg="white",
                            font=("Arial", 10, "bold"), padx=12, pady=2, relief="raised", bd=2)
            btn.pack(side="left", padx=5)

    def center_window(self, w, h):
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        x, y = (sw - w) // 2, (sh - h) // 2
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    # ----- save_patient and clear_fields unchanged -----
    def save_patient(self):
        name = self.name_entry.get().strip()
        age = self.age_entry.get().strip()
        gender = self.gender_combo.get()
        phone = self.phone_entry.get().strip()
        address = self.address_entry.get().strip()
        blood_group = self.blood_combo.get()
        medical_history = self.history_entry.get().strip()
        status = self.status_combo.get()

        if not all([name, age, gender, phone, address, blood_group, medical_history, status]):
            messagebox.showwarning("Warning", "Please fill all fields")
            return

        try:
            age = int(age)
        except ValueError:
            messagebox.showwarning("Warning", "Age must be a number")
            return

        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            query = """INSERT INTO Patient (name, age, gender, phone, address, blood_group, medical_history, status)
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s)"""
            cursor.execute(query, (name, age, gender, phone, address, blood_group, medical_history, status))
            conn.commit()
            messagebox.showinfo("Success", "Patient Registration Successfully")
            self.clear_fields()
        except Exception as e:
            messagebox.showerror("Database Error", str(e))
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    def clear_fields(self):
        self.name_entry.delete(0, tk.END)
        self.age_entry.delete(0, tk.END)
        self.gender_combo.current(0)
        self.phone_entry.delete(0, tk.END)
        self.address_entry.delete(0, tk.END)
        self.blood_combo.current(0)
        self.history_entry.delete(0, tk.END)
        self.status_combo.current(0)


if __name__ == "__main__":
    root = tk.Tk()
    app = AddPatient(root)
    root.mainloop()