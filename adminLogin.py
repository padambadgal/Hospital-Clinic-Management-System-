from connection import get_connection
from tkinter import *
import tkinter.messagebox as msg
import adminDashboard

class Main:
    def __init__(self):
        self.root = Tk()
        self.root.geometry("700x500")
        self.root.title("Admin Login")

        self.mainLabel = Label(self.root, text="Admin Login",font=("", 28, "bold"))
        self.mainLabel.pack(pady=20)

        self.formFrame = Frame(self.root)
        self.formFrame.pack(pady=20)
        self.font = ("", 16)

        self.lb1 = Label(self.formFrame, text="Enter Email", font=self.font)
        self.lb2 = Label(self.formFrame, text="Enter Password", font=self.font)
        self.lb1.grid(row=0, column=0, padx=10, pady=10)
        self.lb2.grid(row=1, column=0, padx=10, pady=10)

        self.txt1 = Entry(self.formFrame, font=self.font)
        self.txt2 = Entry(self.formFrame, font=self.font, show="*")
        self.txt1.grid(row=0, column=1, padx=10, pady=10)
        self.txt2.grid(row=1, column=1, padx=10, pady=10)

        self.submitBtn = Button(self.root, text="Submit", font=self.font, command=self.login)
        self.submitBtn.pack(pady=20)

        self.root.mainloop()

    def login(self):
        self.email = self.txt1.get()
        self.password = self.txt2.get()

        if self.email == "" or self.password == "":
            msg.showwarning("Warning", "Please enter all fields")
        else:
            self.conn = get_connection()
            self.cr = self.conn.cursor()
            q = f"select * from admin where email='{self.email}' and password='{self.password}'"
            self.cr.execute(q)
            result = self.cr.fetchone()
            if result == None:
                msg.showwarning("Warning", "Invalid Email/Password")
            else:
                msg.showinfo("Succees", "Login Successfull")
                self.root.destroy()
                id = result[0]
                name = result[1]
                adminDashboard.Main(id, name)

if __name__ == '__main__':
    Main()