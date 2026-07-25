import tkinter as tk
from tkinter import ttk, messagebox
from connection import get_connection


class AddDoctor:
    def __init__(self, root):
        self.root = root
        self.root.title("Add Doctor")
        self.root.geometry("500x450")
        self.root.resizable(False, False)

        frame = ttk.Frame(self.root, padding="20")
        frame.pack(fill="both", expand=True)

        # Fields
        ttk.Label(frame, text="Name:").grid(row=0, column=0, sticky="e", pady=5)
        self.name_entry = ttk.Entry(frame, width=30)
        self.name_entry.grid(row=0, column=1, pady=5)

        ttk.Label(frame, text="Specialization:").grid(row=1, column=0, sticky="e", pady=5)
        self.specialization_entry = ttk.Entry(frame, width=30)
        self.specialization_entry.grid(row=1, column=1, pady=5)

        ttk.Label(frame, text="Qualification:").grid(row=2, column=0, sticky="e", pady=5)
        self.qualification_entry = ttk.Entry(frame, width=30)
        self.qualification_entry.grid(row=2, column=1, pady=5)

        ttk.Label(frame, text="Mobile:").grid(row=3, column=0, sticky="e", pady=5)
        self.mobile_entry = ttk.Entry(frame, width=30)
        self.mobile_entry.grid(row=3, column=1, pady=5)

        ttk.Label(frame, text="Email:").grid(row=4, column=0, sticky="e", pady=5)
        self.email_entry = ttk.Entry(frame, width=30)
        self.email_entry.grid(row=4, column=1, pady=5)

        ttk.Label(frame, text="Consultation Fee:").grid(row=5, column=0, sticky="e", pady=5)
        self.fee_entry = ttk.Entry(frame, width=30)
        self.fee_entry.grid(row=5, column=1, pady=5)

        ttk.Label(frame, text="Availability:").grid(row=6, column=0, sticky="e", pady=5)
        self.availability_combo = ttk.Combobox(frame, values=["Available", "Not Available"], width=28)
        self.availability_combo.grid(row=6, column=1, pady=5)
        self.availability_combo.current(0)

        ttk.Label(frame, text="Status:").grid(row=7, column=0, sticky="e", pady=5)
        self.status_combo = ttk.Combobox(frame, values=["Active", "Inactive"], width=28)
        self.status_combo.grid(row=7, column=1, pady=5)
        self.status_combo.current(0)

        # Buttons
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=8, column=0, columnspan=2, pady=20)

        save_btn = ttk.Button(btn_frame, text="Save", command=self.save_doctor)
        save_btn.pack(side="left", padx=5)

        clear_btn = ttk.Button(btn_frame, text="Clear", command=self.clear_fields)
        clear_btn.pack(side="left", padx=5)

        close_btn = ttk.Button(btn_frame, text="Close", command=self.root.destroy)
        close_btn.pack(side="left", padx=5)

    def save_doctor(self):
        name = self.name_entry.get().strip()
        specialization = self.specialization_entry.get().strip()
        qualification = self.qualification_entry.get().strip()
        mobile = self.mobile_entry.get().strip()
        email = self.email_entry.get().strip()
        fee = self.fee_entry.get().strip()
        availability = self.availability_combo.get()
        status = self.status_combo.get()

        if not all([name, specialization, qualification, mobile, email, fee, availability, status]):
            messagebox.showwarning("Warning", "Please fill all fields")
            return

        try:
            fee = float(fee)
        except ValueError:
            messagebox.showwarning("Warning", "Consultation Fee must be a number")
            return

        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            query = """INSERT INTO Doctor (name, specialization, qualification, mobile, email, 
                       consultation_fee, availability, status)
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s)"""
            cursor.execute(query, (name, specialization, qualification, mobile, email, fee, availability, status))
            conn.commit()
            messagebox.showinfo("Success", "Doctor Added Successfully")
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
        self.specialization_entry.delete(0, tk.END)
        self.qualification_entry.delete(0, tk.END)
        self.mobile_entry.delete(0, tk.END)
        self.email_entry.delete(0, tk.END)
        self.fee_entry.delete(0, tk.END)
        self.availability_combo.current(0)
        self.status_combo.current(0)


if __name__ == "__main__":
    root = tk.Tk()
    app = AddDoctor(root)
    root.mainloop()