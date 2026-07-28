import tkinter as tk
from tkinter import ttk, messagebox
from connection import get_connection


class Prescription:
    def __init__(self, root):
        self.root = root
        self.root.title("Prescription")
        self.root.resizable(False, False)

        # Center window (slightly taller)
        window_width = 500
        window_height = 460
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
        tk.Label(header, text="📋 Prescription", font=("Arial", 18, "bold"),
                 bg="#2c3e50", fg="white").pack(pady=10)

        # ----- Form frame -----
        form = ttk.Frame(main_frame, padding="20")
        form.pack(fill="both", expand=True)

        # Load patients and medicines
        self.patients = self.get_patients()
        self.medicines = self.get_medicines()
        self.appointments = []  # will store appointments for selected patient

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
        self.appointment_combo.bind("<<ComboboxSelected>>", self.set_doctor_from_appointment)

        # Doctor (auto-filled from appointment)
        ttk.Label(form, text="Doctor:").grid(row=2, column=0, sticky="e", pady=5, padx=5)
        self.doctor_combo = ttk.Combobox(
            form,
            values=[],
            width=28,
            state="readonly"
        )
        self.doctor_combo.grid(row=2, column=1, pady=5)

        # Medicine
        ttk.Label(form, text="Medicine:").grid(row=3, column=0, sticky="e", pady=5, padx=5)
        self.medicine_combo = ttk.Combobox(
            form,
            values=[m['name'] for m in self.medicines],
            width=28,
            state="readonly"
        )
        self.medicine_combo.grid(row=3, column=1, pady=5)

        # Dosage
        ttk.Label(form, text="Dosage:").grid(row=4, column=0, sticky="e", pady=5, padx=5)
        self.dosage_entry = ttk.Entry(form, width=30)
        self.dosage_entry.grid(row=4, column=1, pady=5)

        # Instructions
        ttk.Label(form, text="Instructions:").grid(row=5, column=0, sticky="e", pady=5, padx=5)
        self.instructions_entry = ttk.Entry(form, width=30)
        self.instructions_entry.grid(row=5, column=1, pady=5)

        # Store selected appointment data for later use
        self.selected_appointment = None

        # ----- Colored Buttons -----
        btn_frame = ttk.Frame(form)
        btn_frame.grid(row=6, column=0, columnspan=2, pady=20)

        save_btn = tk.Button(
            btn_frame, text="Save Prescription", command=self.save_prescription,
            bg="#28a745", fg="white", font=("Arial", 10, "bold"),
            padx=12, pady=2, relief="raised", bd=2
        )
        save_btn.pack(side="left", padx=5)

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

    def get_medicines(self):
        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT id, name FROM Medicine WHERE status='Active'")
            return cursor.fetchall()
        except Exception as e:
            return []
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    def get_appointments_for_patient(self, patient_id):
        """Fetch appointments for a given patient with doctor info."""
        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            query = """
                SELECT a.id, a.appointment_date, a.appointment_time,
                       d.id as doctor_id, d.name as doctor_name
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

    def load_appointments(self, event=None):
        """Populate appointment dropdown for the selected patient."""
        patient_name = self.patient_combo.get().strip()
        if not patient_name:
            self.appointment_combo['values'] = []
            self.appointment_combo.set("")
            self.doctor_combo['values'] = []
            self.doctor_combo.set("")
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
            self.doctor_combo['values'] = []
            self.doctor_combo.set("")
            return

        # Store full appointment data and create display list
        self.appointment_data = {}
        display_list = []
        for appt in appointments:
            display = f"{appt['id']} - {appt['appointment_date']} {appt['appointment_time']} ({appt['doctor_name']})"
            self.appointment_data[display] = appt
            display_list.append(display)

        self.appointment_combo['values'] = display_list
        if display_list:
            self.appointment_combo.set(display_list[0])
            self.set_doctor_from_appointment()  # auto-fill doctor for the first appointment

    def set_doctor_from_appointment(self, event=None):
        """Auto-fill doctor field and store appointment data."""
        selection = self.appointment_combo.get().strip()
        if not selection or selection == "No appointments found":
            self.doctor_combo['values'] = []
            self.doctor_combo.set("")
            self.selected_appointment = None
            return

        appt = self.appointment_data.get(selection)
        if appt:
            self.selected_appointment = appt
            self.doctor_combo['values'] = [appt['doctor_name']]
            self.doctor_combo.set(appt['doctor_name'])

    def save_prescription(self):
        patient_name = self.patient_combo.get().strip()
        appointment_display = self.appointment_combo.get().strip()
        medicine_name = self.medicine_combo.get().strip()
        dosage = self.dosage_entry.get().strip()
        instructions = self.instructions_entry.get().strip()

        if not all([patient_name, appointment_display, medicine_name, dosage, instructions]):
            messagebox.showwarning("Warning", "Please fill all fields")
            return

        # Get IDs
        patient_id = None
        for p in self.patients:
            if p['name'] == patient_name:
                patient_id = p['id']
                break
        if not patient_id:
            messagebox.showerror("Error", "Invalid patient")
            return

        if appointment_display == "No appointments found":
            messagebox.showwarning("Warning", "No valid appointment selected")
            return

        appt = self.appointment_data.get(appointment_display)
        if not appt:
            messagebox.showerror("Error", "Invalid appointment")
            return
        appointment_id = appt['id']
        doctor_id = appt['doctor_id']

        medicine_id = None
        for m in self.medicines:
            if m['name'] == medicine_name:
                medicine_id = m['id']
                break
        if not medicine_id:
            messagebox.showerror("Error", "Invalid medicine")
            return

        # ----- Insert into Prescription table -----
        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            query = """INSERT INTO Prescription 
                       (patient_id, doctor_id, appointment_id, medicine_id, dosage, instructions, prescribed_date)
                       VALUES (%s, %s, %s, %s, %s, %s, CURDATE())"""
            cursor.execute(query, (patient_id, doctor_id, appointment_id, medicine_id, dosage, instructions))
            conn.commit()
            messagebox.showinfo("Success", "Prescription saved successfully.")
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
        self.doctor_combo.set("")
        self.doctor_combo['values'] = []
        self.medicine_combo.set("")
        self.dosage_entry.delete(0, tk.END)
        self.instructions_entry.delete(0, tk.END)
        self.selected_appointment = None
        self.appointment_data = {}


if __name__ == "__main__":
    root = tk.Tk()
    app = Prescription(root)
    root.mainloop()