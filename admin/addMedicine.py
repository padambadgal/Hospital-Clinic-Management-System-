import tkinter as tk
from tkinter import ttk, messagebox
from connection import get_connection

class AddMedicine:
    def __init__(self, root):
        self.root = root
        self.root.title("Add Medicine")
        self.root.resizable(False, False)

        window_width, window_height = 500, 480
        self.center_window(window_width, window_height)

        main_frame = ttk.Frame(self.root, padding="0")
        main_frame.pack(fill="both", expand=True)

        header = tk.Frame(main_frame, bg="#2c3e50", height=60)
        header.pack(fill="x", pady=(0, 15))
        tk.Label(header, text="💊 Add Medicine", font=("Arial", 18, "bold"),
                 bg="#2c3e50", fg="white").pack(pady=10)

        form = ttk.Frame(main_frame, padding="20")
        form.pack(fill="both", expand=True)

        ttk.Label(form, text="Name:").grid(row=0, column=0, sticky="e", pady=5, padx=5)
        self.name_entry = ttk.Entry(form, width=30)
        self.name_entry.grid(row=0, column=1, pady=5)

        ttk.Label(form, text="Category:").grid(row=1, column=0, sticky="e", pady=5, padx=5)
        self.category_combo = ttk.Combobox(
            form,
            values=["Tablet", "Capsule", "Syrup", "Injection", "Ointment", "Drops", "Inhaler"],
            width=28, state="readonly"
        )
        self.category_combo.grid(row=1, column=1, pady=5)
        self.category_combo.current(0)

        ttk.Label(form, text="Quantity:").grid(row=2, column=0, sticky="e", pady=5, padx=5)
        self.qty_entry = ttk.Entry(form, width=30)
        self.qty_entry.grid(row=2, column=1, pady=5)

        ttk.Label(form, text="Price:").grid(row=3, column=0, sticky="e", pady=5, padx=5)
        self.price_entry = ttk.Entry(form, width=30)
        self.price_entry.grid(row=3, column=1, pady=5)

        ttk.Label(form, text="Expiry Date (YYYY-MM-DD):").grid(row=4, column=0, sticky="e", pady=5, padx=5)
        self.expiry_entry = ttk.Entry(form, width=30)
        self.expiry_entry.grid(row=4, column=1, pady=5)

        ttk.Label(form, text="Status:").grid(row=5, column=0, sticky="e", pady=5, padx=5)
        self.status_combo = ttk.Combobox(form, values=["Available", "Not Available"], width=28, state="readonly")
        self.status_combo.grid(row=5, column=1, pady=5)
        self.status_combo.current(0)

        btn_frame = ttk.Frame(form)
        btn_frame.grid(row=6, column=0, columnspan=2, pady=20)
        for text, cmd, color in [("Save", self.save_medicine, "#28a745"),
                                 ("Clear", self.clear_fields, "#007bff"),
                                 ("Close", self.root.destroy, "#dc3545")]:
            btn = tk.Button(btn_frame, text=text, command=cmd, bg=color, fg="white",
                            font=("Arial", 10, "bold"), padx=12, pady=2, relief="raised", bd=2)
            btn.pack(side="left", padx=5)

    def center_window(self, w, h):
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        x, y = (sw - w) // 2, (sh - h) // 2
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    def save_medicine(self):
        name = self.name_entry.get().strip()
        category = self.category_combo.get()
        qty = self.qty_entry.get().strip()
        price = self.price_entry.get().strip()
        expiry = self.expiry_entry.get().strip()
        status = self.status_combo.get()

        if not all([name, category, qty, price, expiry, status]):
            messagebox.showwarning("Warning", "Please fill all fields")
            return

        try:
            qty = int(qty)
            price = float(price)
        except ValueError:
            messagebox.showwarning("Warning", "Quantity must be integer and Price must be a number")
            return

        conn = None
        cursor = None
        try:
            conn = get_connection()
            cursor = conn.cursor()
            query = """INSERT INTO Medicine (name, category, quantity, price, expiry_date, status)
                       VALUES (%s, %s, %s, %s, %s, %s)"""
            cursor.execute(query, (name, category, qty, price, expiry, status))
            conn.commit()
            messagebox.showinfo("Success", "Medicine Added Successfully")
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
        self.qty_entry.delete(0, tk.END)
        self.price_entry.delete(0, tk.END)
        self.expiry_entry.delete(0, tk.END)
        self.category_combo.current(0)
        self.status_combo.current(0)


if __name__ == "__main__":
    root = tk.Tk()
    app = AddMedicine(root)
    root.mainloop()