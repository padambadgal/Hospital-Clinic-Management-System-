from tkinter import *
import tkinter.messagebox as msg
import tkinter.ttk as ttk
import addAdmin
import manageAdmin

class Main:
    def __init__(self, id, name):
        self.id = id
        self.name = name
        self.root = Tk()
        self.root.title("Admin Dashboard")
        self.root.state("zoomed")

        self.mainMenu = Menu(self.root)
        self.root.config(menu=self.mainMenu)

        self.adminMenu = Menu(self.mainMenu, tearoff=0)
        self.mainMenu.add_cascade(label="Admin Menu", menu=self.adminMenu)
        self.adminMenu.add_command(label="Add Admin", command=self.openAddAdmin)
        self.adminMenu.add_command(label="Manage Admin", command=self.openManageAdmin)

        self.profileMenu = Menu(self.mainMenu, tearoff=0)
        self.mainMenu.add_cascade(label="Profile", menu=self.profileMenu)
        self.profileMenu.add_command(label="Edit Profile")
        self.profileMenu.add_command(label="Change Password")
        self.profileMenu.add_command(label="Logout")

        self.mainLabel = Label(self.root, text=f"Welcome {self.name}", font=("", 32, "bold"))
        self.mainLabel.pack(pady=20)

        # self.menuFrame = Frame(self.root)
        # self.menuFrame.pack(pady=20)
        #
        # self.adminMenuFrame = LabelFrame(self.menuFrame, text="Admin Menu", padx=30, pady=30)
        # self.adminMenuFrame.grid(row=0, column=0, padx=20)
        #
        # self.btn1 = Button(self.adminMenuFrame, text="Add Admin", command=self.openAddAdmin)
        # self.btn1.pack(pady=20)
        #
        # self.btn2 = Button(self.adminMenuFrame, text="Manage Admin", command=lambda : manageAdmin.Main())
        # self.btn2.pack(pady=20)

        # self.profileMenuFrame = LabelFrame(self.menuFrame, text="Admin Menu", padx=30, pady=30)
        # self.profileMenuFrame.grid(row=0, column=1, padx=20)
        #
        # self.btn3 = Button(self.profileMenuFrame, text="Edit Profile")
        # self.btn4 = Button(self.profileMenuFrame, text="Change Password")
        # self.btn5 = Button(self.profileMenuFrame, text="Logout")
        # self.btn3.pack(pady=20)
        # self.btn4.pack(pady=20)
        # self.btn5.pack(pady=20)

        self.root.mainloop()

    def openAddAdmin(self):
        addAdmin.Main()
    def openManageAdmin(self):
        manageAdmin.manageAdmin()

if __name__ == "__main__":
    Main(1,"Aryan Khanna")