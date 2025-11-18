import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector


def connect_db():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="abcd",
            database="course_db"
        )
        return conn
    except Exception as e:
        messagebox.showerror("Database Error", str(e))
        return None


class CourseRegistrationApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Course Registration Management System")
        self.root.geometry("1050x650")
        self.root.configure(bg="#E8F1FF")

        self.conn = connect_db()
        if not self.conn:
            self.root.destroy()
            return


        title = tk.Canvas(self.root, height=90, highlightthickness=0)
        title.pack(fill=tk.X)
        self.draw_gradient(title, 1050, 90, "#B3E5FC", "#E3F2FD")
        title.create_text(530, 45, text="Course Registration Management System",
                          font=("Poppins", 22, "bold"), fill="#0D47A1")


        menu = tk.Frame(self.root, bg="#E8F1FF")
        menu.pack(fill=tk.X, pady=10)
        tk.Button(menu, text="Manage Students", bg="#2196F3", fg="white",
                  font=("Poppins", 10, "bold"), command=self.student_ui).pack(side=tk.LEFT, padx=10)
        tk.Button(menu, text="Manage Courses", bg="#4CAF50", fg="white",
                  font=("Poppins", 10, "bold"), command=self.course_ui).pack(side=tk.LEFT, padx=10)
        tk.Button(menu, text="Manage Registrations", bg="#9C27B0", fg="white",
                  font=("Poppins", 10, "bold"), command=self.registration_ui).pack(side=tk.LEFT, padx=10)


        self.content = tk.Frame(self.root, bg="#E8F1FF")
        self.content.pack(fill=tk.BOTH, expand=True)


        self.student_ui()


    def draw_gradient(self, canvas, w, h, color1, color2):
        r1, g1, b1 = canvas.winfo_rgb(color1)
        r2, g2, b2 = canvas.winfo_rgb(color2)
        r_ratio = (r2 - r1) / h
        g_ratio = (g2 - g1) / h
        b_ratio = (b2 - b1) / h
        for i in range(h):
            nr = int(r1 + (r_ratio * i))
            ng = int(g1 + (g_ratio * i))
            nb = int(b1 + (b_ratio * i))
            color = f'#{nr>>8:02x}{ng>>8:02x}{nb>>8:02x}'
            canvas.create_line(0, i, w, i, fill=color)


    def clear_content(self):
        for widget in self.content.winfo_children():
            widget.destroy()


    def student_ui(self):
        self.clear_content()
        left = tk.Frame(self.content, bg="#E8F1FF")
        left.pack(side=tk.LEFT, padx=20, pady=10)
        right = tk.Frame(self.content, bg="#E8F1FF")
        right.pack(side=tk.LEFT, padx=10, pady=10, fill=tk.BOTH, expand=True)

        tk.Label(left, text="Student ID:", bg="#E8F1FF", font=("Poppins", 11)).grid(row=0, column=0, pady=5)
        tk.Label(left, text="Name:", bg="#E8F1FF", font=("Poppins", 11)).grid(row=1, column=0, pady=5)
        tk.Label(left, text="Email:", bg="#E8F1FF", font=("Poppins", 11)).grid(row=2, column=0, pady=5)

        self.sid = tk.Entry(left, bg="#D6EAF8")
        self.sname = tk.Entry(left, bg="#D6EAF8")
        self.semail = tk.Entry(left, bg="#D6EAF8")
        self.sid.grid(row=0, column=1, pady=5)
        self.sname.grid(row=1, column=1, pady=5)
        self.semail.grid(row=2, column=1, pady=5)

        tk.Button(left, text="Add", bg="#4CAF50", fg="white", width=12, command=self.add_student).grid(row=3, column=0, pady=5)
        tk.Button(left, text="Update", bg="#FF9800", fg="white", width=12, command=self.update_student).grid(row=3, column=1, pady=5)
        tk.Button(left, text="Delete", bg="#F44336", fg="white", width=12, command=self.delete_student).grid(row=4, column=0, pady=5)
        tk.Button(left, text="Clear", bg="#9C27B0", fg="white", width=12, command=self.clear_student_fields).grid(row=4, column=1, pady=5)

        self.student_table = ttk.Treeview(right, columns=("ID", "Name", "Email"), show="headings")
        for col in ("ID", "Name", "Email"):
            self.student_table.heading(col, text=col)
            self.student_table.column(col, width=150)
        self.student_table.pack(fill=tk.BOTH, expand=True)

        self.student_table.bind("<<TreeviewSelect>>", self.load_student)
        self.view_students()

    def add_student(self):
        try:
            cur = self.conn.cursor()
            cur.execute("INSERT INTO students VALUES (%s, %s, %s)",
                        (self.sid.get(), self.sname.get(), self.semail.get()))
            self.conn.commit()
            messagebox.showinfo("Success", "Student added successfully!")
            self.view_students()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def view_students(self):
        for i in self.student_table.get_children():
            self.student_table.delete(i)
        cur = self.conn.cursor()
        cur.execute("SELECT * FROM students")
        for row in cur.fetchall():
            self.student_table.insert("", tk.END, values=row)

    def load_student(self, event):
        selected = self.student_table.focus()
        if selected:
            values = self.student_table.item(selected, "values")
            self.sid.delete(0, tk.END)
            self.sname.delete(0, tk.END)
            self.semail.delete(0, tk.END)
            self.sid.insert(0, values[0])
            self.sname.insert(0, values[1])
            self.semail.insert(0, values[2])

    def update_student(self):
        try:
            cur = self.conn.cursor()
            cur.execute("UPDATE students SET name=%s, email=%s WHERE student_id=%s",
                        (self.sname.get(), self.semail.get(), self.sid.get()))
            self.conn.commit()
            messagebox.showinfo("Updated", "Student updated successfully!")
            self.view_students()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def delete_student(self):
        try:
            cur = self.conn.cursor()
            cur.execute("DELETE FROM students WHERE student_id=%s", (self.sid.get(),))
            self.conn.commit()
            messagebox.showinfo("Deleted", "Student deleted successfully!")
            self.view_students()
            self.clear_student_fields()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def clear_student_fields(self):
        self.sid.delete(0, tk.END)
        self.sname.delete(0, tk.END)
        self.semail.delete(0, tk.END)


    def course_ui(self):
        self.clear_content()
        left = tk.Frame(self.content, bg="#FFF7E6")
        left.pack(side=tk.LEFT, padx=20, pady=10)
        right = tk.Frame(self.content, bg="#FFF7E6")
        right.pack(side=tk.LEFT, padx=10, pady=10, fill=tk.BOTH, expand=True)

        tk.Label(left, text="Course ID:", bg="#FFF7E6", font=("Poppins", 11)).grid(row=0, column=0, pady=5)
        tk.Label(left, text="Course Name:", bg="#FFF7E6", font=("Poppins", 11)).grid(row=1, column=0, pady=5)
        tk.Label(left, text="Instructor:", bg="#FFF7E6", font=("Poppins", 11)).grid(row=2, column=0, pady=5)
        tk.Label(left, text="Credits:", bg="#FFF7E6", font=("Poppins", 11)).grid(row=3, column=0, pady=5)

        self.cid = tk.Entry(left, bg="#FFF3E0")
        self.cname = tk.Entry(left, bg="#FFF3E0")
        self.cinstructor = tk.Entry(left, bg="#FFF3E0")
        self.ccredits = tk.Entry(left, bg="#FFF3E0")
        self.cid.grid(row=0, column=1, pady=5)
        self.cname.grid(row=1, column=1, pady=5)
        self.cinstructor.grid(row=2, column=1, pady=5)
        self.ccredits.grid(row=3, column=1, pady=5)

        tk.Button(left, text="Add", bg="#4CAF50", fg="white", width=12, command=self.add_course).grid(row=4, column=0, pady=5)
        tk.Button(left, text="Update", bg="#FF9800", fg="white", width=12, command=self.update_course).grid(row=4, column=1, pady=5)
        tk.Button(left, text="Delete", bg="#F44336", fg="white", width=12, command=self.delete_course).grid(row=5, column=0, pady=5)
        tk.Button(left, text="Clear", bg="#9C27B0", fg="white", width=12, command=self.clear_course_fields).grid(row=5, column=1, pady=5)

        self.course_table = ttk.Treeview(right, columns=("ID", "Name", "Instructor", "Credits"), show="headings")
        for col in ("ID", "Name", "Instructor", "Credits"):
            self.course_table.heading(col, text=col)
            self.course_table.column(col, width=150)
        self.course_table.pack(fill=tk.BOTH, expand=True)

        self.course_table.bind("<<TreeviewSelect>>", self.load_course)
        self.view_courses()

    def add_course(self):
        try:
            cur = self.conn.cursor()
            cur.execute("INSERT INTO courses VALUES (%s, %s, %s, %s)",
                        (self.cid.get(), self.cname.get(), self.cinstructor.get(), self.ccredits.get()))
            self.conn.commit()
            messagebox.showinfo("Success", "Course added successfully!")
            self.view_courses()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def view_courses(self):
        for i in self.course_table.get_children():
            self.course_table.delete(i)
        cur = self.conn.cursor()
        cur.execute("SELECT * FROM courses")
        for row in cur.fetchall():
            self.course_table.insert("", tk.END, values=row)

    def load_course(self, event):
        selected = self.course_table.focus()
        if selected:
            values = self.course_table.item(selected, "values")
            self.cid.delete(0, tk.END)
            self.cname.delete(0, tk.END)
            self.cinstructor.delete(0, tk.END)
            self.ccredits.delete(0, tk.END)
            self.cid.insert(0, values[0])
            self.cname.insert(0, values[1])
            self.cinstructor.insert(0, values[2])
            self.ccredits.insert(0, values[3])

    def update_course(self):
        try:
            cur = self.conn.cursor()
            cur.execute("UPDATE courses SET course_name=%s, instructor=%s, credits=%s WHERE course_id=%s",
                        (self.cname.get(), self.cinstructor.get(), self.ccredits.get(), self.cid.get()))
            self.conn.commit()
            messagebox.showinfo("Updated", "Course updated successfully!")
            self.view_courses()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def delete_course(self):
        try:
            cur = self.conn.cursor()
            cur.execute("DELETE FROM courses WHERE course_id=%s", (self.cid.get(),))
            self.conn.commit()
            messagebox.showinfo("Deleted", "Course deleted successfully!")
            self.view_courses()
            self.clear_course_fields()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def clear_course_fields(self):
        self.cid.delete(0, tk.END)
        self.cname.delete(0, tk.END)
        self.cinstructor.delete(0, tk.END)
        self.ccredits.delete(0, tk.END)


    def registration_ui(self):
        self.clear_content()
        left = tk.Frame(self.content, bg="#E6FFFA")
        left.pack(side=tk.LEFT, padx=20, pady=10)
        right = tk.Frame(self.content, bg="#E6FFFA")
        right.pack(side=tk.LEFT, padx=10, pady=10, fill=tk.BOTH, expand=True)

        tk.Label(left, text="Student ID:", bg="#E6FFFA", font=("Poppins", 11)).grid(row=0, column=0, pady=5)
        tk.Label(left, text="Course ID:", bg="#E6FFFA", font=("Poppins", 11)).grid(row=1, column=0, pady=5)

        self.rsid = tk.Entry(left, bg="#E0F2F1")
        self.rcid = tk.Entry(left, bg="#E0F2F1")
        self.rsid.grid(row=0, column=1, pady=5)
        self.rcid.grid(row=1, column=1, pady=5)

        tk.Button(left, text="Register", bg="#009688", fg="white", width=12, command=self.register_course).grid(row=2, column=0, pady=5)
        tk.Button(left, text="Delete", bg="#F44336", fg="white", width=12, command=self.delete_registration).grid(row=2, column=1, pady=5)
        tk.Button(left, text="Clear", bg="#9C27B0", fg="white", width=12, command=self.clear_registration_fields).grid(row=3, column=0, pady=5)
        tk.Button(left, text="Refresh", bg="#2196F3", fg="white", width=12, command=self.view_registrations).grid(row=3, column=1, pady=5)

        table_frame = tk.Frame(right, bd=4, relief=tk.RIDGE, bg="lightblue")
        table_frame.pack(fill=tk.BOTH, expand=True)

        scroll_x = tk.Scrollbar(table_frame, orient=tk.HORIZONTAL)
        scroll_y = tk.Scrollbar(table_frame, orient=tk.VERTICAL)
        self.reg_table = ttk.Treeview(
            table_frame,
            columns=("reg_id", "student_id", "course_id"),
            xscrollcommand=scroll_x.set,
            yscrollcommand=scroll_y.set
        )
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_x.config(command=self.reg_table.xview)
        scroll_y.config(command=self.reg_table.yview)

        self.reg_table.heading("reg_id", text="Reg ID")
        self.reg_table.heading("student_id", text="Student ID")
        self.reg_table.heading("course_id", text="Course ID")
        self.reg_table['show'] = 'headings'

        self.reg_table.column("reg_id", width=100)
        self.reg_table.column("student_id", width=150)
        self.reg_table.column("course_id", width=150)

        self.reg_table.pack(fill=tk.BOTH, expand=1)
        self.reg_table.bind("<<TreeviewSelect>>", self.load_registration)
        self.view_registrations()

    def register_course(self):
        try:
            cur = self.conn.cursor()
            cur.execute("INSERT INTO registrations(student_id, course_id) VALUES (%s, %s)",
                        (self.rsid.get(), self.rcid.get()))
            self.conn.commit()
            messagebox.showinfo("Success", "Course registered successfully!")
            self.view_registrations()
            self.clear_registration_fields()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def view_registrations(self):
        for i in self.reg_table.get_children():
            self.reg_table.delete(i)
        cur = self.conn.cursor()
        cur.execute("SELECT * FROM registrations")
        for row in cur.fetchall():
            self.reg_table.insert("", tk.END, values=row)

    def load_registration(self, event):
        selected = self.reg_table.focus()
        if selected:
            values = self.reg_table.item(selected, "values")
            self.rsid.delete(0, tk.END)
            self.rcid.delete(0, tk.END)
            self.rsid.insert(0, values[1])
            self.rcid.insert(0, values[2])

    def delete_registration(self):
        selected = self.reg_table.focus()
        if not selected:
            messagebox.showwarning("Warning", "Please select a registration to delete")
            return
        values = self.reg_table.item(selected, "values")
        try:
            cur = self.conn.cursor()
            cur.execute("DELETE FROM registrations WHERE reg_id=%s", (values[0],))
            self.conn.commit()
            messagebox.showinfo("Deleted", "Registration deleted successfully!")
            self.view_registrations()
            self.clear_registration_fields()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def clear_registration_fields(self):
        self.rsid.delete(0, tk.END)
        self.rcid.delete(0, tk.END)


if __name__ == "__main__":
    root = tk.Tk()
    app = CourseRegistrationApp(root)
    root.mainloop()


