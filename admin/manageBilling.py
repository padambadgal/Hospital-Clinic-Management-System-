import tkinter as tk
from tkinter import ttk, messagebox
from connection import get_connection

class ManageBilling:
    def __init__(self, root):
        self.root = root
        self.root.title("Manage Billing")
        self.root.resizable(False, False)

        w, h = 1000, 550
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        x, y = (sw - w) // 2, (sh - h) // 2
        self.root.geometry(f"{w}x{h}+{x}+{y}")

        header = tk.Frame(self.root, bg="#2c3e50", height=60)
        header.pack(fill="x", pady=(0, 10))
        tk.Label(header, text="💰 Manage Billing", font=("Arial", 18, "bold"),
                 bg="#2c3e50", fg="white").pack(pady=10)

        # Search Frame
        search_frame = ttk.LabelFrame(self.root, text="Search", padding="10")
        search_frame.pack(fill="x", padx=10, pady=5)
        ttk.Label(search_frame, text="Search by Patient/ID:").pack(side="left", padx=5)
        self.search_entry = ttk.Entry(search_frame, width=30)
        self.search_entry.pack(side="left", padx=5)
        search_btn = ttk.Button(search_frame, text="Search", command=self.search_records)
        search_btn.pack(side="left", padx=5)
        refresh_btn = ttk.Button(search_frame, text="Refresh", command=self.refresh_data)
        refresh_btn.pack(side="left", padx=5)

        # Treeview
        tree_frame = ttk.Frame(self.root)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=5)
        columns = ("ID", "Patient", "Appointment", "Total", "Paid", "Payment Status", "Billing Date")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings")
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)

        btn_frame = ttk.Frame(self.root)
        btn_frame.pack(pady=10)
        for text, cmd, color in [("Update", self.open_update_window, "#28a745"),
                                 ("Delete", self.delete_record, "#dc3545"),
                                 ("Close", self.root.destroy, "#6c757d")]:
            btn = tk.Button(btn_frame, text=text, command=cmd, bg=color, fg="white",
                            font=("Arial", 10, "bold"), padx=10, pady=2, relief="raised", bd=2)
            btn.pack(side="left", padx=10)

        self.load_data()

    # ----- Refresh method with message -----
    def refresh_data(self):
        self.load_data()
        messagebox.showinfo("Refresh", "Data refreshed successfully!",parent=self.root)

    # ----- Helper methods to get combos -----
    def get_patient_names(self):
        """Returns list of patient names."""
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

    def get_appointment_display(self):
        """Returns list of appointment display strings (ID - Date)."""
        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT id, appointment_date FROM Appointment")
            rows = cursor.fetchall()
            return [(row['id'], f"{row['id']} - {row['appointment_date']}") for row in rows]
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
            query = """SELECT b.id, p.name as patient_name, a.appointment_date,
                              b.total_amount, b.paid_amount, b.payment_status, b.billing_date
                       FROM Billing b
                       JOIN Patient p ON b.patient_id = p.id
                       JOIN Appointment a ON b.appointment_id = a.id"""
            cursor.execute(query)
            rows = cursor.fetchall()
            for row in rows:
                self.tree.insert("", "end", values=(row['id'], row['patient_name'], row['appointment_date'],
                                                    row['total_amount'], row['paid_amount'],
                                                    row['payment_status'], row['billing_date']))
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
            query = """SELECT b.id, p.name as patient_name, a.appointment_date,
                              b.total_amount, b.paid_amount, b.payment_status, b.billing_date
                       FROM Billing b
                       JOIN Patient p ON b.patient_id = p.id
                       JOIN Appointment a ON b.appointment_id = a.id
                       WHERE p.name LIKE %s OR b.id LIKE %s"""
            like = f"%{keyword}%"
            cursor.execute(query, (like, like))
            rows = cursor.fetchall()
            if not rows:
                messagebox.showinfo("Info", "No Record Found",parent=self.root)
            for row in rows:
                self.tree.insert("", "end", values=(row['id'], row['patient_name'], row['appointment_date'],
                                                    row['total_amount'], row['paid_amount'],
                                                    row['payment_status'], row['billing_date']))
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
        bill_id = self.get_selected_id()
        if bill_id is None:
            return

        # Fetch full billing record from DB (including patient_id and appointment_id)
        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            query = """SELECT b.id, b.patient_id, b.appointment_id, b.total_amount, b.paid_amount,
                              b.payment_status, b.billing_date, p.name as patient_name, a.appointment_date
                       FROM Billing b
                       JOIN Patient p ON b.patient_id = p.id
                       JOIN Appointment a ON b.appointment_id = a.id
                       WHERE b.id = %s"""
            cursor.execute(query, (bill_id,))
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

        # Get fresh lists for combos
        patients = self.get_patient_names()        # list of (id, name)
        appointments = self.get_appointment_display()  # list of (id, display_string)

        # Create update window
        update_win = tk.Toplevel(self.root)
        update_win.title("Update Billing")
        update_win.geometry("500x380")
        update_win.resizable(False, False)
        update_win.grab_set()

        # Heading
        heading = ttk.Label(update_win, text="Update Billing", font=("Arial", 14, "bold"))
        heading.pack(pady=(10, 0))

        fields_frame = ttk.LabelFrame(update_win, text="Billing Details", padding="10")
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

        # Row 2: Appointment
        ttk.Label(fields_frame, text="Appointment:").grid(row=2, column=0, sticky="e", pady=5, padx=5)
        appt_display_list = [a[1] for a in appointments]
        current_appt_display = None
        for appt_id, display in appointments:
            if appt_id == record['appointment_id']:
                current_appt_display = display
                break
        if current_appt_display is None:
            current_appt_display = ""
        appt_var = tk.StringVar(value=current_appt_display)
        appt_combo = ttk.Combobox(fields_frame, textvariable=appt_var,
                                  values=appt_display_list, width=22, state="readonly")
        appt_combo.grid(row=2, column=1, pady=5)

        # Row 3: Total Amount
        ttk.Label(fields_frame, text="Total Amount:").grid(row=3, column=0, sticky="e", pady=5, padx=5)
        total_var = tk.StringVar(value=str(record['total_amount']))
        total_entry = ttk.Entry(fields_frame, textvariable=total_var, width=25)
        total_entry.grid(row=3, column=1, pady=5)

        # Row 4: Paid Amount
        ttk.Label(fields_frame, text="Paid Amount:").grid(row=4, column=0, sticky="e", pady=5, padx=5)
        paid_var = tk.StringVar(value=str(record['paid_amount']))
        paid_entry = ttk.Entry(fields_frame, textvariable=paid_var, width=25)
        paid_entry.grid(row=4, column=1, pady=5)

        # Row 5: Payment Status
        ttk.Label(fields_frame, text="Payment Status:").grid(row=5, column=0, sticky="e", pady=5, padx=5)
        status_var = tk.StringVar(value=record['payment_status'])
        status_combo = ttk.Combobox(fields_frame, textvariable=status_var,
                                    values=["Paid", "Unpaid", "Partial"], width=22, state="readonly")
        status_combo.grid(row=5, column=1, pady=5)

        # ----- Colored Buttons for update window -----
        btn_frame = ttk.Frame(update_win)
        btn_frame.pack(pady=10)

        def save_changes():
            patient_name = patient_var.get().strip()
            appt_display = appt_var.get().strip()
            total_str = total_var.get().strip()
            paid_str = paid_var.get().strip()
            payment_status = status_var.get()

            if not all([patient_name, appt_display, total_str, paid_str, payment_status]):
                messagebox.showwarning("Warning", "Please fill all fields.",parent=self.root)
                return

            try:
                total = float(total_str)
                paid = float(paid_str)
            except ValueError:
                messagebox.showwarning("Warning", "Amounts must be numbers.",parent=self.root)
                return

            patient_id = None
            for pid, pname in patients:
                if pname == patient_name:
                    patient_id = pid
                    break
            appt_id = None
            for aid, display in appointments:
                if display == appt_display:
                    appt_id = aid
                    break

            if patient_id is None:
                messagebox.showerror("Error", "Selected patient not found.",parent=self.root)
                return
            if appt_id is None:
                messagebox.showerror("Error", "Selected appointment not found.",parent=self.root)
                return

            conn = None
            cursor = None
            try:
                conn = get_connection()
                cursor = conn.cursor()
                query = """UPDATE Billing SET patient_id=%s, appointment_id=%s, total_amount=%s,
                           paid_amount=%s, payment_status=%s WHERE id=%s"""
                cursor.execute(query, (patient_id, appt_id, total, paid, payment_status, record['id']))
                conn.commit()
                messagebox.showinfo("Success", "Billing record updated successfully.",parent=self.root)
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
        bill_id = self.get_selected_id()
        if bill_id is None:
            return

        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this billing record?",parent=self.root):
            conn = None
            cursor = None
            try:
                conn = get_connection()
                cursor = conn.cursor()
                cursor.execute("DELETE FROM Billing WHERE id = %s", (bill_id,))
                conn.commit()
                messagebox.showinfo("Success", "Billing record deleted successfully.",parent=self.root)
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
    app = ManageBilling(root)
    root.mainloop()