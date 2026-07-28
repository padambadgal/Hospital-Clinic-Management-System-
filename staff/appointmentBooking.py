import tkinter as tk
from tkinter import ttk, messagebox
from connection import get_connection

class AddAppointment:
    def __init__(self, root):
        self.root = root
        self.root.title("Booking Appointment")
        self.root.resizable(False, False)

        window_width, window_height = 500, 450
        self.center_window(window_width, window_height)

        main_frame = ttk.Frame(self.root, padding="0")
        main_frame.pack(fill="both", expand=True)

        header = tk.Frame(main_frame, bg="#2c3e50", height=60)
        header.pack(fill="x", pady=(0, 15))
        tk.Label(header, text="📅 Booking Appointment", font=("Arial", 18, "bold"),
                 bg="#2c3e50", fg="white").pack(pady=10)

        form = ttk.Frame(main_frame, padding="20")
        form.pack(fill="both", expand=True)

        self.patients = self.get_patients()
        self.doctors = self.get_doctors()

        ttk.Label(form, text="Patient:").grid(row=0, column=0, sticky="e", pady=5, padx=5)
        self.patient_combo = ttk.Combobox(form, values=[p['name'] for p in self.patients], width=28, state="readonly")
        self.patient_combo.grid(row=0, column=1, pady=5)

        ttk.Label(form, text="Doctor:").grid(row=1, column=0, sticky="e", pady=5, padx=5)
        self.doctor_combo = ttk.Combobox(form, values=[d['name'] for d in self.doctors], width=28, state="readonly")
        self.doctor_combo.grid(row=1, column=1, pady=5)

        ttk.Label(form, text="Date (YYYY-MM-DD):").grid(row=2, column=0, sticky="e", pady=5, padx=5)
        self.date_entry = ttk.Entry(form, width=30)
        self.date_entry.grid(row=2, column=1, pady=5)

        ttk.Label(form, text="Time (HH:MM:SS):").grid(row=3, column=0, sticky="e", pady=5, padx=5)
        self.time_entry = ttk.Entry(form, width=30)
        self.time_entry.grid(row=3, column=1, pady=5)

        ttk.Label(form, text="Status:").grid(row=4, column=0, sticky="e", pady=5, padx=5)
        self.status_combo = ttk.Combobox(form, values=["Pending","Checked In","Completed", "Cancelled"], width=28, state="readonly")
        self.status_combo.grid(row=4, column=1, pady=5)
        self.status_combo.current(0)

        btn_frame = ttk.Frame(form)
        btn_frame.grid(row=5, column=0, columnspan=2, pady=20)
        for text, cmd, color in [("Booking Appointment", self.save_appointment, "#28a745"),
                                 ("Clear", self.clear_fields, "#007bff"),
                                 ("Close", self.root.destroy, "#dc3545")]:
            btn = tk.Button(btn_frame, text=text, command=cmd, bg=color, fg="white",
                            font=("Arial", 10, "bold"), padx=12, pady=2, relief="raised", bd=2)
            btn.pack(side="left", padx=5)

    def center_window(self, w, h):
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        x, y = (sw - w) // 2, (sh - h) // 2
        self.root.geometry(f"{w}x{h}+{x}+{y}")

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
            messagebox.showinfo("Success", "Appointment Booking Successfully")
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