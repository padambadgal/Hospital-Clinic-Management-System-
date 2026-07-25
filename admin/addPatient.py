import tkinter as tk
from tkinter import ttk, messagebox
from connection import get_connection


class AddPatient:
    def __init__(self, root):
        self.root = root
        self.root.title("Add Patient")
        self.root.geometry("500x450")
        self.root.resizable(False, False)

        frame = ttk.Frame(self.root, padding="20")
        frame.pack(fill="both", expand=True)

        # Fields
        ttk.Label(frame, text="Name:").grid(row=0, column=0, sticky="e", pady=5)
        self.name_entry = ttk.Entry(frame, width=30)
        self.name_entry.grid(row=0, column=1, pady=5)

        ttk.Label(frame, text="Age:").grid(row=1, column=0, sticky="e", pady=5)
        self.age_entry = ttk.Entry(frame, width=30)
        self.age_entry.grid(row=1, column=1, pady=5)

        ttk.Label(frame, text="Gender:").grid(row=2, column=0, sticky="e", pady=5)
        self.gender_combo = ttk.Combobox(frame, values=["Male", "Female", "Other"], width=28)
        self.gender_combo.grid(row=2, column=1, pady=5)
        self.gender_combo.current(0)

        ttk.Label(frame, text="Phone:").grid(row=3, column=0, sticky="e", pady=5)
        self.phone_entry = ttk.Entry(frame, width=30)
        self.phone_entry.grid(row=3, column=1, pady=5)

        ttk.Label(frame, text="Address:").grid(row=4, column=0, sticky="e", pady=5)
        self.address_entry = ttk.Entry(frame, width=30)
        self.address_entry.grid(row=4, column=1, pady=5)

        ttk.Label(frame, text="Blood Group:").grid(row=5, column=0, sticky="e", pady=5)
        self.blood_combo = ttk.Combobox(frame, values=["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"], width=28)
        self.blood_combo.grid(row=5, column=1, pady=5)
        self.blood_combo.current(0)

        ttk.Label(frame, text="Medical History:").grid(row=6, column=0, sticky="e", pady=5)
        self.history_entry = ttk.Entry(frame, width=30)
        self.history_entry.grid(row=6, column=1, pady=5)

        ttk.Label(frame, text="Status:").grid(row=7, column=0, sticky="e", pady=5)
        self.status_combo = ttk.Combobox(frame, values=["Active", "Inactive"], width=28)
        self.status_combo.grid(row=7, column=1, pady=5)
        self.status_combo.current(0)

        # Buttons
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=8, column=0, columnspan=2, pady=20)

        save_btn = ttk.Button(btn_frame, text="Save", command=self.save_patient)
        save_btn.pack(side="left", padx=5)

        clear_btn = ttk.Button(btn_frame, text="Clear", command=self.clear_fields)
        clear_btn.pack(side="left", padx=5)

        close_btn = ttk.Button(btn_frame, text="Close", command=self.root.destroy)
        close_btn.pack(side="left", padx=5)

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
            messagebox.showinfo("Success", "Patient Added Successfully")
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