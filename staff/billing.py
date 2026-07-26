import tkinter as tk
from tkinter import ttk, messagebox
from connection import get_connection


class AddBilling:
    def __init__(self, root):
        self.root = root
        self.root.title("Create Billing")
        self.root.resizable(False, False)

        window_width, window_height = 500, 480
        self.center_window(window_width, window_height)

        main_frame = ttk.Frame(self.root, padding="0")
        main_frame.pack(fill="both", expand=True)

        # Header
        header = tk.Frame(main_frame, bg="#2c3e50", height=60)
        header.pack(fill="x", pady=(0, 15))
        tk.Label(header, text="💰 Create Billing", font=("Arial", 18, "bold"),
                 bg="#2c3e50", fg="white").pack(pady=10)

        form = ttk.Frame(main_frame, padding="20")
        form.pack(fill="both", expand=True)

        # Load patients
        self.patients = self.get_patients()

        # Patient selection
        ttk.Label(form, text="Patient:").grid(row=0, column=0, sticky="e", pady=5, padx=5)
        self.patient_combo = ttk.Combobox(
            form,
            values=[p['name'] for p in self.patients],
            width=28,
            state="readonly"
        )
        self.patient_combo.grid(row=0, column=1, pady=5)
        self.patient_combo.bind("<<ComboboxSelected>>", self.load_appointments)

        # Appointment selection (populated dynamically)
        ttk.Label(form, text="Appointment:").grid(row=1, column=0, sticky="e", pady=5, padx=5)
        self.appointment_combo = ttk.Combobox(
            form,
            values=[],
            width=28,
            state="readonly"
        )
        self.appointment_combo.grid(row=1, column=1, pady=5)
        self.appointment_combo.bind("<<ComboboxSelected>>", self.set_total_amount)

        # Total Amount (auto-filled)
        ttk.Label(form, text="Total Amount:").grid(row=2, column=0, sticky="e", pady=5, padx=5)
        self.total_entry = ttk.Entry(form, width=30, state="readonly")
        self.total_entry.grid(row=2, column=1, pady=5)

        # Paid Amount (user enters)
        ttk.Label(form, text="Paid Amount:").grid(row=3, column=0, sticky="e", pady=5, padx=5)
        self.paid_entry = ttk.Entry(form, width=30)
        self.paid_entry.grid(row=3, column=1, pady=5)
        self.paid_entry.bind("<KeyRelease>", self.update_payment_status)

        # Payment Status (auto-updated)
        ttk.Label(form, text="Payment Status:").grid(row=4, column=0, sticky="e", pady=5, padx=5)
        self.status_combo = ttk.Combobox(
            form,
            values=["Paid", "Partial", "Unpaid"],
            width=28,
            state="readonly"
        )
        self.status_combo.grid(row=4, column=1, pady=5)
        self.status_combo.current(2)  # Default: Unpaid

        # Store selected appointment data for later use
        self.selected_appointment = None

        # Buttons
        btn_frame = ttk.Frame(form)
        btn_frame.grid(row=5, column=0, columnspan=2, pady=20)
        for text, cmd, color in [
            ("Create Billing", self.save_billing, "#28a745"),
            ("Clear", self.clear_fields, "#007bff"),
            ("Close", self.root.destroy, "#dc3545")
        ]:
            btn = tk.Button(
                btn_frame, text=text, command=cmd,
                bg=color, fg="white", font=("Arial", 10, "bold"),
                padx=12, pady=2, relief="raised", bd=2
            )
            btn.pack(side="left", padx=5)

    def center_window(self, w, h):
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        x, y = (sw - w) // 2, (sh - h) // 2
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    # ----- Database helpers -----
    def get_patients(self):
        """Fetch all active patients."""
        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT id, name FROM Patient WHERE status = 'Active'")
            return cursor.fetchall()
        except Exception as e:
            return []
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    def get_appointments_for_patient(self, patient_id):
        """Fetch appointments for a given patient with doctor and fee info."""
        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            query = """
                SELECT a.id, a.appointment_date, a.appointment_time,
                       d.id as doctor_id, d.name as doctor_name, d.consultation_fee
                FROM Appointment a
                JOIN Doctor d ON a.doctor_id = d.id
                WHERE a.patient_id = %s AND a.status IN ('Scheduled', 'Completed')
                ORDER BY a.appointment_date DESC
            """
            cursor.execute(query, (patient_id,))
            return cursor.fetchall()
        except Exception as e:
            return []
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    # ----- UI event handlers -----
    def load_appointments(self, event=None):
        """Populate appointment dropdown with only this patient's appointments."""
        patient_name = self.patient_combo.get().strip()
        if not patient_name:
            self.appointment_combo['values'] = []
            self.appointment_combo.set("")
            return

        # Find patient id
        patient_id = None
        for p in self.patients:
            if p['name'] == patient_name:
                patient_id = p['id']
                break
        if not patient_id:
            self.appointment_combo['values'] = []
            self.appointment_combo.set("")
            return

        # Fetch appointments
        appointments = self.get_appointments_for_patient(patient_id)
        if not appointments:
            self.appointment_combo['values'] = ["No appointments found"]
            self.appointment_combo.set("No appointments found")
            return

        # Store full appointment data in a dict for later retrieval
        self.appointment_data = {}
        display_list = []
        for appt in appointments:
            display = f"{appt['id']} - {appt['appointment_date']} {appt['appointment_time']} ({appt['doctor_name']})"
            self.appointment_data[display] = appt
            display_list.append(display)

        self.appointment_combo['values'] = display_list
        if display_list:
            self.appointment_combo.set(display_list[0])
            self.set_total_amount()  # auto‑fill first appointment

    def set_total_amount(self, event=None):
        """Auto‑fill total amount with doctor's consultation fee."""
        selection = self.appointment_combo.get().strip()
        if not selection or selection == "No appointments found":
            self.total_entry.config(state="normal")
            self.total_entry.delete(0, tk.END)
            self.total_entry.config(state="readonly")
            return

        appt = self.appointment_data.get(selection)
        if appt:
            self.selected_appointment = appt
            fee = appt['consultation_fee']
            self.total_entry.config(state="normal")
            self.total_entry.delete(0, tk.END)
            self.total_entry.insert(0, f"{fee:.2f}")
            self.total_entry.config(state="readonly")
            self.update_payment_status()  # update status based on paid amount

    def update_payment_status(self, event=None):
        """Auto‑set payment status based on total and paid amounts."""
        total_str = self.total_entry.get().strip()
        paid_str = self.paid_entry.get().strip()
        if not total_str or not paid_str:
            self.status_combo.set("Unpaid")
            return

        try:
            total = float(total_str)
            paid = float(paid_str)
        except ValueError:
            self.status_combo.set("Unpaid")
            return

        if paid <= 0:
            self.status_combo.set("Unpaid")
        elif paid >= total:
            self.status_combo.set("Paid")
        else:
            self.status_combo.set("Partial")

    # ----- Save billing record -----
    def save_billing(self):
        patient_name = self.patient_combo.get().strip()
        appt_display = self.appointment_combo.get().strip()
        total_str = self.total_entry.get().strip()
        paid_str = self.paid_entry.get().strip()
        payment_status = self.status_combo.get()

        if not patient_name:
            messagebox.showwarning("Warning", "Please select a patient")
            return
        if not appt_display or appt_display == "No appointments found":
            messagebox.showwarning("Warning", "Please select a valid appointment")
            return
        if not total_str or not paid_str:
            messagebox.showwarning("Warning", "Please fill all amount fields")
            return

        try:
            total = float(total_str)
            paid = float(paid_str)
        except ValueError:
            messagebox.showwarning("Warning", "Amounts must be numbers")
            return

        # Get patient id
        patient_id = None
        for p in self.patients:
            if p['name'] == patient_name:
                patient_id = p['id']
                break
        if not patient_id:
            messagebox.showerror("Error", "Patient not found")
            return

        # Get appointment id from stored data
        appt = self.appointment_data.get(appt_display)
        if not appt:
            messagebox.showerror("Error", "Appointment not found")
            return
        appt_id = appt['id']

        # Insert into Billing
        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            query = """INSERT INTO Billing (patient_id, appointment_id, total_amount, paid_amount, payment_status)
                       VALUES (%s, %s, %s, %s, %s)"""
            cursor.execute(query, (patient_id, appt_id, total, paid, payment_status))
            conn.commit()
            messagebox.showinfo("Success", "Billing record added successfully.")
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
        self.appointment_combo['values'] = []
        self.total_entry.config(state="normal")
        self.total_entry.delete(0, tk.END)
        self.total_entry.config(state="readonly")
        self.paid_entry.delete(0, tk.END)
        self.status_combo.set("Unpaid")
        self.selected_appointment = None
        self.appointment_data = {}


if __name__ == "__main__":
    root = tk.Tk()
    app = AddBilling(root)
    root.mainloop()