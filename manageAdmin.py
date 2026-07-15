from tkinter import *
from tkinter import ttk
import tkinter.messagebox as messagebox
from connection import get_connection

class manageAdmin:
    def __init__(self):
        self.root = Tk()
        self.root.title("Manage Admin")
        self.root.geometry("900x450")

        self.conn = get_connection()
        self.cr = self.conn.cursor()

        columns = ["id", "name", "email", "mobile", "role","status"]

        self.formFrame = Frame(self.root)
        self.formFrame.pack(pady=20)

        self.lb = Label(self.formFrame, text="Search Admin", font=("", 14))
        self.txt = Entry(self.formFrame, font=("", 14))
        self.btn1 = Button(self.formFrame, text="Search", font=("", 14), command=self.search)
        self.deleteBtn = Button(
            self.formFrame,
            text="Delete",
            font=("", 14),
            bg="red",
            fg="white",
            command=self.deleteAdmin
        )
        self.updateBtn = Button(
            self.formFrame,
            text="Update",
            font=("", 14),
            bg="green",
            fg="white",
            command=self.updateAdmin
        )
        self.ReloadBtn = Button(
            self.formFrame,
            text="Reload",
            font=("", 14),
            bg="yellow",
            fg="black",
            command=self.refreshData
        )

        self.lb.grid(row=0, column=0, padx=10, pady=10)
        self.txt.grid(row=0, column=1, padx=10)
        self.btn1.grid(row=0, column=2, padx=10)
        self.deleteBtn.grid(row=0, column=3, padx=10)
        self.updateBtn.grid(row=0, column=4, padx=10)
        self.ReloadBtn.grid(row=0, column=5, padx=10)

        self.showTable = ttk.Treeview(self.root,columns=columns)

        for i in columns:
            self.showTable.heading(i, text=i.capitalize())
        self.showTable['show'] = 'headings'

        self.showTable.pack(pady=20, padx=20, expand=True, fill='both')

        self.style = ttk.Style()
        self.style.configure("Treeview", font=("", 14), rowheight=30)
        self.style.configure("Treeview.Heading", font=("", 14))
        self.getValues()

        self.root.mainloop()

    def search(self):
        txt = self.txt.get()
        q = f"select * from admin where name like '%{txt}%'"
        self.cr.execute(q)
        result = self.cr.fetchall()
        for row in self.showTable.get_children():
            self.showTable.delete(row)
        index = 0
        for i in result:
            self.showTable.insert("", values=i, index=index)
            index += 1
        messagebox.showinfo("Success", f"Found {len(result)} record(s) for '{txt}'.")

    def getValues(self):
        q = "select id,name,email,mobile,role,status from admin"
        self.cr.execute(q)
        result = self.cr.fetchall()
        for row in self.showTable.get_children():
            self.showTable.delete(row)
        index = 0
        for i in result:
            self.showTable.insert("", values=i, index=index)
            index += 1

    def deleteAdmin(self):
        selected = self.showTable.focus()

        if selected == "":
            messagebox.showerror("Error", "Select Record")
            return

        data = self.showTable.item(selected)

        admin_id = data["values"][0]

        con = get_connection()
        cur = con.cursor()

        cur.execute("DELETE FROM admin WHERE id=%s", (admin_id,))

        con.commit()
        con.close()

        messagebox.showinfo("Success", "Record Deleted")
        self.getValues()

    def updateAdmin(self):
        selected = self.showTable.focus()

        if selected == "":
            messagebox.showerror("Error", "Please select a record.")
            return

        data = self.showTable.item(selected)
        row = data["values"]

        self.admin_id = row[0]

        # ---------------- Update Window ---------------- #
        self.updateWindow = Toplevel(self.root)
        self.updateWindow.title("Update Admin")
        self.updateWindow.geometry("450x350")
        self.updateWindow.resizable(False, False)

        font = ("Arial", 12)

        Label(self.updateWindow, text="Name", font=font).grid(row=0, column=0, padx=10, pady=10)
        Label(self.updateWindow, text="Email", font=font).grid(row=1, column=0, padx=10, pady=10)
        Label(self.updateWindow, text="Mobile", font=font).grid(row=2, column=0, padx=10, pady=10)
        Label(self.updateWindow, text="Role", font=font).grid(row=4, column=0, padx=10, pady=10)

        txt1 = Entry(self.updateWindow, font=font, width=30)
        txt2 = Entry(self.updateWindow, font=font, width=30)
        txt3 = Entry(self.updateWindow, font=font, width=30)
        txt4 = Entry(self.updateWindow, font=font, width=30)

        txt1.grid(row=0, column=1, padx=10, pady=10)
        txt2.grid(row=1, column=1, padx=10, pady=10)
        txt3.grid(row=2, column=1, padx=10, pady=10)
        txt4.grid(row=4, column=1, padx=10, pady=10)

        # Fill existing data
        txt1.insert(0, row[1])
        txt2.insert(0, row[2])
        txt3.insert(0, row[3])
        txt4.insert(0, row[5])

        def saveUpdate():
            con = get_connection()
            cur = con.cursor()

            q = """
                UPDATE admin
                SET name=%s,
                    email=%s,
                    mobile=%s,
                    role=%s
                WHERE id = %s \
                """

            cur.execute(q, (
                txt1.get(),
                txt2.get(),
                txt3.get(),
                txt4.get(),
                self.admin_id
            ))

            con.commit()
            con.close()

            messagebox.showinfo("Success", "Admin updated successfully.", parent=self.updateWindow)

            self.updateWindow.destroy()
            self.conn = get_connection()
            self.cr = self.conn.cursor()
            self.getValues()

    def refreshData(self):
        self.txt.delete(0, "end")
        self.getValues()

if __name__ == "__main__":
   manageAdmin()