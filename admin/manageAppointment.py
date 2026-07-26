import tkinter as tk
from tkinter import ttk, messagebox
from connection import get_connection

class ManageAppointment:
    def __init__(self, root):
        self.root = root
        self.root.title("Manage Appointment")
        self.root.resizable(False, False)

        w, h = 900, 550
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        x, y = (sw - w) // 2, (sh - h) // 2
        self.root.geometry(f"{w}x{h}+{x}+{y}")

        header = tk.Frame(self.root, bg="#2c3e50", height=60)
        header.pack(fill="x", pady=(0, 10))
        tk.Label(header, text="📅 Manage Appointment", font=("Arial", 18, "bold"),
                 bg="#2c3e50", fg="white").pack(pady=10)

        # Search Frame
        search_frame = ttk.LabelFrame(self.root, text="Search", padding="10")
        search_frame.pack(fill="x", padx=10, pady=5)
        ttk.Label(search_frame, text="Search by Patient/Doctor/ID:").pack(side="left", padx=5)
        self.search_entry = ttk.Entry(search_frame, width=30)
        self.search_entry.pack(side="left", padx=5)
        search_btn = ttk.Button(search_frame, text="Search", command=self.search_records)
        search_btn.pack(side="left", padx=5)
        refresh_btn = ttk.Button(search_frame, text="Refresh", command=self.refresh_data)
        refresh_btn.pack(side="left", padx=5)

        # Treeview
        tree_frame = ttk.Frame(self.root)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=5)
        columns = ("ID", "Patient", "Doctor", "Date", "Time", "Status", "Created At")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings")
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)

        # Buttons
        btn_frame = ttk.Frame(self.root)
        btn_frame.pack(pady=10)
        for text, cmd, color in [("Update", self.open_update_window, "#28a745"),
                                 ("Delete", self.delete_record, "#dc3545"),
                                 ("Close", self.root.destroy, "#6c757d")]:
            btn = tk.Button(btn_frame, text=text, command=cmd, bg=color, fg="white",
                            font=("Arial", 10, "bold"), padx=10, pady=2, relief="raised", bd=2)
            btn.pack(side="left", padx=10)

        self.load_data()

    # ----- Refresh with message -----
    def refresh_data(self):
        self.load_data()
        messagebox.showinfo("Refresh", "Data refreshed successfully!",parent=self.root)

    # ----- Helper to get patient and doctor name lists (used in update window) -----
    def get_patient_names(self):
        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT id, name FROM Patient")
            return [(row['id'], row['name']) for row in cursor.fetchall()]
        except Exception as e:
            return []
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    def get_doctor_names(self):
        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT id, name FROM Doctor")
            return [(row['id'], row['name']) for row in cursor.fetchall()]
        except Exception as e:
            return []
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    # ----- Data Loading & Search -----
    def load_data(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            query = """SELECT a.id, p.name as patient_name, d.name as doctor_name,
                              a.appointment_date, a.appointment_time, a.status, a.created_at
                       FROM Appointment a
                       JOIN Patient p ON a.patient_id = p.id
                       JOIN Doctor d ON a.doctor_id = d.id"""
            cursor.execute(query)
            rows = cursor.fetchall()
            for row in rows:
                self.tree.insert("", "end", values=(row['id'], row['patient_name'], row['doctor_name'],
                                                    row['appointment_date'], row['appointment_time'],
                                                    row['status'], row['created_at']))
        except Exception as e:
            messagebox.showerror("Database Error", str(e))
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    def search_records(self):
        keyword = self.search_entry.get().strip()
        if not keyword:
            self.load_data()
            return

        for item in self.tree.get_children():
            self.tree.delete(item)

        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            query = """SELECT a.id, p.name as patient_name, d.name as doctor_name,
                              a.appointment_date, a.appointment_time, a.status, a.created_at
                       FROM Appointment a
                       JOIN Patient p ON a.patient_id = p.id
                       JOIN Doctor d ON a.doctor_id = d.id
                       WHERE p.name LIKE %s OR d.name LIKE %s OR a.id LIKE %s"""
            like = f"%{keyword}%"
            cursor.execute(query, (like, like, like))
            rows = cursor.fetchall()
            if not rows:
                messagebox.showinfo("Info", "No Record Found",parent=self.root)
            for row in rows:
                self.tree.insert("", "end", values=(row['id'], row['patient_name'], row['doctor_name'],
                                                    row['appointment_date'], row['appointment_time'],
                                                    row['status'], row['created_at']))
        except Exception as e:
            messagebox.showerror("Database Error", str(e))
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    # ----- Helper to get selected ID -----
    def get_selected_id(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a record first.",parent=self.root)
            return None
        values = self.tree.item(selected[0], "values")
        if values:
            return values[0]  # ID is first column
        return None

    # ----- Update: Open new Toplevel window -----
    def open_update_window(self):
        appt_id = self.get_selected_id()
        if appt_id is None:
            return

        # Fetch full record
        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            query = """SELECT a.id, a.patient_id, a.doctor_id, a.appointment_date, a.appointment_time, a.status,
                              p.name as patient_name, d.name as doctor_name
                       FROM Appointment a
                       JOIN Patient p ON a.patient_id = p.id
                       JOIN Doctor d ON a.doctor_id = d.id
                       WHERE a.id = %s"""
            cursor.execute(query, (appt_id,))
            record = cursor.fetchone()
            if not record:
                messagebox.showerror("Error", "Record not found.",parent=self.root)
                return
        except Exception as e:
            messagebox.showerror("Database Error", str(e))
            return
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

        # Get fresh patient and doctor lists
        patients = self.get_patient_names()
        doctors = self.get_doctor_names()

        # Create update window
        update_win = tk.Toplevel(self.root)
        update_win.title("Update Appointment")
        update_win.geometry("450x370")
        update_win.resizable(False, False)
        update_win.grab_set()

        # Heading
        heading = ttk.Label(update_win, text="Update Appointment", font=("Arial", 14, "bold"))
        heading.pack(pady=(10, 0))

        fields_frame = ttk.LabelFrame(update_win, text="Appointment Details", padding="10")
        fields_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Row 0: ID (read-only)
        ttk.Label(fields_frame, text="ID:").grid(row=0, column=0, sticky="e", pady=5, padx=5)
        id_var = tk.StringVar(value=record['id'])
        id_entry = ttk.Entry(fields_frame, textvariable=id_var, state="readonly", width=25)
        id_entry.grid(row=0, column=1, pady=5)

        # Row 1: Patient
        ttk.Label(fields_frame, text="Patient:").grid(row=1, column=0, sticky="e", pady=5, padx=5)
        patient_names = [p[1] for p in patients]
        patient_var = tk.StringVar(value=record['patient_name'])
        patient_combo = ttk.Combobox(fields_frame, textvariable=patient_var,
                                     values=patient_names, width=22, state="readonly")
        patient_combo.grid(row=1, column=1, pady=5)

        # Row 2: Doctor
        ttk.Label(fields_frame, text="Doctor:").grid(row=2, column=0, sticky="e", pady=5, padx=5)
        doctor_names = [d[1] for d in doctors]
        doctor_var = tk.StringVar(value=record['doctor_name'])
        doctor_combo = ttk.Combobox(fields_frame, textvariable=doctor_var,
                                    values=doctor_names, width=22, state="readonly")
        doctor_combo.grid(row=2, column=1, pady=5)

        # Row 3: Date
        ttk.Label(fields_frame, text="Date (YYYY-MM-DD):").grid(row=3, column=0, sticky="e", pady=5, padx=5)
        date_var = tk.StringVar(value=record['appointment_date'])
        date_entry = ttk.Entry(fields_frame, textvariable=date_var, width=25)
        date_entry.grid(row=3, column=1, pady=5)

        # Row 4: Time
        ttk.Label(fields_frame, text="Time (HH:MM:SS):").grid(row=4, column=0, sticky="e", pady=5, padx=5)
        time_var = tk.StringVar(value=record['appointment_time'])
        time_entry = ttk.Entry(fields_frame, textvariable=time_var, width=25)
        time_entry.grid(row=4, column=1, pady=5)

        # Row 5: Status
        ttk.Label(fields_frame, text="Status:").grid(row=5, column=0, sticky="e", pady=5, padx=5)
        status_var = tk.StringVar(value=record['status'])
        status_combo = ttk.Combobox(fields_frame, textvariable=status_var,
                                    values=["Scheduled", "Completed", "Cancelled"],
                                    width=22, state="readonly")
        status_combo.grid(row=5, column=1, pady=5)

        # ----- Colored Buttons for update window -----
        btn_frame = ttk.Frame(update_win)
        btn_frame.pack(pady=10)

        def save_changes():
            patient_name = patient_var.get().strip()
            doctor_name = doctor_var.get().strip()
            date = date_var.get().strip()
            time = time_var.get().strip()
            status = status_var.get()

            if not all([patient_name, doctor_name, date, time, status]):
                messagebox.showwarning("Warning", "Please fill all fields.",parent=self.root)
                return

            # Find IDs
            patient_id = None
            doctor_id = None
            for pid, pname in patients:
                if pname == patient_name:
                    patient_id = pid
                    break
            for did, dname in doctors:
                if dname == doctor_name:
                    doctor_id = did
                    break

            if patient_id is None or doctor_id is None:
                messagebox.showerror("Error", "Invalid patient or doctor selected.",parent=self.root)
                return

            conn = None
            cursor = None
            try:
                conn = get_connection()
                cursor = conn.cursor()
                query = """UPDATE Appointment SET patient_id=%s, doctor_id=%s, appointment_date=%s,
                           appointment_time=%s, status=%s WHERE id=%s"""
                cursor.execute(query, (patient_id, doctor_id, date, time, status, record['id']))
                conn.commit()
                messagebox.showinfo("Success", "Appointment updated successfully.",parent=self.root)
                update_win.destroy()
                self.load_data()
            except Exception as e:
                messagebox.showerror("Database Error", str(e))
            finally:
                if cursor:
                    cursor.close()
                if conn:
                    conn.close()

        save_btn = tk.Button(btn_frame, text="Save", command=save_changes,
                             bg="#28a745", fg="white", font=("Arial", 10, "bold"),
                             padx=10, pady=2, relief="raised", bd=2)
        save_btn.pack(side="left", padx=10)

        cancel_btn = tk.Button(btn_frame, text="Cancel", command=update_win.destroy,
                               bg="#6c757d", fg="white", font=("Arial", 10, "bold"),
                               padx=10, pady=2, relief="raised", bd=2)
        cancel_btn.pack(side="left", padx=10)

    # ----- Delete: Confirm then delete -----
    def delete_record(self):
        appt_id = self.get_selected_id()
        if appt_id is None:
            return

        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this appointment?",parent=self.root):
            conn = None
            cursor = None
            try:
                conn = get_connection()
                cursor = conn.cursor()
                cursor.execute("DELETE FROM Appointment WHERE id = %s", (appt_id,))
                conn.commit()
                messagebox.showinfo("Success", "Appointment deleted successfully.",parent=self.root)
                self.load_data()
            except Exception as e:
                messagebox.showerror("Database Error", str(e))
            finally:
                if cursor:
                    cursor.close()
                if conn:
                    conn.close()


if __name__ == "__main__":
    root = tk.Tk()
    app = ManageAppointment(root)
    root.mainloop()