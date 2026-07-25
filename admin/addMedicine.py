import tkinter as tk
from tkinter import ttk, messagebox
from connection import get_connection


class AddMedicine:
    def __init__(self, root):
        self.root = root
        self.root.title("Add Medicine")
        self.root.geometry("500x400")
        self.root.resizable(False, False)

        frame = ttk.Frame(self.root, padding="20")
        frame.pack(fill="both", expand=True)

        # Fields
        ttk.Label(frame, text="Name:").grid(row=0, column=0, sticky="e", pady=5)
        self.name_entry = ttk.Entry(frame, width=30)
        self.name_entry.grid(row=0, column=1, pady=5)

        ttk.Label(frame, text="Category:").grid(row=1, column=0, sticky="e", pady=5)
        self.category_entry = ttk.Entry(frame, width=30)
        self.category_entry.grid(row=1, column=1, pady=5)

        ttk.Label(frame, text="Quantity:").grid(row=2, column=0, sticky="e", pady=5)
        self.qty_entry = ttk.Entry(frame, width=30)
        self.qty_entry.grid(row=2, column=1, pady=5)

        ttk.Label(frame, text="Price:").grid(row=3, column=0, sticky="e", pady=5)
        self.price_entry = ttk.Entry(frame, width=30)
        self.price_entry.grid(row=3, column=1, pady=5)

        ttk.Label(frame, text="Expiry Date (YYYY-MM-DD):").grid(row=4, column=0, sticky="e", pady=5)
        self.expiry_entry = ttk.Entry(frame, width=30)
        self.expiry_entry.grid(row=4, column=1, pady=5)

        ttk.Label(frame, text="Status:").grid(row=5, column=0, sticky="e", pady=5)
        self.status_combo = ttk.Combobox(frame, values=["Active", "Inactive"], width=28)
        self.status_combo.grid(row=5, column=1, pady=5)
        self.status_combo.current(0)

        # Buttons
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=6, column=0, columnspan=2, pady=20)

        save_btn = ttk.Button(btn_frame, text="Save", command=self.save_medicine)
        save_btn.pack(side="left", padx=5)

        clear_btn = ttk.Button(btn_frame, text="Clear", command=self.clear_fields)
        clear_btn.pack(side="left", padx=5)

        close_btn = ttk.Button(btn_frame, text="Close", command=self.root.destroy)
        close_btn.pack(side="left", padx=5)

    def save_medicine(self):
        name = self.name_entry.get().strip()
        category = self.category_entry.get().strip()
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
            messagebox.showwarning("Warning", "Quantity must be integer and Price must be number")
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
        self.category_entry.delete(0, tk.END)
        self.qty_entry.delete(0, tk.END)
        self.price_entry.delete(0, tk.END)
        self.expiry_entry.delete(0, tk.END)
        self.status_combo.current(0)


if __name__ == "__main__":
    root = tk.Tk()
    app = AddMedicine(root)
    root.mainloop()