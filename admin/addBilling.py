import tkinter as tk
from tkinter import ttk, messagebox
from connection import get_connection


class AddBilling:
    def __init__(self, root):
        self.root = root
        self.root.title("Add Billing")
        self.root.geometry("500x400")
        self.root.resizable(False, False)

        frame = ttk.Frame(self.root, padding="20")
        frame.pack(fill="both", expand=True)

        # Load patients and appointments
        self.patients = self.get_patients()
        self.appointments = self.get_appointments()

        ttk.Label(frame, text="Patient:").grid(row=0, column=0, sticky="e", pady=5)
        self.patient_combo = ttk.Combobox(frame, values=[p['name'] for p in self.patients], width=28)
        self.patient_combo.grid(row=0, column=1, pady=5)

        ttk.Label(frame, text="Appointment:").grid(row=1, column=0, sticky="e", pady=5)
        self.appointment_combo = ttk.Combobox(frame, values=[f"{a['id']} - {a['date']}" for a in self.appointments], width=28)
        self.appointment_combo.grid(row=1, column=1, pady=5)

        ttk.Label(frame, text="Total Amount:").grid(row=2, column=0, sticky="e", pady=5)
        self.total_entry = ttk.Entry(frame, width=30)
        self.total_entry.grid(row=2, column=1, pady=5)

        ttk.Label(frame, text="Paid Amount:").grid(row=3, column=0, sticky="e", pady=5)
        self.paid_entry = ttk.Entry(frame, width=30)
        self.paid_entry.grid(row=3, column=1, pady=5)

        ttk.Label(frame, text="Payment Status:").grid(row=4, column=0, sticky="e", pady=5)
        self.status_combo = ttk.Combobox(frame, values=["Paid", "Unpaid", "Partial"], width=28)
        self.status_combo.grid(row=4, column=1, pady=5)
        self.status_combo.current(0)

        # Buttons
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=5, column=0, columnspan=2, pady=20)

        save_btn = ttk.Button(btn_frame, text="Save", command=self.save_billing)
        save_btn.pack(side="left", padx=5)

        clear_btn = ttk.Button(btn_frame, text="Clear", command=self.clear_fields)
        clear_btn.pack(side="left", padx=5)

        close_btn = ttk.Button(btn_frame, text="Close", command=self.root.destroy)
        close_btn.pack(side="left", padx=5)

    def get_patients(self):
        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT id, name FROM Patient")
            return cursor.fetchall()
        except Exception as e:
            return []
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    def get_appointments(self):
        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT id, appointment_date as date FROM Appointment")
            return cursor.fetchall()
        except Exception as e:
            return []
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    def save_billing(self):
        patient_name = self.patient_combo.get().strip()
        appt_str = self.appointment_combo.get().strip()
        total = self.total_entry.get().strip()
        paid = self.paid_entry.get().strip()
        payment_status = self.status_combo.get()

        if not all([patient_name, appt_str, total, paid, payment_status]):
            messagebox.showwarning("Warning", "Please fill all fields")
            return

        try:
            total = float(total)
            paid = float(paid)
        except ValueError:
            messagebox.showwarning("Warning", "Amounts must be numbers")
            return

        # Get patient_id and appointment_id
        patient_id = None
        appt_id = None
        for p in self.patients:
            if p['name'] == patient_name:
                patient_id = p['id']
                break
        for a in self.appointments:
            if f"{a['id']} - {a['date']}" == appt_str:
                appt_id = a['id']
                break
        if not patient_id or not appt_id:
            messagebox.showerror("Error", "Invalid patient or appointment")
            return

        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            query = """INSERT INTO Billing (patient_id, appointment_id, total_amount, paid_amount, payment_status)
                       VALUES (%s, %s, %s, %s, %s)"""
            cursor.execute(query, (patient_id, appt_id, total, paid, payment_status))
            conn.commit()
            messagebox.showinfo("Success", "Billing Record Added Successfully")
            self.clear_fields()
        except Exception as e:
            messagebox.showerror("Database Error", str(e))
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    def clear_fields(self):
        self.patient_combo.set("")
        self.appointment_combo.set("")
        self.total_entry.delete(0, tk.END)
        self.paid_entry.delete(0, tk.END)
        self.status_combo.current(0)


if __name__ == "__main__":
    root = tk.Tk()
    app = AddBilling(root)
    root.mainloop()