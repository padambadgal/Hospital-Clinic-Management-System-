import tkinter as tk
from tkinter import ttk, messagebox
from connection import get_connection


class ManagePatient:
    def __init__(self, root):
        self.root = root
        self.root.title("Manage Patient")
        self.root.geometry("1000x550")
        self.root.resizable(False, False)

        # Search Frame
        search_frame = ttk.LabelFrame(self.root, text="Search", padding="10")
        search_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(search_frame, text="Search by Name/Phone/ID:").pack(side="left", padx=5)
        self.search_entry = ttk.Entry(search_frame, width=30)
        self.search_entry.pack(side="left", padx=5)
        search_btn = ttk.Button(search_frame, text="Search", command=self.search_records)
        search_btn.pack(side="left", padx=5)
        refresh_btn = ttk.Button(search_frame, text="Refresh", command=self.load_data)
        refresh_btn.pack(side="left", padx=5)

        # Treeview
        tree_frame = ttk.Frame(self.root)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=5)

        columns = ("ID", "Name", "Age", "Gender", "Phone", "Address",
                   "Blood Group", "Medical History", "Status", "Created At")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings")
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)
        self.tree.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)

        # Buttons (Update, Delete, Close)
        btn_frame = ttk.Frame(self.root)
        btn_frame.pack(pady=10)

        update_btn = ttk.Button(btn_frame, text="Update", command=self.open_update_window)
        update_btn.pack(side="left", padx=10)

        delete_btn = ttk.Button(btn_frame, text="Delete", command=self.delete_record)
        delete_btn.pack(side="left", padx=10)

        close_btn = ttk.Button(btn_frame, text="Close", command=self.root.destroy)
        close_btn.pack(side="left", padx=10)

        self.load_data()

    # ----- Data Loading & Search -----
    def load_data(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM Patient")
            rows = cursor.fetchall()
            for row in rows:
                self.tree.insert("", "end", values=(row['id'], row['name'], row['age'],
                                                    row['gender'], row['phone'], row['address'],
                                                    row['blood_group'], row['medical_history'],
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
            query = """SELECT * FROM Patient 
                       WHERE name LIKE %s OR phone LIKE %s OR id LIKE %s"""
            like = f"%{keyword}%"
            cursor.execute(query, (like, like, like))
            rows = cursor.fetchall()
            if not rows:
                messagebox.showinfo("Info", "No Record Found")
            for row in rows:
                self.tree.insert("", "end", values=(row['id'], row['name'], row['age'],
                                                    row['gender'], row['phone'], row['address'],
                                                    row['blood_group'], row['medical_history'],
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
            messagebox.showwarning("Warning", "Please select a record first.")
            return None
        values = self.tree.item(selected[0], "values")
        if values:
            return values[0]  # ID is first column
        return None

    # ----- Update: Open new Toplevel window -----
    def open_update_window(self):
        patient_id = self.get_selected_id()
        if patient_id is None:
            return

        # Fetch full record from DB
        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM Patient WHERE id = %s", (patient_id,))
            record = cursor.fetchone()
            if not record:
                messagebox.showerror("Error", "Record not found.")
                return
        except Exception as e:
            messagebox.showerror("Database Error", str(e))
            return
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

        # Create update window
        update_win = tk.Toplevel(self.root)
        update_win.title("Update Patient")
        update_win.geometry("550x450")
        update_win.resizable(False, False)
        update_win.grab_set()

        fields_frame = ttk.LabelFrame(update_win, text="Patient Details", padding="10")
        fields_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Row 0: ID (read-only)
        ttk.Label(fields_frame, text="ID:").grid(row=0, column=0, sticky="e", pady=5, padx=5)
        id_var = tk.StringVar(value=record['id'])
        id_entry = ttk.Entry(fields_frame, textvariable=id_var, state="readonly", width=25)
        id_entry.grid(row=0, column=1, pady=5)

        # Row 1: Name
        ttk.Label(fields_frame, text="Name:").grid(row=1, column=0, sticky="e", pady=5, padx=5)
        name_var = tk.StringVar(value=record['name'])
        name_entry = ttk.Entry(fields_frame, textvariable=name_var, width=25)
        name_entry.grid(row=1, column=1, pady=5)

        # Row 2: Age
        ttk.Label(fields_frame, text="Age:").grid(row=2, column=0, sticky="e", pady=5, padx=5)
        age_var = tk.StringVar(value=str(record['age']))
        age_entry = ttk.Entry(fields_frame, textvariable=age_var, width=25)
        age_entry.grid(row=2, column=1, pady=5)

        # Row 3: Gender
        ttk.Label(fields_frame, text="Gender:").grid(row=3, column=0, sticky="e", pady=5, padx=5)
        gender_var = tk.StringVar(value=record['gender'])
        gender_combo = ttk.Combobox(fields_frame, textvariable=gender_var,
                                    values=["Male", "Female", "Other"], width=22)
        gender_combo.grid(row=3, column=1, pady=5)

        # Row 4: Phone
        ttk.Label(fields_frame, text="Phone:").grid(row=4, column=0, sticky="e", pady=5, padx=5)
        phone_var = tk.StringVar(value=record['phone'])
        phone_entry = ttk.Entry(fields_frame, textvariable=phone_var, width=25)
        phone_entry.grid(row=4, column=1, pady=5)

        # Row 5: Address
        ttk.Label(fields_frame, text="Address:").grid(row=5, column=0, sticky="e", pady=5, padx=5)
        address_var = tk.StringVar(value=record['address'])
        address_entry = ttk.Entry(fields_frame, textvariable=address_var, width=25)
        address_entry.grid(row=5, column=1, pady=5)

        # Row 6: Blood Group
        ttk.Label(fields_frame, text="Blood Group:").grid(row=6, column=0, sticky="e", pady=5, padx=5)
        blood_var = tk.StringVar(value=record['blood_group'])
        blood_combo = ttk.Combobox(fields_frame, textvariable=blood_var,
                                   values=["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"], width=22)
        blood_combo.grid(row=6, column=1, pady=5)

        # Row 7: Medical History
        ttk.Label(fields_frame, text="Medical History:").grid(row=7, column=0, sticky="e", pady=5, padx=5)
        history_var = tk.StringVar(value=record['medical_history'])
        history_entry = ttk.Entry(fields_frame, textvariable=history_var, width=25)
        history_entry.grid(row=7, column=1, pady=5)

        # Row 8: Status
        ttk.Label(fields_frame, text="Status:").grid(row=8, column=0, sticky="e", pady=5, padx=5)
        status_var = tk.StringVar(value=record['status'])
        status_combo = ttk.Combobox(fields_frame, textvariable=status_var,
                                    values=["Active", "Inactive"], width=22)
        status_combo.grid(row=8, column=1, pady=5)

        # Buttons
        btn_frame = ttk.Frame(update_win)
        btn_frame.pack(pady=10)

        def save_changes():
            # Gather data
            name = name_var.get().strip()
            age_str = age_var.get().strip()
            gender = gender_var.get()
            phone = phone_var.get().strip()
            address = address_var.get().strip()
            blood_group = blood_var.get()
            medical_history = history_var.get().strip()
            status = status_var.get()

            if not all([name, age_str, gender, phone, address, blood_group, medical_history, status]):
                messagebox.showwarning("Warning", "Please fill all fields.")
                return

            try:
                age = int(age_str)
            except ValueError:
                messagebox.showwarning("Warning", "Age must be a number.")
                return

            # Update DB
            conn = None
            cursor = None
            try:
                conn = get_connection()
                cursor = conn.cursor()
                query = """UPDATE Patient SET name=%s, age=%s, gender=%s, phone=%s, address=%s,
                           blood_group=%s, medical_history=%s, status=%s WHERE id=%s"""
                cursor.execute(query, (name, age, gender, phone, address, blood_group,
                                       medical_history, status, record['id']))
                conn.commit()
                messagebox.showinfo("Success", "Patient updated successfully.")
                update_win.destroy()
                self.load_data()  # Refresh main tree
            except Exception as e:
                messagebox.showerror("Database Error", str(e))
            finally:
                if cursor:
                    cursor.close()
                if conn:
                    conn.close()

        save_btn = ttk.Button(btn_frame, text="Save", command=save_changes)
        save_btn.pack(side="left", padx=10)

        cancel_btn = ttk.Button(btn_frame, text="Cancel", command=update_win.destroy)
        cancel_btn.pack(side="left", padx=10)

    # ----- Delete: Confirm then delete -----
    def delete_record(self):
        patient_id = self.get_selected_id()
        if patient_id is None:
            return

        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this patient?"):
            conn = None
            cursor = None
            try:
                conn = get_connection()
                cursor = conn.cursor()
                cursor.execute("DELETE FROM Patient WHERE id = %s", (patient_id,))
                conn.commit()
                messagebox.showinfo("Success", "Patient deleted successfully.")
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
    app = ManagePatient(root)
    root.mainloop()