import tkinter as tk
from tkinter import ttk, messagebox
from connection import get_connection


class Reports:
    def __init__(self, root):
        self.root = root
        self.root.title("System Reports")
        self.root.resizable(False, False)

        # Center the window
        window_width = 520
        window_height = 580
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        self.root.geometry(f"{window_width}x{window_height}+{x}+{y}")

        # Main frame with padding and a subtle border
        main_frame = ttk.Frame(self.root, padding="15", relief="raised", borderwidth=2)
        main_frame.pack(fill="both", expand=True)

        # ----- Header -----
        header_frame = tk.Frame(main_frame, bg="#2c3e50", height=50)
        header_frame.pack(fill="x", pady=(0, 15))

        header_label = tk.Label(header_frame, text="📊 System Reports", font=("Arial", 18, "bold"),
                                bg="#2c3e50", fg="white")
        header_label.pack(pady=10)

        # ----- Scrollable area for reports (in case of many sections) -----
        canvas = tk.Canvas(main_frame, borderwidth=0, highlightthickness=0)
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # ----- Fetch data -----
        data = self.fetch_report_data()

        # ----- Render each section -----
        row = 0

        # Admin Section
        row = self.create_section(scrollable_frame, row, "👤 Admin",
                                  total=data['admin_total'],
                                  active=data['admin_active'],
                                  inactive=data['admin_inactive'],
                                  extra_label="Active / Inactive")

        # Doctor Section
        row = self.create_section(scrollable_frame, row, "👨‍⚕️ Doctor",
                                  total=data['doctor_total'],
                                  active=data['doctor_active'],
                                  extra=data['doctor_available'],
                                  extra_label="Available",
                                  inactive=data['doctor_inactive'])

        # Patient Section
        row = self.create_section(scrollable_frame, row, "🧑‍🤝‍🧑 Patient",
                                  total=data['patient_total'],
                                  active=data['patient_active'],
                                  inactive=data['patient_inactive'],
                                  extra_label="Active / Inactive")

        # Staff Section
        row = self.create_section(scrollable_frame, row, "👩‍⚕️ Staff",
                                  total=data['staff_total'],
                                  active=data['staff_active'],
                                  inactive=data['staff_inactive'],
                                  extra_label="Active / Inactive")

        # ----- Buttons at bottom (outside scrollable area) -----
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(pady=15)

        refresh_btn = tk.Button(btn_frame, text="🔄 Refresh", command=self.refresh_data,
                                bg="#3498db", fg="white", font=("Arial", 10, "bold"),
                                padx=15, pady=3, relief="raised", bd=2)
        refresh_btn.pack(side="left", padx=5)

        close_btn = tk.Button(btn_frame, text="❌ Close", command=self.root.destroy,
                              bg="#e74c3c", fg="white", font=("Arial", 10, "bold"),
                              padx=15, pady=3, relief="raised", bd=2)
        close_btn.pack(side="left", padx=5)

    # ----- Helper: create a section with title and stats -----
    def create_section(self, parent, row, title, total, active=0, inactive=0, extra=0, extra_label=""):
        """Create a labeled frame with statistics."""
        section = ttk.LabelFrame(parent, text=title, padding="10")
        section.grid(row=row, column=0, sticky="ew", padx=10, pady=5, columnspan=2)

        # Total row
        ttk.Label(section, text="Total:", font=("Arial", 10, "bold")).grid(row=0, column=0, sticky="e", padx=5)
        ttk.Label(section, text=str(total), font=("Arial", 10)).grid(row=0, column=1, sticky="w", padx=5)

        # Active (or available for doctors)
        if title == "👨‍⚕️ Doctor":
            # For doctors: show Available and Active separately
            ttk.Label(section, text="Available:", font=("Arial", 10, "bold")).grid(row=1, column=0, sticky="e", padx=5)
            ttk.Label(section, text=str(extra), font=("Arial", 10)).grid(row=1, column=1, sticky="w", padx=5)
            ttk.Label(section, text="Active:", font=("Arial", 10, "bold")).grid(row=2, column=0, sticky="e", padx=5)
            ttk.Label(section, text=str(active), font=("Arial", 10)).grid(row=2, column=1, sticky="w", padx=5)
            # Inactive (doctors also have status)
            ttk.Label(section, text="Inactive:", font=("Arial", 10, "bold")).grid(row=3, column=0, sticky="e", padx=5)
            ttk.Label(section, text=str(inactive), font=("Arial", 10)).grid(row=3, column=1, sticky="w", padx=5)
            return row + 1
        else:
            # For others: Active / Inactive
            ttk.Label(section, text="Active:", font=("Arial", 10, "bold")).grid(row=1, column=0, sticky="e", padx=5)
            ttk.Label(section, text=str(active), font=("Arial", 10)).grid(row=1, column=1, sticky="w", padx=5)
            ttk.Label(section, text="Inactive:", font=("Arial", 10, "bold")).grid(row=2, column=0, sticky="e", padx=5)
            ttk.Label(section, text=str(inactive), font=("Arial", 10)).grid(row=2, column=1, sticky="w", padx=5)
            return row + 1

    # ----- Fetch all report data -----
    def fetch_report_data(self):
        data = {
            'admin_total': 0, 'admin_active': 0, 'admin_inactive': 0,
            'doctor_total': 0, 'doctor_active': 0, 'doctor_inactive': 0, 'doctor_available': 0,
            'patient_total': 0, 'patient_active': 0, 'patient_inactive': 0,
            'staff_total': 0, 'staff_active': 0, 'staff_inactive': 0
        }
        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()

            # Admin
            cursor.execute("SELECT COUNT(*) FROM Admin")
            data['admin_total'] = cursor.fetchone()['COUNT(*)']
            cursor.execute("SELECT COUNT(*) FROM Admin WHERE status = 'Active'")
            data['admin_active'] = cursor.fetchone()['COUNT(*)']
            cursor.execute("SELECT COUNT(*) FROM Admin WHERE status = 'Inactive'")
            data['admin_inactive'] = cursor.fetchone()['COUNT(*)']

            # Doctor
            cursor.execute("SELECT COUNT(*) FROM Doctor")
            data['doctor_total'] = cursor.fetchone()['COUNT(*)']
            cursor.execute("SELECT COUNT(*) FROM Doctor WHERE status = 'Active'")
            data['doctor_active'] = cursor.fetchone()['COUNT(*)']
            cursor.execute("SELECT COUNT(*) FROM Doctor WHERE status = 'Inactive'")
            data['doctor_inactive'] = cursor.fetchone()['COUNT(*)']
            cursor.execute("SELECT COUNT(*) FROM Doctor WHERE availability = 'Available'")
            data['doctor_available'] = cursor.fetchone()['COUNT(*)']

            # Patient
            cursor.execute("SELECT COUNT(*) FROM Patient")
            data['patient_total'] = cursor.fetchone()['COUNT(*)']
            cursor.execute("SELECT COUNT(*) FROM Patient WHERE status = 'Active'")
            data['patient_active'] = cursor.fetchone()['COUNT(*)']
            cursor.execute("SELECT COUNT(*) FROM Patient WHERE status = 'Inactive'")
            data['patient_inactive'] = cursor.fetchone()['COUNT(*)']

            # Staff
            cursor.execute("SELECT COUNT(*) FROM Staff")
            data['staff_total'] = cursor.fetchone()['COUNT(*)']
            cursor.execute("SELECT COUNT(*) FROM Staff WHERE status = 'Active'")
            data['staff_active'] = cursor.fetchone()['COUNT(*)']
            cursor.execute("SELECT COUNT(*) FROM Staff WHERE status = 'Inactive'")
            data['staff_inactive'] = cursor.fetchone()['COUNT(*)']

        except Exception as e:
            messagebox.showerror("Database Error", str(e))
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()
        return data

    # ----- Refresh the report -----
    def refresh_data(self):
        # Reload the entire window by re‑fetching data and updating labels
        # For simplicity, we destroy the current window and open a new one
        # (or we could update the labels dynamically, but this is simpler)
        self.root.destroy()
        root_new = tk.Tk()
        app = Reports(root_new)
        root_new.mainloop()


if __name__ == "__main__":
    root = tk.Tk()
    app = Reports(root)
    root.mainloop()