import tkinter as tk
from tkinter import ttk, Menu, messagebox


class AdminDashboard:
    def __init__(self, root):
        self.root = root
        self.root.title("Admin Dashboard - Hospital Management")
        self.root.state("zoomed")
        self.root.resizable(False, False)

        # ----- Custom Colors -----
        self.primary_color = "#2c3e50"      # dark blue-gray
        self.secondary_color = "#3498db"     # bright blue
        self.accent_color = "#ecf0f1"        # light gray
        self.card_bg = "#ffffff"             # white

        # ----- Configure ttk Styles -----
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Header.TLabel", font=("Segoe UI", 20, "bold"), foreground="white", background=self.primary_color)
        style.configure("SubHeader.TLabel", font=("Segoe UI", 12), foreground="white", background=self.primary_color)
        style.configure("Card.TLabel", font=("Segoe UI", 10), foreground="#2c3e50")
        style.configure("Card.TButton", font=("Segoe UI", 10, "bold"), padding=6)

        # ----- Menu Bar (unchanged) -----
        menubar = Menu(self.root)
        self.root.config(menu=menubar)

        # Admin Menu
        admin_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Admin", menu=admin_menu)
        admin_menu.add_command(label="Add Admin", command=self.open_add_admin)
        admin_menu.add_command(label="Manage Admin", command=self.open_manage_admin)

        # Staff Menu
        staff_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Staff", menu=staff_menu)
        staff_menu.add_command(label="Add Staff", command=self.open_add_staff)
        staff_menu.add_command(label="Manage Staff", command=self.open_manage_staff)

        # Doctor Menu
        doctor_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Doctor", menu=doctor_menu)
        doctor_menu.add_command(label="Add Doctor", command=self.open_add_doctor)
        doctor_menu.add_command(label="Manage Doctor", command=self.open_manage_doctor)

        # Patient Menu
        patient_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Patient", menu=patient_menu)
        patient_menu.add_command(label="Add Patient", command=self.open_add_patient)
        patient_menu.add_command(label="Manage Patient", command=self.open_manage_patient)

        # Appointment Menu
        appt_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Appointment", menu=appt_menu)
        appt_menu.add_command(label="Add Appointment", command=self.open_add_appointment)
        appt_menu.add_command(label="Manage Appointment", command=self.open_manage_appointment)

        # Billing Menu
        billing_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Billing", menu=billing_menu)
        billing_menu.add_command(label="Add Billing", command=self.open_add_billing)
        billing_menu.add_command(label="Manage Billing", command=self.open_manage_billing)

        # Medicine Menu
        medicine_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Medicine", menu=medicine_menu)
        medicine_menu.add_command(label="Add Medicine", command=self.open_add_medicine)
        medicine_menu.add_command(label="Manage Medicine", command=self.open_manage_medicine)

        # Reports Menu
        reports_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Reports", menu=reports_menu)
        reports_menu.add_command(label="Reports", command=self.open_reports)

        menubar.add_separator()
        menubar.add_command(label="Logout", command=self.logout)

        # ----- Header -----
        self.header_frame = tk.Frame(self.root, bg=self.primary_color, height=80)
        self.header_frame.pack(fill="x", side="top")

        # Hospital name / title
        title = ttk.Label(self.header_frame, text="🏥 Hospital Management System", style="Header.TLabel")
        title.place(x=20, y=15)

        subtitle = ttk.Label(self.header_frame, text="Admin Dashboard", style="SubHeader.TLabel")
        subtitle.place(x=20, y=48)

        # Optional: logout button in header (if you want quick access)
        logout_btn = tk.Button(self.header_frame, text="Logout", command=self.logout,
                               bg="#e74c3c", fg="white", font=("Segoe UI", 10, "bold"),
                               padx=15, pady=5, relief="raised", bd=2)
        logout_btn.place(relx=0.95, rely=0.5, anchor="center")

        # ----- Main Content (with background) -----
        self.content_frame = tk.Frame(self.root, bg=self.accent_color)
        self.content_frame.pack(fill="both", expand=True)

        # Welcome message
        welcome = ttk.Label(self.content_frame, text="Welcome, Admin!", font=("Segoe UI", 24, "bold"),
                            foreground=self.primary_color, background=self.accent_color)
        welcome.pack(pady=(30, 10))

        info = ttk.Label(self.content_frame, text="Use the menu above or click a card below to get started.",
                         font=("Segoe UI", 12), foreground="#7f8c8d", background=self.accent_color)
        info.pack(pady=(0, 30))

        # ----- Quick Action Cards (Grid) -----
        card_frame = tk.Frame(self.content_frame, bg=self.accent_color)
        card_frame.pack(expand=True)

        # Define cards: (label, emoji, command)
        cards = [
            ("Add Patient", "👤", self.open_add_patient, "#2ecc71"),
            ("Manage Patient", "📋", self.open_manage_patient, "#27ae60"),
            ("Add Doctor", "👨‍⚕️", self.open_add_doctor, "#3498db"),
            ("Manage Doctor", "📊", self.open_manage_doctor, "#2980b9"),
            ("Add Appointment", "📅", self.open_add_appointment, "#f39c12"),
            ("Manage Appointment", "🗓️", self.open_manage_appointment, "#e67e22"),
            ("Add Billing", "💰", self.open_add_billing, "#9b59b6"),
            ("Manage Billing", "💳", self.open_manage_billing, "#8e44ad"),
        ]

        row, col = 0, 0
        for label, emoji, cmd, color in cards:
            self.create_card(card_frame, emoji, label, cmd, color, row, col)
            col += 1
            if col > 3:   # 4 columns
                col = 0
                row += 1

    def create_card(self, parent, emoji, label, command, color, row, col):
        """Create a single action card with an emoji icon and colored background."""
        card = tk.Frame(parent, bg="white", relief="raised", bd=2, padx=20, pady=15)
        card.grid(row=row, column=col, padx=15, pady=15, sticky="nsew")

        # Emoji icon
        icon = tk.Label(card, text=emoji, font=("Segoe UI", 32), bg="white")
        icon.pack(pady=(0, 5))

        # Label
        lbl = tk.Label(card, text=label, font=("Segoe UI", 11, "bold"), bg="white", fg=self.primary_color)
        lbl.pack()

        # Button inside card (colored)
        btn = tk.Button(card, text="Open", command=command,
                        bg=color, fg="white", font=("Segoe UI", 9, "bold"),
                        padx=15, pady=3, relief="raised", bd=2)
        btn.pack(pady=(8, 0))

        # Hover effect (optional) – simple color change on enter/leave
        def on_enter(e):
            btn.config(bg="#2c3e50")
        def on_leave(e):
            btn.config(bg=color)

        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)

    # ----- All open_* methods remain unchanged -----
    def open_add_admin(self):
        from admin.addAdmin import AddAdmin
        win = tk.Toplevel(self.root)
        app = AddAdmin(win)

    def open_manage_admin(self):
        from admin.manageAdmin import ManageAdmin
        win = tk.Toplevel(self.root)
        app = ManageAdmin(win)

    def open_add_staff(self):
        from admin.addStaff import AddStaff
        win = tk.Toplevel(self.root)
        app = AddStaff(win)

    def open_manage_staff(self):
        from admin.manageStaff import ManageStaff
        win = tk.Toplevel(self.root)
        app = ManageStaff(win)

    def open_add_doctor(self):
        from admin.addDoctor import AddDoctor
        win = tk.Toplevel(self.root)
        app = AddDoctor(win)

    def open_manage_doctor(self):
        from admin.manageDoctor import ManageDoctor
        win = tk.Toplevel(self.root)
        app = ManageDoctor(win)

    def open_add_patient(self):
        from admin.addPatient import AddPatient
        win = tk.Toplevel(self.root)
        app = AddPatient(win)

    def open_manage_patient(self):
        from admin.managePatient import ManagePatient
        win = tk.Toplevel(self.root)
        app = ManagePatient(win)

    def open_add_appointment(self):
        from admin.addAppointment import AddAppointment
        win = tk.Toplevel(self.root)
        app = AddAppointment(win)

    def open_manage_appointment(self):
        from admin.manageAppointment import ManageAppointment
        win = tk.Toplevel(self.root)
        app = ManageAppointment(win)

    def open_add_billing(self):
        from admin.addBilling import AddBilling
        win = tk.Toplevel(self.root)
        app = AddBilling(win)

    def open_manage_billing(self):
        from admin.manageBilling import ManageBilling
        win = tk.Toplevel(self.root)
        app = ManageBilling(win)

    def open_add_medicine(self):
        from admin.addMedicine import AddMedicine
        win = tk.Toplevel(self.root)
        app = AddMedicine(win)

    def open_manage_medicine(self):
        from admin.manageMedicine import ManageMedicine
        win = tk.Toplevel(self.root)
        app = ManageMedicine(win)

    def open_reports(self):
        from admin.reports import Reports
        win = tk.Toplevel(self.root)
        app = Reports(win)

    def logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.root.destroy()
            from adminLogin import AdminLogin
            login_root = tk.Tk()
            app = AdminLogin(login_root)
            login_root.mainloop()


if __name__ == "__main__":
    root = tk.Tk()
    app = AdminDashboard(root)
    root.mainloop()