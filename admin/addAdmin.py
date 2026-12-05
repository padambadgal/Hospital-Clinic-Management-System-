import tkinter as tk
from tkinter import ttk, messagebox
import re
from connection import get_connection

class AddAdmin:
    """Add Admin Module"""
    
    def __init__(self, parent, user_data=None):
        self.parent = parent
        self.user_data = user_data
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the add admin interface"""
        # Main frame
        main_frame = ttk.Frame(self.parent, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title = tk.Label(
            main_frame,
            text="Add New Admin",
            font=('Arial', 18, 'bold'),
            fg='#2c3e50'
        )
        title.pack(anchor='w', pady=(0, 20))
        
        # Form frame
        form_frame = ttk.Frame(main_frame)
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        # Name
        ttk.Label(form_frame, text="Full Name:", font=('Arial', 10)).grid(row=0, column=0, sticky='w', pady=5, padx=5)
        self.name_entry = ttk.Entry(form_frame, font=('Arial', 10), width=30)
        self.name_entry.grid(row=0, column=1, pady=5, padx=5, sticky='w')
        self.name_entry.focus()
        
        # Email
        ttk.Label(form_frame, text="Email:", font=('Arial', 10)).grid(row=1, column=0, sticky='w', pady=5, padx=5)
        self.email_entry = ttk.Entry(form_frame, font=('Arial', 10), width=30)
        self.email_entry.grid(row=1, column=1, pady=5, padx=5, sticky='w')
        
        # Mobile
        ttk.Label(form_frame, text="Mobile Number:", font=('Arial', 10)).grid(row=2, column=0, sticky='w', pady=5, padx=5)
        self.mobile_entry = ttk.Entry(form_frame, font=('Arial', 10), width=30)
        self.mobile_entry.grid(row=2, column=1, pady=5, padx=5, sticky='w')
        
        # Password
        ttk.Label(form_frame, text="Password:", font=('Arial', 10)).grid(row=3, column=0, sticky='w', pady=5, padx=5)
        self.password_entry = ttk.Entry(form_frame, font=('Arial', 10), width=30, show="•")
        self.password_entry.grid(row=3, column=1, pady=5, padx=5, sticky='w')
        
        # Confirm Password
        ttk.Label(form_frame, text="Confirm Password:", font=('Arial', 10)).grid(row=4, column=0, sticky='w', pady=5, padx=5)
        self.confirm_password_entry = ttk.Entry(form_frame, font=('Arial', 10), width=30, show="•")
        self.confirm_password_entry.grid(row=4, column=1, pady=5, padx=5, sticky='w')
        
        # Status
        ttk.Label(form_frame, text="Status:", font=('Arial', 10)).grid(row=5, column=0, sticky='w', pady=5, padx=5)
        self.status_var = tk.StringVar(value="Active")
        status_combo = ttk.Combobox(form_frame, textvariable=self.status_var, values=['Active', 'Inactive'], width=28, state='readonly')
        status_combo.grid(row=5, column=1, pady=5, padx=5, sticky='w')
        
        # Role (hidden/admin only)
        self.role_var = tk.StringVar(value="Admin")
        
        # Button frame
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=20)
        
        # Buttons
        save_btn = ttk.Button(button_frame, text="Save", command=self.save_admin, width=15)
        save_btn.pack(side=tk.LEFT, padx=5)
        
        clear_btn = ttk.Button(button_frame, text="Clear", command=self.clear_form, width=15)
        clear_btn.pack(side=tk.LEFT, padx=5)
        
        cancel_btn = ttk.Button(button_frame, text="Cancel", command=self.cancel, width=15)
        cancel_btn.pack(side=tk.LEFT, padx=5)
        
        # Configure grid weights
        form_frame.grid_columnconfigure(1, weight=1)
        
    def validate_email(self, email):
        """Validate email format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email)
    
    def validate_mobile(self, mobile):
        """Validate mobile number (10 digits)"""
        return re.match(r'^[0-9]{10}$', mobile)
    
    def clear_form(self):
        """Clear all form fields"""
        self.name_entry.delete(0, tk.END)
        self.email_entry.delete(0, tk.END)
        self.mobile_entry.delete(0, tk.END)
        self.password_entry.delete(0, tk.END)
        self.confirm_password_entry.delete(0, tk.END)
        self.status_var.set("Active")
        self.name_entry.focus()
        
    def cancel(self):
        """Cancel and clear the form"""
        self.clear_form()
        
    def save_admin(self):
        """Save admin to database"""
        conn = None
        cursor = None
        try:
            # Get form values
            name = self.name_entry.get().strip()
            email = self.email_entry.get().strip()
            mobile = self.mobile_entry.get().strip()
            password = self.password_entry.get().strip()
            confirm_password = self.confirm_password_entry.get().strip()
            status = self.status_var.get()
            role = "Admin"
            
            # Validate required fields
            if not all([name, email, mobile, password, confirm_password]):
                messagebox.showerror("Error", "All fields are required")
                self.name_entry.focus()
                return
            
            # Validate email
            if not self.validate_email(email):
                messagebox.showerror("Error", "Please enter a valid email address")
                self.email_entry.focus()
                return
            
            # Validate mobile
            if not self.validate_mobile(mobile):
                messagebox.showerror("Error", "Please enter a valid 10-digit mobile number")
                self.mobile_entry.focus()
                return
            
            # Validate password
            if len(password) < 6:
                messagebox.showerror("Error", "Password must be at least 6 characters long")
                self.password_entry.focus()
                return
            
            # Check if passwords match
            if password != confirm_password:
                messagebox.showerror("Error", "Passwords do not match")
                self.confirm_password_entry.focus()
                return
            
            # Check for duplicate email
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM Admin WHERE email = %s", (email,))
            existing_email = cursor.fetchone()
            if existing_email:
                messagebox.showerror("Error", "Email already exists")
                self.email_entry.focus()
                return
            
            # Check for duplicate mobile
            cursor.execute("SELECT id FROM Admin WHERE mobile = %s", (mobile,))
            existing_mobile = cursor.fetchone()
            if existing_mobile:
                messagebox.showerror("Error", "Mobile number already exists")
                self.mobile_entry.focus()
                return
            
            # Confirm save
            if not messagebox.askyesno("Confirm", "Are you sure you want to add this admin?"):
                return
            
            # Prepare data
            admin_data = {
                'name': name,
                'email': email,
                'mobile': mobile,
                'password': password,
                'role': role,
                'status': status
            }
            
            # Insert admin
            cursor.execute(
                """INSERT INTO Admin (name, email, mobile, password, role, status)
                   VALUES (%s, %s, %s, %s, %s, %s)""",
                (admin_data['name'], admin_data['email'], admin_data['mobile'],
                 admin_data['password'], admin_data['role'], admin_data['status'])
            )
            conn.commit()
            admin_id = cursor.lastrowid

            if admin_id:
                messagebox.showinfo("Success", "Admin added successfully!")
                self.clear_form()
                # Refresh manage admin window if open
                self.refresh_manage_window()
            else:
                messagebox.showerror("Error", "Failed to add admin")
                
        except Exception as e:
            if conn:
                conn.rollback()
            messagebox.showerror("Error", f"Failed to save admin: {str(e)}")
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()
    
    def refresh_manage_window(self):
        """Refresh the manage admin window if it exists"""
        try:
            # Find manage admin window and refresh
            for widget in self.parent.winfo_children():
                if isinstance(widget, tk.Toplevel):
                    if "Manage Admin" in widget.title():
                        # Call refresh method
                        for child in widget.winfo_children():
                            if hasattr(child, 'refresh_data'):
                                child.refresh_data()
                                break
        except:
            pass