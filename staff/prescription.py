import tkinter as tk
from tkinter import ttk, messagebox
from connection import get_connection


class Prescription:
    def __init__(self, root):
        self.root = root
        self.root.title("Prescription")
        self.root.resizable(False, False)

        # Center window
        window_width = 500
        window_height = 380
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

        # Fields
        ttk.Label(form, text="Patient:").grid(row=0, column=0, sticky="e", pady=5, padx=5)
        self.patient_combo = ttk.Combobox(
            form,
            values=[p['name'] for p in self.patients],
            width=28,
            state="readonly"
        )
        self.patient_combo.grid(row=0, column=1, pady=5)

        ttk.Label(form, text="Medicine:").grid(row=1, column=0, sticky="e", pady=5, padx=5)
        self.medicine_combo = ttk.Combobox(
            form,
            values=[m['name'] for m in self.medicines],
            width=28,
            state="readonly"
        )
        self.medicine_combo.grid(row=1, column=1, pady=5)

        ttk.Label(form, text="Dosage:").grid(row=2, column=0, sticky="e", pady=5, padx=5)
        self.dosage_entry = ttk.Entry(form, width=30)
        self.dosage_entry.grid(row=2, column=1, pady=5)

        ttk.Label(form, text="Instructions:").grid(row=3, column=0, sticky="e", pady=5, padx=5)
        self.instructions_entry = ttk.Entry(form, width=30)
        self.instructions_entry.grid(row=3, column=1, pady=5)

        # ----- Colored Buttons -----
        btn_frame = ttk.Frame(form)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=20)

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

        # ----- Insert into Prescription table -----
        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            query = """INSERT INTO Prescription (patient_id, medicine_id, dosage, instructions, prescribed_date)
                       VALUES (%s, %s, %s, %s, CURDATE())"""
            cursor.execute(query, (patient_id, medicine_id, dosage, instructions))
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
        self.medicine_combo.set("")
        self.dosage_entry.delete(0, tk.END)
        self.instructions_entry.delete(0, tk.END)


if __name__ == "__main__":
    root = tk.Tk()
    app = Prescription(root)
    root.mainloop()