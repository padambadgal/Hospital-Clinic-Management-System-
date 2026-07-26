import tkinter as tk
from tkinter import ttk, messagebox
from connection import get_connection


class PatientCheckin:
    def __init__(self, root):
        self.root = root
        self.root.title("Patient Check In")
        self.root.resizable(False, False)

        # Center window
        window_width = 550
        window_height = 400
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        self.root.geometry(f"{window_width}x{window_height}+{x}+{y}")

        # ----- Main container -----
        main_frame = ttk.Frame(self.root, padding="0")
        main_frame.pack(fill="both", expand=True)

        # ----- Header -----
        header = tk.Frame(main_frame, bg="#2c3e50", height=60)
        header.pack(fill="x", pady=(0, 15))
        tk.Label(header, text="✅ Patient Check In", font=("Arial", 18, "bold"),
                 bg="#2c3e50", fg="white").pack(pady=10)

        # ----- Form frame -----
        form = ttk.Frame(main_frame, padding="20")
        form.pack(fill="both", expand=True)

        # Load patients
        self.patients = self.get_patients()
        patient_names = [p['name'] for p in self.patients]

        # Patient selection
        ttk.Label(form, text="Select Patient:").grid(row=0, column=0, sticky="e", pady=5, padx=5)
        self.patient_combo = ttk.Combobox(
            form,
            values=patient_names,
            width=28,
            state="readonly"
        )
        self.patient_combo.grid(row=0, column=1, pady=5)
        self.patient_combo.bind("<<ComboboxSelected>>", self.load_appointments)

        # Appointment selection (populated dynamically)
        ttk.Label(form, text="Select Appointment:").grid(row=1, column=0, sticky="e", pady=5, padx=5)
        self.appointment_combo = ttk.Combobox(
            form,
            values=[],
            width=28,
            state="readonly"
        )
        self.appointment_combo.grid(row=1, column=1, pady=5)

        # Note (optional)
        ttk.Label(form, text="Check-in Note (optional):").grid(row=2, column=0, sticky="e", pady=5, padx=5)
        self.note_entry = ttk.Entry(form, width=30)
        self.note_entry.grid(row=2, column=1, pady=5)

        # ----- Colored Buttons -----
        btn_frame = ttk.Frame(form)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=20)

        checkin_btn = tk.Button(
            btn_frame, text="Check In", command=self.check_in,
            bg="#28a745", fg="white", font=("Arial", 10, "bold"),
            padx=12, pady=2, relief="raised", bd=2
        )
        checkin_btn.pack(side="left", padx=5)

        clear_btn = tk.Button(
            btn_frame, text="Clear", command=self.clear_fields,
            bg="#007bff", fg="white", font=("Arial", 10, "bold"),
            padx=12, pady=2, relief="raised", bd=2
        )
        clear_btn.pack(side="left", padx=5)

        close_btn = tk.Button(
            btn_frame, text="Close", command=self.root.destroy,
            bg="#dc3545", fg="white", font=("Arial", 10, "bold"),
            padx=12, pady=2, relief="raised", bd=2
        )
        close_btn.pack(side="left", padx=5)

    # ----- Helper methods -----
    def get_patients(self):
        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT id, name FROM Patient WHERE status='Active'")
            return cursor.fetchall()
        except Exception as e:
            return []
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    def load_appointments(self, event=None):
        """Load scheduled appointments for the selected patient."""
        patient_name = self.patient_combo.get().strip()
        if not patient_name:
            self.appointment_combo.set("")
            self.appointment_combo['values'] = []
            return

        # Find patient id
        patient_id = None
        for p in self.patients:
            if p['name'] == patient_name:
                patient_id = p['id']
                break
        if not patient_id:
            self.appointment_combo.set("")
            self.appointment_combo['values'] = []
            return

        # Fetch appointments with status 'Scheduled'
        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            query = """SELECT id, appointment_date, appointment_time 
                       FROM Appointment 
                       WHERE patient_id = %s AND status = 'Scheduled'"""
            cursor.execute(query, (patient_id,))
            rows = cursor.fetchall()
            # Format display: "ID - Date Time"
            display = [f"{row['id']} - {row['appointment_date']} {row['appointment_time']}" for row in rows]
            self.appointment_combo['values'] = display
            if display:
                self.appointment_combo.set(display[0])
            else:
                self.appointment_combo.set("No scheduled appointments")
        except Exception as e:
            messagebox.showerror("Database Error", str(e))
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    def check_in(self):
        patient_name = self.patient_combo.get().strip()
        appt_display = self.appointment_combo.get().strip()
        note = self.note_entry.get().strip()

        if not patient_name:
            messagebox.showwarning("Warning", "Please select a patient")
            return
        if not appt_display or appt_display == "No scheduled appointments":
            messagebox.showwarning("Warning", "Please select a scheduled appointment")
            return

        # Extract appointment ID from display string
        try:
            appt_id = int(appt_display.split(" - ")[0])
        except ValueError:
            messagebox.showerror("Error", "Invalid appointment selection")
            return

        # Update appointment status to 'Checked In'
        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            query = "UPDATE Appointment SET status = 'Checked In' WHERE id = %s"
            cursor.execute(query, (appt_id,))
            conn.commit()
            messagebox.showinfo("Success", f"Patient {patient_name} checked in successfully for appointment {appt_id}.")
            self.clear_fields()
            # Reload appointments for the same patient (so the checked-in one disappears)
            self.load_appointments()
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
        self.note_entry.delete(0, tk.END)


if __name__ == "__main__":
    root = tk.Tk()
    app = PatientCheckin(root)
    root.mainloop()