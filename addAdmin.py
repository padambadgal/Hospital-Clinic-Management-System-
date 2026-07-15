from connection import get_connection
from tkinter import *
from tkinter import ttk
import tkinter.messagebox as msg

class Main:
    def __init__(self):
        self.root = Tk()
        self.root.geometry("700x500")
        self.root.title("Add Admin")

        self.mainLabel = Label(self.root, text="Add Admin",font=("", 28, "bold"))
        self.mainLabel.pack(pady=20)

        self.formFrame = Frame(self.root)
        self.formFrame.pack(pady=20)
        self.font = ("", 16)

        # LABELS
        self.lb1 = Label(self.formFrame, text="Enter Name", font=self.font)
        self.lb2 = Label(self.formFrame, text="Enter Email", font=self.font)
        self.lb3 = Label(self.formFrame, text="Enter Mobile", font=self.font)
        self.lb4 = Label(self.formFrame, text="Enter Password", font=self.font)
        self.lb5 = Label(self.formFrame, text="Select Role", font=self.font)

        # Desgin LABELS
        self.lb1.grid(row=0, column=0, padx=10, pady=10)
        self.lb2.grid(row=1, column=0, padx=10, pady=10)
        self.lb3.grid(row=2, column=0, padx=10, pady=10)
        self.lb4.grid(row=3, column=0, padx=10, pady=10)
        self.lb5.grid(row=4, column=0, padx=10, pady=10)

        # TXT
        self.txt1 = Entry(self.formFrame, font=self.font)
        self.txt2 = Entry(self.formFrame, font=self.font)
        self.txt3 = Entry(self.formFrame, font=self.font)
        self.txt4 = Entry(self.formFrame, font=self.font)
        # Desgin TXT
        self.txt1.grid(row=0, column=1, padx=10, pady=10)
        self.txt2.grid(row=1, column=1, padx=10, pady=10)
        self.txt3.grid(row=2, column=1, padx=10, pady=10)
        self.txt4.grid(row=3, column=1, padx=10, pady=10)

        self.role_var = StringVar()  # Variable to store selected role
        self.role_combobox = ttk.Combobox(self.formFrame, textvariable=self.role_var,font=self.font, state="readonly")
        self.role_combobox['values'] = ('Admin', 'Super Admin')  # Options
        self.role_combobox.set('Admin')  # Default selection
        self.role_combobox.grid(row=4, column=1, padx=10, pady=10)


        self.submitBtn = Button(self.root, text="Add Admin", font=self.font, command=self.insertOrders)
        self.submitBtn.pack(pady=20)

        self.root.mainloop()

    def insertOrders(self):
        self.name = self.txt1.get()
        self.email = self.txt2.get()
        self.mobile = self.txt3.get()
        self.password = self.txt4.get()
        self.role = self.role_var.get()

        if self.name == "" or self.email == "" or self.mobile == "" or self.password == "" or self.role == "":
            msg.showwarning("Warning", "Please enter all fields")
        else:
            if self.mobile.isdigit():
                self.conn = get_connection()
                self.cr = self.conn.cursor()
                q = f'insert into admin values(null, "{self.name}", "{self.email}", "{self.mobile}", "{self.password}", "{self.role}","Active")'
                self.cr.execute(q)
                self.conn.commit()
                msg.showinfo("Success", "Admin inserted successfully")
                self.txt1.delete(0, "end")
                self.txt2.delete(0, "end")
                self.txt3.delete(0, "end")
                self.txt4.delete(0, "end")
            else:
                msg.showwarning("Warning", "Please enter valid data")
if __name__ == "__main__":
    Main()
