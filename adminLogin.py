import tkinter as tk
from tkinter import ttk, messagebox
from connection import get_connection


class AdminLogin:
    def __init__(self, root):
        self.root = root
        self.root.title("Admin Login")
        self.root.resizable(False, False)

        # Set window size and center it
        window_width = 420
        window_height = 380
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        self.root.geometry(f"{window_width}x{window_height}+{x}+{y}")

        # Main container with padding and a subtle border
        main_frame = ttk.Frame(self.root, padding="30", relief="raised", borderwidth=2)
        main_frame.pack(fill="both", expand=True)

        # ---- Header (with background color) ----
        header_frame = tk.Frame(main_frame, bg="#2c3e50", height=70)
        header_frame.pack(fill="x", pady=(0, 20))

        header_label = tk.Label(header_frame, text="🏥 Admin Login", font=("Arial", 20, "bold"),
                                bg="#2c3e50", fg="white")
        header_label.pack(pady=15)

        # ---- Form fields ----
        # Email
        ttk.Label(main_frame, text="Email Address:", font=("Arial", 10)).pack(anchor="w", pady=(0, 2))
        self.email_entry = ttk.Entry(main_frame, width=35, font=("Arial", 11))
        self.email_entry.pack(pady=(0, 12), ipady=2)

        # Password
        ttk.Label(main_frame, text="Password:", font=("Arial", 10)).pack(anchor="w", pady=(0, 2))
        self.pass_entry = ttk.Entry(main_frame, width=35, show="*", font=("Arial", 11))
        self.pass_entry.pack(pady=(0, 20), ipady=2)

        # ---- Login Button (colored) ----
        login_btn = tk.Button(main_frame, text="Login", command=self.login,
                              bg="#27ae60", fg="white", font=("Arial", 12, "bold"),
                              padx=20, pady=5, relief="raised", bd=2,
                              activebackground="#2ecc71", activeforeground="white")
        login_btn.pack(pady=5)

        # Bind Enter key
        self.root.bind('<Return>', lambda e: self.login())

    # ----- login() remains unchanged -----
    def login(self):
        email = self.email_entry.get().strip()
        password = self.pass_entry.get().strip()
        if not email or not password:
            messagebox.showwarning("Warning", "Please enter email and password")
            return

        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            query = "SELECT email, password, role, status FROM Admin WHERE email = %s"
            cursor.execute(query, (email,))
            admin = cursor.fetchone()

            if not admin:
                messagebox.showerror("Error", "Invalid Email or Password")
                return

            if admin['password'] != password:
                messagebox.showerror("Error", "Invalid Email or Password")
                return

            if admin['status'].lower() != 'active':
                messagebox.showerror("Error", "Your account is inactive. Please contact administrator.")
                return

            role = admin['role']
            self.root.destroy()

            if role.lower() == 'admin':
                root_dash = tk.Tk()
                from adminDashboard import AdminDashboard
                app = AdminDashboard(root_dash)
                root_dash.mainloop()
            elif role.lower() == 'receptionist':
                root_dash = tk.Tk()
                from staffDashboard import StaffDashboard
                app = StaffDashboard(root_dash)
                root_dash.mainloop()
            else:
                messagebox.showerror("Error", "Unknown role. Please contact administrator.")

        except Exception as e:
            messagebox.showerror("Database Error", str(e))
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()


if __name__ == "__main__":
    root = tk.Tk()
    app = AdminLogin(root)
    root.mainloop()