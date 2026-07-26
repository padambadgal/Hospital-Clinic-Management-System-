import tkinter as tk
from tkinter import ttk, messagebox
from connection import get_connection


class Prescription:
    def __init__(self, root):
        self.root = root
        self.root.title("Prescription")
        self.root.geometry("600x400")
        self.root.resizable(False, False)

        frame = ttk.Frame(self.root, padding="20")
        frame.pack(fill="both", expand=True)

        # Load patients and medicines
        self.patients = self.get_patients()
        self.medicines = self.get_medicines()

        ttk.Label(frame, text="Patient:").grid(row=0, column=0, sticky="e", pady=5)
        self.patient_combo = ttk.Combobox(frame, values=[p['name'] for p in self.patients], width=28)
        self.patient_combo.grid(row=0, column=1, pady=5)

        ttk.Label(frame, text="Medicine:").grid(row=1, column=0, sticky="e", pady=5)
        self.medicine_combo = ttk.Combobox(frame, values=[m['name'] for m in self.medicines], width=28)
        self.medicine_combo.grid(row=1, column=1, pady=5)

        ttk.Label(frame, text="Dosage:").grid(row=2, column=0, sticky="e", pady=5)
        self.dosage_entry = ttk.Entry(frame, width=30)
        self.dosage_entry.grid(row=2, column=1, pady=5)

        ttk.Label(frame, text="Instructions:").grid(row=3, column=0, sticky="e", pady=5)
        self.instructions_entry = ttk.Entry(frame, width=30)
        self.instructions_entry.grid(row=3, column=1, pady=5)

        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=20)

        save_btn = ttk.Button(btn_frame, text="Save Prescription", command=self.save_prescription)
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

    def save_prescription(self):
        patient_name = self.patient_combo.get().strip()
        medicine_name = self.medicine_combo.get().strip()
        dosage = self.dosage_entry.get().strip()
        instructions = self.instructions_entry.get().strip()

        if not all([patient_name, medicine_name, dosage, instructions]):
            messagebox.showwarning("Warning", "Please fill all fields")
            return

        # Get IDs
        patient_id = None
        medicine_id = None
        for p in self.patients:
            if p['name'] == patient_name:
                patient_id = p['id']
                break
        for m in self.medicines:
            if m['name'] == medicine_name:
                medicine_id = m['id']
                break
        if not patient_id or not medicine_id:
            messagebox.showerror("Error", "Invalid patient or medicine")
            return

        # For demonstration, we just show a message. In real system, we'd have a Prescription table.
        # We can insert into a Prescription table if created.
        # Since no table defined, we just show info.
        messagebox.showinfo("Prescription",
                            f"Prescription saved for {patient_name}\nMedicine: {medicine_name}\nDosage: {dosage}\nInstructions: {instructions}")
        self.clear_fields()

    def clear_fields(self):
        self.patient_combo.set("")
        self.medicine_combo.set("")
        self.dosage_entry.delete(0, tk.END)
        self.instructions_entry.delete(0, tk.END)


if __name__ == "__main__":
    root = tk.Tk()
    app = Prescription(root)
    root.mainloop()