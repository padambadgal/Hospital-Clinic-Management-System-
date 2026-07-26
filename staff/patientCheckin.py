import tkinter as tk
from tkinter import ttk, messagebox
from connection import get_connection


class PatientCheckin:
    def __init__(self, root):
        self.root = root
        self.root.title("Patient Check In")
        self.root.geometry("500x300")
        self.root.resizable(False, False)

        frame = ttk.Frame(self.root, padding="20")
        frame.pack(fill="both", expand=True)

        # Load patients
        self.patients = self.get_patients()
        patient_names = [p['name'] for p in self.patients]

        ttk.Label(frame, text="Select Patient:").grid(row=0, column=0, sticky="e", pady=5)
        self.patient_combo = ttk.Combobox(frame, values=patient_names, width=28)
        self.patient_combo.grid(row=0, column=1, pady=5)

        ttk.Label(frame, text="Check-in Note:").grid(row=1, column=0, sticky="e", pady=5)
        self.note_entry = ttk.Entry(frame, width=30)
        self.note_entry.grid(row=1, column=1, pady=5)

        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=2, column=0, columnspan=2, pady=20)

        checkin_btn = ttk.Button(btn_frame, text="Check In", command=self.check_in)
        checkin_btn.pack(side="left", padx=5)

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
            return []
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    def check_in(self):
        patient_name = self.patient_combo.get().strip()
        note = self.note_entry.get().strip()
        if not patient_name:
            messagebox.showwarning("Warning", "Please select a patient")
            return

        # Find patient id
        patient_id = None
        for p in self.patients:
            if p['name'] == patient_name:
                patient_id = p['id']
                break
        if not patient_id:
            messagebox.showerror("Error", "Invalid patient")
            return

        # For simplicity, we just display a message. In real system, we'd update a check-in table.
        messagebox.showinfo("Check In", f"Patient {patient_name} checked in successfully.\nNote: {note}")
        self.clear_fields()

    def clear_fields(self):
        self.patient_combo.set("")
        self.note_entry.delete(0, tk.END)


if __name__ == "__main__":
    root = tk.Tk()
    app = PatientCheckin(root)
    root.mainloop()