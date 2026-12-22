from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)
DATABASE = "students.db"


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            roll INTEGER NOT NULL,
            branch TEXT NOT NULL,
            marks REAL NOT NULL,
            attendance REAL NOT NULL
        )
    """)
    conn.commit()
    conn.close()


@app.route("/")
def home():
    conn = get_db()
    students = conn.execute(
        "SELECT * FROM students ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return render_template("index.html", students=students)


@app.route("/add", methods=["GET", "POST"])
def add_student():
    if request.method == "POST":
        name = request.form["name"]
        roll = request.form["roll"]
        branch = request.form["branch"]
        marks = request.form["marks"]
        attendance = request.form["attendance"]

        conn = get_db()
        conn.execute("""
            INSERT INTO students
            (name, roll, branch, marks, attendance)
            VALUES (?, ?, ?, ?, ?)
        """, (name, roll, branch, marks, attendance))
        conn.commit()
        conn.close()

        return redirect(url_for("home"))

    return render_template("add_student.html")


@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_student(id):
    conn = get_db()

    if request.method == "POST":
        conn.execute("""
            UPDATE students SET name=?, roll=?,
            branch=?, marks=?, attendance=? WHERE id=?
        """, (
            request.form["name"],
            request.form["roll"],
            request.form["branch"],
            request.form["marks"],
            request.form["attendance"],
            id
        ))
        conn.commit()
        conn.close()
        return redirect(url_for("home"))

    student = conn.execute(
        "SELECT * FROM students WHERE id=?", (id,)
    ).fetchone()
    conn.close()

    if student is None:
        return "Student not found", 404

    return render_template("edit_student.html", student=student)


@app.route("/delete/<int:id>", methods=["POST"])
def delete_student(id):
    conn = get_db()
    conn.execute("DELETE FROM students WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for("home"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)