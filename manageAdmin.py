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
        #self.root = Tk.messagebox.showinfo("Insert Orders",)

        columns = ["id", "name", "email", "mobile", "password", "role","status"]

        self.showTable = ttk.Treeview(self.root,columns=columns)

        for i in columns:
            self.showTable.heading(i, text=i.capitalize())
        self.showTable['show'] = 'headings'

        self.showTable.pack(pady=20, padx=20, expand=True, fill='both')

        self.style = ttk.Style()
        self.style.configure("Treeview", font=("", 14), rowheight=30)
        self.style.configure("Treeview.Heading", font=("", 14))
        self.getValues()

        self.deleteBtn = Button(
            self.root,
            text="Delete",
            bg="red",
            fg="white",
            command=self.deleteAdmin
        )
        self.deleteBtn.pack(side=LEFT, padx=20, pady=10)

        self.updateBtn = Button(
            self.root,
            text="Update",
            bg="green",
            fg="white",
            command=self.updateAdmin
        )
        self.updateBtn.pack(side=LEFT, padx=20, pady=10)

        self.ReloadBtn = Button(
            self.root,
            text="Reload",
            bg="yellow",
            fg="black",
            command=self.reload
        )
        self.ReloadBtn.pack(side=LEFT, padx=20, pady=10)
        self.root.mainloop()

    def getValues(self):
        q = "select * from admin"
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
        Label(self.updateWindow, text="Password", font=font).grid(row=3, column=0, padx=10, pady=10)
        Label(self.updateWindow, text="Role", font=font).grid(row=4, column=0, padx=10, pady=10)

        txt1 = Entry(self.updateWindow, font=font, width=30)
        txt2 = Entry(self.updateWindow, font=font, width=30)
        txt3 = Entry(self.updateWindow, font=font, width=30)
        txt4 = Entry(self.updateWindow, font=font, width=30)
        txt5 = Entry(self.updateWindow, font=font, width=30)

        txt1.grid(row=0, column=1, padx=10, pady=10)
        txt2.grid(row=1, column=1, padx=10, pady=10)
        txt3.grid(row=2, column=1, padx=10, pady=10)
        txt4.grid(row=3, column=1, padx=10, pady=10)
        txt5.grid(row=4, column=1, padx=10, pady=10)

        # Fill existing data
        txt1.insert(0, row[1])
        txt2.insert(0, row[2])
        txt3.insert(0, row[3])
        txt4.insert(0, row[4])
        txt5.insert(0, row[5])

        def saveUpdate():
            con = get_connection()
            cur = con.cursor()

            q = """
                UPDATE admin
                SET name=%s,
                    email=%s,
                    mobile=%s,
                    password=%s,
                    role=%s
                WHERE id = %s \
                """

            cur.execute(q, (
                txt1.get(),
                txt2.get(),
                txt3.get(),
                txt4.get(),
                txt5.get(),
                self.admin_id
            ))

            con.commit()
            con.close()

            messagebox.showinfo("Success", "Admin updated successfully.")

            self.updateWindow.destroy()
            self.getValues()

        Button(
            self.updateWindow,
            text="Save Update",
            bg="green",
            fg="white",
            command=saveUpdate
        ).grid(row=5, column=0, columnspan=2, pady=20)

    def reload(self):

            self.showTable.delete(*self.showTable.get_children())

            con = get_connection()
            cur = con.cursor()
            cur.execute("SELECT * FROM admin ORDER BY id")
            results = cur.fetchall()
            con.close()

            # Method 3: Insert fresh data
            for record in results:
                self.showTable.insert("", END, values=record)

            self.root.update()
            messagebox.showinfo("Success", f"Reloaded {len(results)} records!")

obj = manageAdmin()