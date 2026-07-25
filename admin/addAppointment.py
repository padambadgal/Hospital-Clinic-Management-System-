import tkinter as tk
from tkinter import ttk, messagebox
from connection import get_connection


class AddAppointment:
    def __init__(self, root):
        self.root = root
        self.root.title("Add Appointment")
        self.root.geometry("500x400")
        self.root.resizable(False, False)

        frame = ttk.Frame(self.root, padding="20")
        frame.pack(fill="both", expand=True)

        # Load patients and doctors for comboboxes
        self.patients = self.get_patients()
        self.doctors = self.get_doctors()

        # Fields
        ttk.Label(frame, text="Patient:").grid(row=0, column=0, sticky="e", pady=5)
        self.patient_combo = ttk.Combobox(frame, values=[p['name'] for p in self.patients], width=28)
        self.patient_combo.grid(row=0, column=1, pady=5)

        ttk.Label(frame, text="Doctor:").grid(row=1, column=0, sticky="e", pady=5)
        self.doctor_combo = ttk.Combobox(frame, values=[d['name'] for d in self.doctors], width=28)
        self.doctor_combo.grid(row=1, column=1, pady=5)

        ttk.Label(frame, text="Date (YYYY-MM-DD):").grid(row=2, column=0, sticky="e", pady=5)
        self.date_entry = ttk.Entry(frame, width=30)
        self.date_entry.grid(row=2, column=1, pady=5)

        ttk.Label(frame, text="Time (HH:MM:SS):").grid(row=3, column=0, sticky="e", pady=5)
        self.time_entry = ttk.Entry(frame, width=30)
        self.time_entry.grid(row=3, column=1, pady=5)

        ttk.Label(frame, text="Status:").grid(row=4, column=0, sticky="e", pady=5)
        self.status_combo = ttk.Combobox(frame, values=["Scheduled", "Completed", "Cancelled"], width=28)
        self.status_combo.grid(row=4, column=1, pady=5)
        self.status_combo.current(0)

        # Buttons
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=5, column=0, columnspan=2, pady=20)

        save_btn = ttk.Button(btn_frame, text="Save", command=self.save_appointment)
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
            cursor.execute("SELECT id, name FROM Patient WHERE status='Active'")
            return cursor.fetchall()
        except Exception as e:
            messagebox.showerror("Database Error", str(e))
            return []
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    def get_doctors(self):
        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT id, name FROM Doctor WHERE status='Active'")
            return cursor.fetchall()
        except Exception as e:
            messagebox.showerror("Database Error", str(e))
            return []
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    def save_appointment(self):
        patient_name = self.patient_combo.get().strip()
        doctor_name = self.doctor_combo.get().strip()
        date = self.date_entry.get().strip()
        time = self.time_entry.get().strip()
        status = self.status_combo.get()

        if not all([patient_name, doctor_name, date, time, status]):
            messagebox.showwarning("Warning", "Please fill all fields")
            return

        # Get patient_id and doctor_id from names
        patient_id = None
        doctor_id = None
        for p in self.patients:
            if p['name'] == patient_name:
                patient_id = p['id']
                break
        for d in self.doctors:
            if d['name'] == doctor_name:
                doctor_id = d['id']
                break

        if not patient_id or not doctor_id:
            messagebox.showerror("Error", "Invalid patient or doctor selection")
            return

        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            query = """INSERT INTO Appointment (patient_id, doctor_id, appointment_date, appointment_time, status)
                       VALUES (%s, %s, %s, %s, %s)"""
            cursor.execute(query, (patient_id, doctor_id, date, time, status))
            conn.commit()
            messagebox.showinfo("Success", "Appointment Added Successfully")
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
        self.doctor_combo.set("")
        self.date_entry.delete(0, tk.END)
        self.time_entry.delete(0, tk.END)
        self.status_combo.current(0)


if __name__ == "__main__":
    root = tk.Tk()
    app = AddAppointment(root)
    root.mainloop()