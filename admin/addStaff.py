import tkinter as tk
from tkinter import ttk, messagebox
from connection import get_connection


class AddStaff:
    def __init__(self, root):
        self.root = root
        self.root.title("Add Staff")
        self.root.geometry("500x450")
        self.root.resizable(False, False)

        frame = ttk.Frame(self.root, padding="20")
        frame.pack(fill="both", expand=True)

        # Fields
        ttk.Label(frame, text="Name:").grid(row=0, column=0, sticky="e", pady=5)
        self.name_entry = ttk.Entry(frame, width=30)
        self.name_entry.grid(row=0, column=1, pady=5)

        ttk.Label(frame, text="Email:").grid(row=1, column=0, sticky="e", pady=5)
        self.email_entry = ttk.Entry(frame, width=30)
        self.email_entry.grid(row=1, column=1, pady=5)

        ttk.Label(frame, text="Mobile:").grid(row=2, column=0, sticky="e", pady=5)
        self.mobile_entry = ttk.Entry(frame, width=30)
        self.mobile_entry.grid(row=2, column=1, pady=5)

        ttk.Label(frame, text="Username:").grid(row=3, column=0, sticky="e", pady=5)
        self.username_entry = ttk.Entry(frame, width=30)
        self.username_entry.grid(row=3, column=1, pady=5)

        ttk.Label(frame, text="Password:").grid(row=4, column=0, sticky="e", pady=5)
        self.pass_entry = ttk.Entry(frame, width=30, show="*")
        self.pass_entry.grid(row=4, column=1, pady=5)

        ttk.Label(frame, text="Role:").grid(row=5, column=0, sticky="e", pady=5)
        self.role_combo = ttk.Combobox(frame, values=["Receptionist", "Nurse", "Technician", "Other"], width=28)
        self.role_combo.grid(row=5, column=1, pady=5)
        self.role_combo.current(0)

        ttk.Label(frame, text="Status:").grid(row=6, column=0, sticky="e", pady=5)
        self.status_combo = ttk.Combobox(frame, values=["Active", "Inactive"], width=28)
        self.status_combo.grid(row=6, column=1, pady=5)
        self.status_combo.current(0)

        # Buttons
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=7, column=0, columnspan=2, pady=20)

        save_btn = ttk.Button(btn_frame, text="Save", command=self.save_staff)
        save_btn.pack(side="left", padx=5)

        clear_btn = ttk.Button(btn_frame, text="Clear", command=self.clear_fields)
        clear_btn.pack(side="left", padx=5)

        close_btn = ttk.Button(btn_frame, text="Close", command=self.root.destroy)
        close_btn.pack(side="left", padx=5)

    def save_staff(self):
        name = self.name_entry.get().strip()
        email = self.email_entry.get().strip()
        mobile = self.mobile_entry.get().strip()
        username = self.username_entry.get().strip()
        password = self.pass_entry.get().strip()
        role = self.role_combo.get()
        status = self.status_combo.get()

        if not all([name, email, mobile, username, password, role, status]):
            messagebox.showwarning("Warning", "Please fill all fields")
            return

        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            query = """INSERT INTO Staff (name, email, mobile, username, password, role, status)
                       VALUES (%s, %s, %s, %s, %s, %s, %s)"""
            cursor.execute(query, (name, email, mobile, username, password, role, status))
            conn.commit()
            messagebox.showinfo("Success", "Staff Added Successfully")
            self.clear_fields()
        except Exception as e:
            messagebox.showerror("Database Error", str(e))
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    def clear_fields(self):
        self.name_entry.delete(0, tk.END)
        self.email_entry.delete(0, tk.END)
        self.mobile_entry.delete(0, tk.END)
        self.username_entry.delete(0, tk.END)
        self.pass_entry.delete(0, tk.END)
        self.role_combo.current(0)
        self.status_combo.current(0)


if __name__ == "__main__":
    root = tk.Tk()
    app = AddStaff(root)
    root.mainloop()