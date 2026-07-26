import tkinter as tk
from tkinter import ttk, messagebox
from connection import get_connection

class AddStaff:
    def __init__(self, root):
        self.root = root
        self.root.title("Add Staff")
        self.root.resizable(False, False)

        window_width, window_height = 500, 490
        self.center_window(window_width, window_height)

        main_frame = ttk.Frame(self.root, padding="0")
        main_frame.pack(fill="both", expand=True)

        header = tk.Frame(main_frame, bg="#2c3e50", height=60)
        header.pack(fill="x", pady=(0, 15))
        tk.Label(header, text="👩‍💼 Add Staff", font=("Arial", 18, "bold"),
                 bg="#2c3e50", fg="white").pack(pady=10)

        form = ttk.Frame(main_frame, padding="20")
        form.pack(fill="both", expand=True)

        fields = [
            ("Name:", "name_entry"),
            ("Email:", "email_entry"),
            ("Mobile:", "mobile_entry"),
            ("Username:", "username_entry"),
            ("Password:", "pass_entry"),
        ]
        for i, (label, attr) in enumerate(fields):
            ttk.Label(form, text=label).grid(row=i, column=0, sticky="e", pady=5, padx=5)
            entry = ttk.Entry(form, width=30, show="*" if "pass" in attr else "")
            entry.grid(row=i, column=1, pady=5)
            setattr(self, attr, entry)

        ttk.Label(form, text="Role:").grid(row=5, column=0, sticky="e", pady=5, padx=5)
        self.role_combo = ttk.Combobox(
            form, values=["Nurse", "Technician", "Other"], width=28, state="readonly"
        )
        self.role_combo.grid(row=5, column=1, pady=5)
        self.role_combo.current(0)

        ttk.Label(form, text="Status:").grid(row=6, column=0, sticky="e", pady=5, padx=5)
        self.status_combo = ttk.Combobox(form, values=["Active", "Inactive"], width=28, state="readonly")
        self.status_combo.grid(row=6, column=1, pady=5)
        self.status_combo.current(0)

        btn_frame = ttk.Frame(form)
        btn_frame.grid(row=7, column=0, columnspan=2, pady=20)
        for text, cmd, color in [("Save", self.save_staff, "#28a745"),
                                 ("Clear", self.clear_fields, "#007bff"),
                                 ("Close", self.root.destroy, "#dc3545")]:
            btn = tk.Button(btn_frame, text=text, command=cmd, bg=color, fg="white",
                            font=("Arial", 10, "bold"), padx=12, pady=2, relief="raised", bd=2)
            btn.pack(side="left", padx=5)

    def center_window(self, w, h):
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        x, y = (sw - w) // 2, (sh - h) // 2
        self.root.geometry(f"{w}x{h}+{x}+{y}")


    # ----- save_staff and clear_fields remain unchanged -----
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