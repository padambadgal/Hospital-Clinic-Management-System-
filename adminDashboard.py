import tkinter as tk
from tkinter import ttk, Menu, messagebox


class AdminDashboard:
    def __init__(self, root):
        self.root = root
        self.root.title("Admin Dashboard - Hospital Management")
        self.root.state("zoomed")
        self.root.resizable(False, False)

        # Menu Bar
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

        # ----- Logout (after Reports) -----
        menubar.add_separator()          # optional visual separator
        menubar.add_command(label="Logout", command=self.logout)

        # Main content frame
        content = ttk.LabelFrame(self.root, text="Welcome to Hospital Management System", padding="20")
        content.pack(fill="both", expand=True, padx=20, pady=10)

        ttk.Label(content, text="Admin Dashboard", font=("Arial", 18)).pack(pady=20)
        ttk.Label(content, text="Use the menu to access different modules.", font=("Arial", 12)).pack(pady=10)

    # ----- Methods to open each window -----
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

    # ----- Logout method -----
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
    app = AdminDashboard(root)
    root.mainloop()