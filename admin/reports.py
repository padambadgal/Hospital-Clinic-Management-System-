import tkinter as tk
from tkinter import ttk, messagebox
from connection import get_connection


class Reports:
    def __init__(self, root):
        self.root = root
        self.root.title("Reports")
        self.root.geometry("400x300")
        self.root.resizable(False, False)

        frame = ttk.Frame(self.root, padding="20")
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="System Reports", font=("Arial", 16)).pack(pady=10)

        # Fetch counts
        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) as total FROM Admin")
            admin_count = cursor.fetchone()['total']
            cursor.execute("SELECT COUNT(*) as total FROM Staff")
            staff_count = cursor.fetchone()['total']
            cursor.execute("SELECT COUNT(*) as total FROM Doctor")
            doctor_count = cursor.fetchone()['total']
            cursor.execute("SELECT COUNT(*) as total FROM Patient")
            patient_count = cursor.fetchone()['total']
        except Exception as e:
            messagebox.showerror("Database Error", str(e))
            admin_count = staff_count = doctor_count = patient_count = 0
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

        ttk.Label(frame, text=f"Total Admins: {admin_count}", font=("Arial", 12)).pack(anchor="w", pady=5)
        ttk.Label(frame, text=f"Total Staff: {staff_count}", font=("Arial", 12)).pack(anchor="w", pady=5)
        ttk.Label(frame, text=f"Total Doctors: {doctor_count}", font=("Arial", 12)).pack(anchor="w", pady=5)
        ttk.Label(frame, text=f"Total Patients: {patient_count}", font=("Arial", 12)).pack(anchor="w", pady=5)

        close_btn = ttk.Button(frame, text="Close", command=self.root.destroy)
        close_btn.pack(pady=20)


if __name__ == "__main__":
    root = tk.Tk()
    app = Reports(root)
    root.mainloop()