import tkinter as tk
from tkinter import ttk, Menu, messagebox


class ReceptionistDashboard:
    def __init__(self, root):
        self.root = root
        self.root.title("Receptionist Dashboard - Hospital Management")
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

        # ----- Menu Bar (unchanged from original) -----
        menubar = Menu(self.root)
        self.root.config(menu=menubar)

        # ---- Patient Menu ----
        patient_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Patient", menu=patient_menu)
        patient_menu.add_command(label="Patient Registration", command=self.open_patient_registration)
        patient_menu.add_command(label="Patient Check In", command=self.open_patient_checkin)

        # ---- Appointment Menu ----
        appt_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Appointment", menu=appt_menu)
        appt_menu.add_command(label="Book Appointment", command=self.open_appointment_booking)

        # ---- Billing Menu ----
        billing_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Billing", menu=billing_menu)
        billing_menu.add_command(label="Create Bill", command=self.open_billing)

        # ---- Prescription Menu ----
        prescription_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Prescription", menu=prescription_menu)
        prescription_menu.add_command(label="Write Prescription", command=self.open_prescription)

        # ---- Logout ----
        menubar.add_separator()
        menubar.add_command(label="Logout", command=self.logout)

        # ----- Header (same as AdminDashboard) -----
        self.header_frame = tk.Frame(self.root, bg=self.primary_color, height=80)
        self.header_frame.pack(fill="x", side="top")

        title = ttk.Label(self.header_frame, text="🏥 Hospital Management System", style="Header.TLabel")
        title.place(x=20, y=15)

        subtitle = ttk.Label(self.header_frame, text="Receptionist Dashboard", style="SubHeader.TLabel")
        subtitle.place(x=20, y=48)

        # Logout button in header
        logout_btn = tk.Button(self.header_frame, text="Logout", command=self.logout,
                               bg="#e74c3c", fg="white", font=("Segoe UI", 10, "bold"),
                               padx=15, pady=5, relief="raised", bd=2)
        logout_btn.place(relx=0.95, rely=0.5, anchor="center")

        # ----- Main Content (with background) -----
        self.content_frame = tk.Frame(self.root, bg=self.accent_color)
        self.content_frame.pack(fill="both", expand=True)

        # Welcome message
        welcome = ttk.Label(self.content_frame, text="Welcome, Receptionist!", font=("Segoe UI", 24, "bold"),
                            foreground=self.primary_color, background=self.accent_color)
        welcome.pack(pady=(30, 10))

        info = ttk.Label(self.content_frame, text="Use the menu above or click a card below to get started.",
                         font=("Segoe UI", 12), foreground="#7f8c8d", background=self.accent_color)
        info.pack(pady=(0, 30))

        # ----- Quick Action Cards (Grid) -----
        card_frame = tk.Frame(self.content_frame, bg=self.accent_color)
        card_frame.pack(expand=True)

        # Define cards for staff functions: (label, emoji, command, color)
        cards = [
            ("Patient Registration", "📝", self.open_patient_registration, "#2ecc71"),
            ("Patient Check In", "✅", self.open_patient_checkin, "#27ae60"),
            ("Book Appointment", "📅", self.open_appointment_booking, "#3498db"),
            ("Create Bill", "💰", self.open_billing, "#9b59b6"),
            ("Write Prescription", "💊", self.open_prescription, "#f39c12"),
        ]

        row, col = 0, 0
        for label, emoji, cmd, color in cards:
            self.create_card(card_frame, emoji, label, cmd, color, row, col)
            col += 1
            if col > 3:   # 4 columns per row
                col = 0
                row += 1

    def create_card(self, parent, emoji, label, command, color, row, col):
        """Create a single action card with an emoji icon and colored button."""
        card = tk.Frame(parent, bg="white", relief="raised", bd=2, padx=20, pady=15)
        card.grid(row=row, column=col, padx=15, pady=15, sticky="nsew")

        icon = tk.Label(card, text=emoji, font=("Segoe UI", 32), bg="white")
        icon.pack(pady=(0, 5))

        lbl = tk.Label(card, text=label, font=("Segoe UI", 11, "bold"), bg="white", fg=self.primary_color)
        lbl.pack()

        btn = tk.Button(card, text="Open", command=command,
                        bg=color, fg="white", font=("Segoe UI", 9, "bold"),
                        padx=15, pady=3, relief="raised", bd=2)
        btn.pack(pady=(8, 0))

        # Hover effect – darken on hover
        def on_enter(e):
            btn.config(bg="#2c3e50")
        def on_leave(e):
            btn.config(bg=color)

        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)

    # ----- Methods to open sub-windows (unchanged) -----
    def open_patient_registration(self):
        from Receptionist.patientRegistration import AddPatient
        win = tk.Toplevel(self.root)
        app = AddPatient(win)

    def open_appointment_booking(self):
        from Receptionist.appointmentBooking import AddAppointment
        win = tk.Toplevel(self.root)
        app = AddAppointment(win)

    def open_patient_checkin(self):
        from Receptionist.patientCheckin import PatientCheckin
        win = tk.Toplevel(self.root)
        app = PatientCheckin(win)

    def open_billing(self):
        from Receptionist.billing import AddBilling
        win = tk.Toplevel(self.root)
        app = AddBilling(win)

    def open_prescription(self):
        from Receptionist.prescription import Prescription
        win = tk.Toplevel(self.root)
        app = Prescription(win)

    def logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.root.destroy()
            from adminLogin import AdminLogin
            login_root = tk.Tk()
            app = AdminLogin(login_root)
            login_root.mainloop()


if __name__ == "__main__":
    root = tk.Tk()
    app = ReceptionistDashboard(root)
    root.mainloop()