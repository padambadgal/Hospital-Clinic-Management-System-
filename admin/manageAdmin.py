import tkinter as tk
from tkinter import ttk, messagebox
from connection import get_connection


class ManageAdmin:
    def __init__(self, root):
        self.root = root
        self.root.title("Manage Admin")
        self.root.geometry("800x500")
        self.root.resizable(False, False)

        # Search Frame
        search_frame = ttk.LabelFrame(self.root, text="Search", padding="10")
        search_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(search_frame, text="Search by Name/Email/Mobile/ID:").pack(side="left", padx=5)
        self.search_entry = ttk.Entry(search_frame, width=30)
        self.search_entry.pack(side="left", padx=5)
        search_btn = ttk.Button(search_frame, text="Search", command=self.search_records)
        search_btn.pack(side="left", padx=5)
        refresh_btn = ttk.Button(search_frame, text="Refresh", command=self.load_data)
        refresh_btn.pack(side="left", padx=5)

        # Treeview
        tree_frame = ttk.Frame(self.root)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=5)

        columns = ("ID", "Name", "Email", "Mobile", "Role", "Status")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings")
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)
        self.tree.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)

        # Buttons (Update, Delete, Close) - placed below the tree
        btn_frame = ttk.Frame(self.root)
        btn_frame.pack(pady=10)

        update_btn = ttk.Button(btn_frame, text="Update", command=self.open_update_window)
        update_btn.pack(side="left", padx=10)

        delete_btn = ttk.Button(btn_frame, text="Delete", command=self.delete_record)
        delete_btn.pack(side="left", padx=10)

        close_btn = ttk.Button(btn_frame, text="Close", command=self.root.destroy)
        close_btn.pack(side="left", padx=10)

        # Load initial data
        self.load_data()

    # ----- Data Loading & Search (unchanged) -----
    def load_data(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM Admin")
            rows = cursor.fetchall()
            for row in rows:
                self.tree.insert("", "end", values=(row['id'], row['name'], row['email'],
                                                    row['mobile'], row['role'], row['status']))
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
            query = """SELECT * FROM Admin 
                       WHERE name LIKE %s OR email LIKE %s OR mobile LIKE %s OR id LIKE %s"""
            like = f"%{keyword}%"
            cursor.execute(query, (like, like, like, like))
            rows = cursor.fetchall()
            if not rows:
                messagebox.showinfo("Info", "No Record Found")
            for row in rows:
                self.tree.insert("", "end", values=(row['id'], row['name'], row['email'],
                                                    row['mobile'], row['role'], row['status']))
        except Exception as e:
            messagebox.showerror("Database Error", str(e))
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    # ----- Get selected record's ID -----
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
        admin_id = self.get_selected_id()
        if admin_id is None:
            return

        # Fetch full record from DB to pre‑fill the form
        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM Admin WHERE id = %s", (admin_id,))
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

        # Create the update window
        update_win = tk.Toplevel(self.root)
        update_win.title("Update Admin")
        update_win.geometry("400x350")
        update_win.resizable(False, False)
        update_win.grab_set()  # Make it modal (optional)

        # Form fields
        fields_frame = ttk.LabelFrame(update_win, text="Admin Details", padding="10")
        fields_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Row 0
        ttk.Label(fields_frame, text="ID:").grid(row=0, column=0, sticky="e", pady=2, padx=5)
        id_var = tk.StringVar(value=record['id'])
        id_entry = ttk.Entry(fields_frame, textvariable=id_var, state="readonly", width=25)
        id_entry.grid(row=0, column=1, pady=2)

        ttk.Label(fields_frame, text="Name:").grid(row=1, column=0, sticky="e", pady=2, padx=5)
        name_var = tk.StringVar(value=record['name'])
        name_entry = ttk.Entry(fields_frame, textvariable=name_var, width=25)
        name_entry.grid(row=1, column=1, pady=2)

        ttk.Label(fields_frame, text="Email:").grid(row=2, column=0, sticky="e", pady=2, padx=5)
        email_var = tk.StringVar(value=record['email'])
        email_entry = ttk.Entry(fields_frame, textvariable=email_var, width=25)
        email_entry.grid(row=2, column=1, pady=2)

        ttk.Label(fields_frame, text="Mobile:").grid(row=3, column=0, sticky="e", pady=2, padx=5)
        mobile_var = tk.StringVar(value=record['mobile'])
        mobile_entry = ttk.Entry(fields_frame, textvariable=mobile_var, width=25)
        mobile_entry.grid(row=3, column=1, pady=2)

        ttk.Label(fields_frame, text="Password:").grid(row=4, column=0, sticky="e", pady=2, padx=5)
        pass_var = tk.StringVar()
        pass_entry = ttk.Entry(fields_frame, textvariable=pass_var, show="*", width=25)
        pass_entry.grid(row=4, column=1, pady=2)
        ttk.Label(fields_frame, text="(Leave blank to keep current)").grid(row=5, column=1, sticky="w")

        ttk.Label(fields_frame, text="Role:").grid(row=6, column=0, sticky="e", pady=2, padx=5)
        role_var = tk.StringVar(value=record['role'])
        role_combo = ttk.Combobox(fields_frame, textvariable=role_var, values=["Super Admin", "Admin"], width=22)
        role_combo.grid(row=6, column=1, pady=2)

        ttk.Label(fields_frame, text="Status:").grid(row=7, column=0, sticky="e", pady=2, padx=5)
        status_var = tk.StringVar(value=record['status'])
        status_combo = ttk.Combobox(fields_frame, textvariable=status_var, values=["Active", "Inactive"], width=22)
        status_combo.grid(row=7, column=1, pady=2)

        # Button frame
        btn_frame = ttk.Frame(update_win)
        btn_frame.pack(pady=10)

        def save_changes():
            # Gather data
            name = name_var.get().strip()
            email = email_var.get().strip()
            mobile = mobile_var.get().strip()
            password = pass_var.get().strip()
            role = role_var.get()
            status = status_var.get()

            if not all([name, email, mobile, role, status]):
                messagebox.showwarning("Warning", "Please fill all fields (except password).")
                return

            # Update DB
            conn = None
            cursor = None
            try:
                conn = get_connection()
                cursor = conn.cursor()
                if password:
                    query = """UPDATE Admin SET name=%s, email=%s, mobile=%s, password=%s, role=%s, status=%s 
                               WHERE id=%s"""
                    cursor.execute(query, (name, email, mobile, password, role, status, record['id']))
                else:
                    query = """UPDATE Admin SET name=%s, email=%s, mobile=%s, role=%s, status=%s WHERE id=%s"""
                    cursor.execute(query, (name, email, mobile, role, status, record['id']))
                conn.commit()
                messagebox.showinfo("Success", "Admin updated successfully.")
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
        admin_id = self.get_selected_id()
        if admin_id is None:
            return

        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this admin?"):
            conn = None
            cursor = None
            try:
                conn = get_connection()
                cursor = conn.cursor()
                cursor.execute("DELETE FROM Admin WHERE id = %s", (admin_id,))
                conn.commit()
                messagebox.showinfo("Success", "Admin deleted successfully.")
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
    app = ManageAdmin(root)
    root.mainloop()