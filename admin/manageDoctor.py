import tkinter as tk
from tkinter import ttk, messagebox
from connection import get_connection

class ManageDoctor:
    def __init__(self, root):
        self.root = root
        self.root.title("Manage Doctor")
        self.root.resizable(False, False)

        w, h = 900, 550
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        x, y = (sw - w) // 2, (sh - h) // 2
        self.root.geometry(f"{w}x{h}+{x}+{y}")

        header = tk.Frame(self.root, bg="#2c3e50", height=60)
        header.pack(fill="x", pady=(0, 10))
        tk.Label(header, text="👨‍ Manage Doctor", font=("Arial", 18, "bold"),
                 bg="#2c3e50", fg="white").pack(pady=10)

        # Search Frame
        search_frame = ttk.LabelFrame(self.root, text="Search", padding="10")
        search_frame.pack(fill="x", padx=10, pady=5)
        ttk.Label(search_frame, text="Search by Name/Email/Mobile/ID:").pack(side="left", padx=5)
        self.search_entry = ttk.Entry(search_frame, width=30)
        self.search_entry.pack(side="left", padx=5)
        search_btn = ttk.Button(search_frame, text="Search", command=self.search_records)
        search_btn.pack(side="left", padx=5)
        refresh_btn = ttk.Button(search_frame, text="Refresh", command=self.refresh_data)
        refresh_btn.pack(side="left", padx=5)

        # Treeview
        tree_frame = ttk.Frame(self.root)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=5)
        columns = ("ID", "Name", "Specialization", "Qualification", "Mobile", "Email",
                   "Consultation Fee", "Availability", "Status", "Created At")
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

    # ----- Data Loading & Search (unchanged) -----
    def load_data(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM Doctor")
            rows = cursor.fetchall()
            for row in rows:
                self.tree.insert("", "end", values=(row['id'], row['name'], row['specialization'],
                                                    row['qualification'], row['mobile'], row['email'],
                                                    row['consultation_fee'], row['availability'],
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
            query = """SELECT * FROM Doctor 
                       WHERE name LIKE %s OR email LIKE %s OR mobile LIKE %s OR id LIKE %s"""
            like = f"%{keyword}%"
            cursor.execute(query, (like, like, like, like))
            rows = cursor.fetchall()
            if not rows:
                messagebox.showinfo("Info", "No Record Found",parent=self.root)
            for row in rows:
                self.tree.insert("", "end", values=(row['id'], row['name'], row['specialization'],
                                                    row['qualification'], row['mobile'], row['email'],
                                                    row['consultation_fee'], row['availability'],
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
        doctor_id = self.get_selected_id()
        if doctor_id is None:
            return

        # Fetch full record from DB
        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM Doctor WHERE id = %s", (doctor_id,))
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

        # Create update window
        update_win = tk.Toplevel(self.root)
        update_win.title("Update Doctor")
        update_win.geometry("500x480")
        update_win.resizable(False, False)
        update_win.grab_set()

        # Heading
        heading = ttk.Label(update_win, text="Update Doctor", font=("Arial", 14, "bold"))
        heading.pack(pady=(10, 0))

        fields_frame = ttk.LabelFrame(update_win, text="Doctor Details", padding="10")
        fields_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Row 0: ID (read-only)
        ttk.Label(fields_frame, text="ID:").grid(row=0, column=0, sticky="e", pady=5, padx=5)
        id_var = tk.StringVar(value=record['id'])
        id_entry = ttk.Entry(fields_frame, textvariable=id_var, state="readonly", width=30)
        id_entry.grid(row=0, column=1, pady=5)

        # Row 1: Name
        ttk.Label(fields_frame, text="Name:").grid(row=1, column=0, sticky="e", pady=5, padx=5)
        name_var = tk.StringVar(value=record['name'])
        name_entry = ttk.Entry(fields_frame, textvariable=name_var, width=30)
        name_entry.grid(row=1, column=1, pady=5)

        # Row 2: Specialization
        ttk.Label(fields_frame, text="Specialization:").grid(row=2, column=0, sticky="e", pady=5, padx=5)
        spec_var = tk.StringVar(value=record['specialization'])
        spec_entry = ttk.Entry(fields_frame, textvariable=spec_var, width=30)
        spec_entry.grid(row=2, column=1, pady=5)

        # Row 3: Qualification
        ttk.Label(fields_frame, text="Qualification:").grid(row=3, column=0, sticky="e", pady=5, padx=5)
        qual_var = tk.StringVar(value=record['qualification'])
        qual_entry = ttk.Entry(fields_frame, textvariable=qual_var, width=30)
        qual_entry.grid(row=3, column=1, pady=5)

        # Row 4: Mobile
        ttk.Label(fields_frame, text="Mobile:").grid(row=4, column=0, sticky="e", pady=5, padx=5)
        mobile_var = tk.StringVar(value=record['mobile'])
        mobile_entry = ttk.Entry(fields_frame, textvariable=mobile_var, width=30)
        mobile_entry.grid(row=4, column=1, pady=5)

        # Row 5: Email
        ttk.Label(fields_frame, text="Email:").grid(row=5, column=0, sticky="e", pady=5, padx=5)
        email_var = tk.StringVar(value=record['email'])
        email_entry = ttk.Entry(fields_frame, textvariable=email_var, width=30)
        email_entry.grid(row=5, column=1, pady=5)

        # Row 6: Consultation Fee
        ttk.Label(fields_frame, text="Consultation Fee:").grid(row=6, column=0, sticky="e", pady=5, padx=5)
        fee_var = tk.StringVar(value=str(record['consultation_fee']))
        fee_entry = ttk.Entry(fields_frame, textvariable=fee_var, width=30)
        fee_entry.grid(row=6, column=1, pady=5)

        # Row 7: Availability (readonly combo)
        ttk.Label(fields_frame, text="Availability:").grid(row=7, column=0, sticky="e", pady=5, padx=5)
        avail_var = tk.StringVar(value=record['availability'])
        avail_combo = ttk.Combobox(fields_frame, textvariable=avail_var,
                                   values=["Available", "Not Available"], width=27, state="readonly")
        avail_combo.grid(row=7, column=1, pady=5)

        # Row 8: Status (readonly combo)
        ttk.Label(fields_frame, text="Status:").grid(row=8, column=0, sticky="e", pady=5, padx=5)
        status_var = tk.StringVar(value=record['status'])
        status_combo = ttk.Combobox(fields_frame, textvariable=status_var,
                                    values=["Active", "Inactive"], width=27, state="readonly")
        status_combo.grid(row=8, column=1, pady=5)

        # ----- Colored Buttons for update window -----
        btn_frame = ttk.Frame(update_win)
        btn_frame.pack(pady=10)

        def save_changes():
            name = name_var.get().strip()
            specialization = spec_var.get().strip()
            qualification = qual_var.get().strip()
            mobile = mobile_var.get().strip()
            email = email_var.get().strip()
            fee_str = fee_var.get().strip()
            availability = avail_var.get()
            status = status_var.get()

            if not all([name, specialization, qualification, mobile, email, fee_str, availability, status]):
                messagebox.showwarning("Warning", "Please fill all fields.",parent=self.root)
                return

            try:
                fee = float(fee_str)
            except ValueError:
                messagebox.showwarning("Warning", "Consultation Fee must be a number.",parent=self.root)
                return

            # Update DB
            conn = None
            cursor = None
            try:
                conn = get_connection()
                cursor = conn.cursor()
                query = """UPDATE Doctor SET name=%s, specialization=%s, qualification=%s, mobile=%s,
                           email=%s, consultation_fee=%s, availability=%s, status=%s WHERE id=%s"""
                cursor.execute(query, (name, specialization, qualification, mobile, email,
                                       fee, availability, status, record['id']))
                conn.commit()
                messagebox.showinfo("Success", "Doctor updated successfully.",parent=self.root)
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
        doctor_id = self.get_selected_id()
        if doctor_id is None:
            return

        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this doctor?",parent=self.root):
            conn = None
            cursor = None
            try:
                conn = get_connection()
                cursor = conn.cursor()
                cursor.execute("DELETE FROM Doctor WHERE id = %s", (doctor_id,))
                conn.commit()
                messagebox.showinfo("Success", "Doctor deleted successfully.",parent=self.root)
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
    app = ManageDoctor(root)
    root.mainloop()