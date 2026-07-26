import tkinter as tk
from tkinter import ttk, Menu,messagebox

class StaffDashboard:
    def __init__(self, root):
        self.root = root
        self.root.title("Staff Dashboard - Hospital Management")
        self.root.geometry("600x400")
        self.root.resizable(False, False)

        # Create menu bar
        menubar = Menu(self.root)
        self.root.config(menu=menubar)

        # ---- Patient Menu ----
        patient_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Patient", menu=patient_menu)
        patient_menu.add_command(label="Patient Registration", command=self.open_patient_registration)
        patient_menu.add_command(label="Patient Check In", command=self.open_patient_checkin)
        # You can add more patient-related actions here (e.g., View Patients)

        # ---- Appointment Menu ----
        appt_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Appointment", menu=appt_menu)
        appt_menu.add_command(label="Book Appointment", command=self.open_appointment_booking)
        # Could add "View Appointments" later

        # ---- Billing Menu ----
        billing_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Billing", menu=billing_menu)
        billing_menu.add_command(label="Create Bill", command=self.open_billing)

        # ---- Prescription Menu ----
        prescription_menu = Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Prescription", menu=prescription_menu)
        prescription_menu.add_command(label="Write Prescription", command=self.open_prescription)

        # ---- Close/Exit ----
        menubar.add_separator()  # optional visual separator
        menubar.add_command(label="Logout", command=self.logout)

        # Main content area (welcome message)
        content = ttk.LabelFrame(self.root, text="Staff Dashboard", padding="20")
        content.pack(fill="both", expand=True, padx=20, pady=10)

        ttk.Label(content, text="Welcome, Staff!", font=("Arial", 18)).pack(pady=20)
        ttk.Label(content, text="Use the menu above to perform tasks.", font=("Arial", 12)).pack(pady=10)

    # ----- Methods to open sub-windows -----
    def open_patient_registration(self):
        from staff.patientRegistration import AddPatient
        win = tk.Toplevel(self.root)
        app = AddPatient(win)

    def open_appointment_booking(self):
        from staff.appointmentBooking import AddAppointment
        win = tk.Toplevel(self.root)
        app = AddAppointment(win)

    def open_patient_checkin(self):
        from staff.patientCheckin import PatientCheckin
        win = tk.Toplevel(self.root)
        app = PatientCheckin(win)

    def open_billing(self):
        from staff.billing import AddBilling
        win = tk.Toplevel(self.root)
        app = AddBilling(win)

    def open_prescription(self):
        from staff.prescription import Prescription
        win = tk.Toplevel(self.root)
        app = Prescription(win)


    def logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.root.destroy()          # close dashboard
            # Open the login window again
            from adminLogin import AdminLogin
            login_root = tk.Tk()
            app = AdminLogin(login_root)
            login_root.mainloop()


if __name__ == "__main__":
    root = tk.Tk()
    app = StaffDashboard(root)
    root.mainloop()