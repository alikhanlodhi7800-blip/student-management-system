from flask import Flask,request,redirect,session,flash, render_template_string, url_for
import sqlite3
from pathlib import Path
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "change-this-secret-key"
DB = Path(__file__).with_name("school.db")


# DATABASE
def connect():
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    return db


def setup():
     with connect() as db:

        db.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            roll_no TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            father TEXT,
            class_name TEXT NOT NULL,
            phone TEXT
        );

        CREATE TABLE IF NOT EXISTS teachers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            subject TEXT NOT NULL,
            phone TEXT
        );
        """)

        columns = [
        row[1] for row in db.execute("PRAGMA table_info(students)")
    ]

        for column in ["total_fee", "paid_fee", "remaining_fee"]:
         if column not in columns:
             db.execute(
                f"ALTER TABLE students ADD COLUMN {column} REAL DEFAULT 0"
            )
        db.execute("""
            INSERT INTO users (username, password)
            VALUES (?, ?)
            ON CONFLICT(username)
            DO UPDATE SET password = excluded.password
        """, (
            "admin",
            generate_password_hash("admin123")
        ))


# LOGIN REQUIRED
def login_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if "user" not in session:
            return redirect(url_for("login"))
        return func(*args, **kwargs)
    return wrapper


# HTML AND CSS DESIGN
STYLE = """
<style>
* {
    box-sizing: border-box;
}

.left-sidebar {
  width: 240px;
  background: #0b0c2a;
  color: #ffffff;
  padding: 20px 14px;
  position: fixed;
  top: 0;
  left: 0;
  bottom: 0;
  display: flex;
  flex-direction: column;
  gap: 8px;
  z-index: 100;
}

.sidebar-title {
  font-size: 18px;
  font-weight: bold;
  padding: 8px 10px 16px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.15);
  margin-bottom: 6px;
}

.sidebar-search {
  width: 100%;
  padding: 10px 12px;
  border-radius: 8px;
  border: none;
  outline: none;
  font-size: 14px;
  margin-bottom: 10px;
}

.sidebar-link {
  color: #dce3f0;
  text-decoration: none;
  padding: 11px 12px;
  border-radius: 8px;
  font-size: 14px;
}

.sidebar-link:hover,
.sidebar-link.active {
  background: #1f6feb;
  color: #ffffff;
}

.content-area {
  margin-left: 240px;
  width: calc(100% - 240px);
}

header {
    background: #183b66;
    color: white;
    padding: 25px 5%;
}

header h1 {
    margin: 0;
}

.container {
    width: 90%;
    max-width: 1100px;
    margin: 25px auto;
}

.card {
    background: white;
    padding: 22px;
    margin-bottom: 22px;
    border-radius: 10px;
    box-shadow: 0 3px 12px #0001;
}

.stats {
    display: flex;
    gap: 20px;
}

.stats .card {
    flex: 1;
    text-align: center;
}

.stats h2 {
    color: #2465a5;
    font-size: 30px;
}

.forms {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 20px;
}

input {
    width: 100%;
    padding: 11px;
    margin: 8px 0 13px;
    border: 1px solid #ccd5e1;
    border-radius: 6px;
}

label {
    font-weight: bold;
}

button, .logout {
    padding: 11px 18px;
    border: none;
    border-radius: 6px;
    background: #2465a5;
    color: white;
    cursor: pointer;
    text-decoration: none;
}

button:hover {
    background: #183b66;
}

.logout {
    float: right;
    background: #c43d49;
}

table {
    width: 100%;
    border-collapse: collapse;
}

th, td {
    padding: 12px;
    border-bottom: 1px solid #ddd;
    text-align: left;
}

th {
    background: #edf3fa;
}

.delete {
    background: #c43d49;
}

.message {
    padding: 12px;
    background: #e3f6e9;
    margin-bottom: 15px;
    border-radius: 6px;
}

.login {
    max-width: 400px;
    margin: 100px auto;
    background: white;
    padding: 30px;
    border-radius: 12px;
    box-shadow: 0 3px 15px #0002;
}

.login h1 {
    color: #183b66;
    text-align: center;
}

.login button {
    width: 100%;
}

footer {
    text-align: center;
    padding: 20px;
    color: #777;
}

@media(max-width:700px) {
    .forms, .stats {
        grid-template-columns: 1fr;
        flex-direction: column;
    }

    .container {
        width: 95%;
    }

    .table-wrap {
        overflow-x: auto;
    }
}
</style>
"""


# LOGIN PAGE
LOGIN_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>SMS.com</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
""" + STYLE + """
</head>
<body>

<div class="login">
    <h1>SMS.com</h1>
    <p style="text-align:center">Admin Login Portal</p>
</div>

</body>
</html>
""

<div class="login">
<h1>School Management</h1>
<p style="text-align:center">Admin Login Portal</p>

{% with messages = get_flashed_messages() %}
{% for message in messages %}
<div class="message">{{ message }}</div>
{% endfor %}
{% endwith %}

<form method="POST">
<label>Username</label>
<input name="username" placeholder="Enter username" required>

<label>Password</label>
<input type="password" name="password"
placeholder="Enter password" required>

<button type="submit">Login</button>
</form>
</div>

</body>
</html>
"""


# DASHBOARD PAGE
DASHBOARD_HTML = """
<!DOCTYPE html>
<html>
<head>
<title>School Management System</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
""" + STYLE + """
</head>
<body>

<header>
<a class="logout" href="/logout">Logout</a>
<h1>School Management System</h1>
<p>Welcome, {{ username }}</p>
</header>
<aside class="left-sidebar">
  <div class="sidebar-title">Dashboard</div>
  <input
    type="text"
    id="sidebarSearch"
    class="sidebar-search"
    placeholder="Search student..."
    onkeyup="filterDashboard()"
  />
  <a href="#stats" class="sidebar-link active">Overview</a>
  <a href="#forms" class="sidebar-link">Add Student</a>
  <a href="#records" class="sidebar-link">Student Records</a>
  <a href="/logout" class="sidebar-link">Logout</a>
</aside>
<div class="content-area">
<div class="container">

{% with messages = get_flashed_messages() %}
{% for message in messages %}
<div class="message">{{ message }}</div>
{% endfor %}
{% endwith %}

<div class="stats">
<div class="card">
<h3>Total Students</h3>
<h2>{{ student_count }}</h2>
</div>

<div class="card">
<h3>Total Teachers</h3>
<h2>{{ teacher_count }}</h2>
</div>
</div>

<div class="forms">

<div class="card">
<h2>Add Student</h2>
<form action="/add_student" method="POST">

<label>Roll Number</label>
<input name="roll_no" required>

<label>Student Name</label>
<input name="name" required>

<label>Father Name</label>
<input name="father">

<label>Class</label>
<input name="class_name" required>

<label>Phone</label>
<input name="phone">


<button type="submit">Save Student</button>
</form>
</div>

<div class="card">
<h2>Add Teacher</h2>
<form action="/add_teacher" method="POST">

<label>Teacher Name</label>
<input name="name" required>

<label>Subject</label>
<input name="subject" required>

<label>Phone</label>
<input name="phone">

<button type="submit">Save Teacher</button>
</form>
</div>
</div>

<div class="card">
<h2>Student Records</h2>
<div class="table-wrap">
<table>
<tr>
<th>ID</th>
<th>Roll No</th>
<th>Name</th>
<th>Father</th>
<th>Class</th>
<th>Phone</th>
<th>Action</th>
</tr>

{% for s in students %}
<tr>
<td>{{ s.id }}</td>
<td>{{ s.roll_no }}</td>
<td>{{ s.name }}</td>
<td>{{ s.father }}</td>
<td>{{ s.class_name }}</td>
<td>{{ s.phone }}</td>
<td>
<form action="/delete_student/{{ s.id }}" method="POST">
<button class="delete">Delete</button>
</form>
</td>
</tr>
{% endfor %}
</table>
</div>
</div>

<div class="card">
<h2>Teacher Records</h2>
<div class="table-wrap">
<table>
<tr>
<th>ID</th>
<th>Name</th>
<th>Subject</th>
<th>Phone</th>
<th>Action</th>
</tr>

{% for t in teachers %}
<tr>
<td>{{ t.id }}</td>
<td>{{ t.name }}</td>
<td>{{ t.subject }}</td>
<td>{{ t.phone }}</td>
<td>
<form action="/delete_teacher/{{ t.id }}" method="POST">
<button class="delete">Delete</button>
</form>
</td>
</tr>
{% endfor %}
</table>
</div>
</div>

</div>

<footer>School Management System | Python + SQLite</footer>
</body>
</html>
</div>
<script>
  function filterDashboard() {
    const q = document.getElementById("sidebarSearch").value.toLowerCase().trim();
    document.querySelectorAll("table tbody tr").forEach((row) => {
      row.style.display = row.innerText.toLowerCase().includes(q) ? "" : "none";
    });
  }
</script>
"""


# LOGIN ROUTE
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]

        with connect() as db:
            user = db.execute(
                "SELECT * FROM users WHERE username=?",
                (username,)
            ).fetchone()

        if user and check_password_hash(user["password"], password):
            session.clear()
            session["user"] = username
            return redirect("/")

        flash("Invalid username or password!")

    return render_template_string(LOGIN_HTML)


# LOGOUT
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


# DASHBOARD
# =================================
# SMS.COM DASHBOARD + EDIT SYSTEM
# =================================

DASHBOARD_HTML = """
<!DOCTYPE html>
<html>
<head>
<title>SMS.com Dashboard</title>
<style>
body {
    font-family: Arial;
    background: #eef2f7;
    margin: 0;
}
header {
    background: #142b55;
    color: white;
    padding: 25px;
    text-align: center;
}
.container {
    padding: 25px;
}
* { box-sizing: border-box; }
body { margin: 0; overflow-x: hidden; }
.sidebar { width: 220px; position: fixed; top: 0; left: 0; height: 100vh; }
.main-content, .content, .container {
  max-width: 700px;
  margin-left: 220px;
  padding: 12px;
  font-size: 12px;
}
.cards {
    display: flex;
    gap: 20px;
    flex-wrap: wrap;
}
.card {
    background: white;
    padding: 25px;
    border-radius: 12px;
    flex: 1;
    min-width: 180px;
    text-align: center;
    box-shadow: 0 2px 8px #ccc;
}
h2 { color: #173b70; }
table {
    width: 100%;
    background: white;
    border-collapse: collapse;
    margin-bottom: 30px;
}
th, td {
    padding: 12px;
    border: 1px solid #ddd;
    text-align: center;
}
th {
    background: #173b70;
    color: white;
}
button, .edit {
    background: #079fc0;
    color: white;
    padding: 9px 16px;
    border: none;
    border-radius: 5px;
    text-decoration: none;
    cursor: pointer;
}
.left-sidebar {
  width: 240px;
  background: #0b0c2a;
  color: #ffffff;
  padding: 20px 14px;
  position: fixed;
  top: 0;
  left: 0;
  bottom: 0;
  display: flex;
  flex-direction: column;
  gap: 8px;
  z-index: 100;
}
.sidebar-title { font-size: 18px; font-weight: bold; padding: 8px 10px 16px; border-bottom: 1px solid rgba(255,255,255,0.15); margin-bottom: 6px; }
.sidebar-search { width: 100%; padding: 10px 12px; border-radius: 8px; border: none; margin-bottom: 8px; box-sizing: border-box; }
.sidebar-link { color: #e2e8f0; text-decoration: none; padding: 10px 12px; border-radius: 8px; }
.sidebar-link:hover, .sidebar-link.active { background: #1d4ed8; color: #fff; }
.content-area { margin-left: 240px; width: calc(100% - 240px); }
</style>
</head>

<body>
<header>
<h1>SMS.com</h1>
<p>School Management System</p>
<h3>Welcome, Admin</h3>
</header>
<aside class="left-sidebar">
  <div class="sidebar-title">Dashboard</div>
  <input type="text" id="sidebarSearch" class="sidebar-search" placeholder="Search student..." onkeyup="filterDashboard()" />
  <a href="#cards" class="sidebar-link active">Overview</a>
  <a href="#add-student" class="sidebar-link">Add Student</a>
  <a href="#records" class="sidebar-link">Student Records</a>
  <a href="/logout" class="sidebar-link">Logout</a>
</aside>
<div class="content-area">
<div class="container">

<div class="cards">
<div class="card">
<h2>Total Students</h2>
<h1>{{ students|length }}</h1>
</div>
</div>
<script>
  function filterDashboard() {
    const q = document.getElementById("sidebarSearch").value.toLowerCase().trim();
    document.querySelectorAll("table tbody tr").forEach((row) => {
      row.style.display = row.innerText.toLowerCase().includes(q) ? "" : "none";
    });
  }
</script>
<div class="card">
<h2>Total Teachers</h2>
<h1>{{ teachers|length }}</h1>
</div>
</div>
<form action="/add_student" method="POST">
  <input type="text" name="roll_no" placeholder="Roll No" required>
  <input type="text" name="name" placeholder="Name" required>
  <input type="text" name="father" placeholder="Father" required>
  <input type="text" name="class_name" placeholder="Class" required>
  <input type="text" name="phone" placeholder="Phone" required>
  <input type="number" name="total_fee" placeholder="Total Fee" step="any" min="0">
  <input type="number" name="paid_fee" placeholder="Paid Fee" step="any" min="0">
  <button type="submit">Add Student</button>

</form>
<h2>Student Records</h2>
<table>
<tr>
<th>Roll No</th>
<th>Name</th>
<th>Father</th>
<th>Class</th>
<th>Total Fee</th>
<th>Paid Fee</th>
<th>Remaining Fee</th>
<th>Phone</th>
<th>Edit</th>
</tr>

{% for s in students %}
<tr>
<td>{{ s['roll_no'] }}</td>
<td>{{ s['name'] }}</td>
<td>{{ s['father'] }}</td>
<td>{{ s['class_name'] }}</td>
<td>{{ s['total_fee'] }}</td>
<td>{{ s['paid_fee'] }}</td>
<td>{{ s['remaining_fee'] }}</td>
<td>{{ s['phone'] }}</td>
<td><a class="edit" href="/edit_student/{{ s['id'] }}">Edit</a></td>
</tr>
{% endfor %}
</table>
<form action="/add_teacher" method="POST">
  <input type="text" name="name" placeholder="Teacher Name" required>
  <input type="text" name="subject" placeholder="Subject" required>
  <input type="text" name="phone" placeholder="Phone" required>
  <button type="submit">Add Teacher</button>
</form>
<h2>Teacher Records</h2>
<table>
<tr>
<th>Name</th>
<th>Subject</th>
<th>Phone</th>
<th>Edit</th>
</tr>

{% for t in teachers %}
<tr>
<td>{{ t['name'] }}</td>
<td>{{ t['subject'] }}</td>
<td>{{ t['phone'] }}</td>
<td><a class="edit" href="/edit_teacher/{{ t['id'] }}">Edit</a></td>
</tr>
{% endfor %}
</table>

</div>
</div>
<script>
  function filterDashboard() {
    const q = document.getElementById("sidebarSearch").value.toLowerCase().trim();
    document.querySelectorAll("table tbody tr").forEach((row) => {
      row.style.display = row.innerText.toLowerCase().includes(q) ? "" : "none";
    });
  }
</script>
</body>
</html>
"""

EDIT_HTML = """
<!DOCTYPE html>
<html>
<head>
<title>Edit Record - SMS.com</title>
<style>
body {
    font-family: Arial;
    background: #eef2f7;
    padding: 30px;
}
form {
    background: white;
    max-width: 450px;
    margin: auto;
    padding: 25px;
    border-radius: 12px;
}
input {
    width: 95%;
    padding: 12px;
    margin: 9px 0;
    border: 1px solid #ccc;
    border-radius: 5px;
}
button {
    background: #079fc0;
    color: white;
    padding: 12px;
    border: none;
    width: 100%;
    cursor: pointer;
}
</style>
</head>
<body>
<form method="POST">
<h2>Edit {{ title }}</h2>

{% for field in fields %}
<label>{{ field }}</label>
<input name="{{ field }}"
value="{{ record[field] or '' }}" required>
{% endfor %}

<button type="submit">Update & Save</button>
<p><a href="/">Back to Dashboard</a></p>
</form>
</body>
</html>
"""

# MAIN DASHBOARD
@app.route("/")
@login_required
def dashboard():
    with connect() as db:
        students = db.execute(
            "SELECT * FROM students ORDER BY id DESC"
        ).fetchall()

        teachers = db.execute(
            "SELECT * FROM teachers ORDER BY id DESC"
        ).fetchall()

    return render_template_string(
        DASHBOARD_HTML,
        students=students,
        teachers=teachers
    )


# EDIT STUDENT
@app.route("/edit/<int:id>", methods=["GET", "POST"])
@app.route("/edit_student/<int:id>", methods=["GET", "POST"])
@login_required
def edit_student(id):
    fields = ["roll_no", "name", "father", "class_name", "phone", "total_fee", "paid_fee"]

    with connect() as db:
        record = db.execute("SELECT * FROM students WHERE id=?", (id,)).fetchone()

    if not record:
        flash("Student not found!")
        return redirect("/")

    if request.method == "POST":
        total_fee = int(request.form.get("total_fee") or 0)
        paid_fee = int(request.form.get("paid_fee") or 0)
        remaining_fee = total_fee - paid_fee

        with connect() as db:
            db.execute(
                """
                UPDATE students
                SET roll_no=?, name=?, father=?, class_name=?, phone=?,
                    total_fee=?, paid_fee=?, remaining_fee=?
                WHERE id=?
                """,
                (
                    request.form.get("roll_no"),
                    request.form.get("name"),
                    request.form.get("father"),
                    request.form.get("class_name"),
                    request.form.get("phone"),
                    total_fee,
                    paid_fee,
                    remaining_fee,
                    id,
                ),
            )

        flash("Student updated successfully!")
        return redirect("/")

    return render_template_string(
        EDIT_HTML,
        record=record,
        fields=fields,
        title="Student",
    )

# DELETE STUDENT
@app.route("/delete_student/<int:id>", methods=["POST"])
@login_required
def delete_student(id):

    with connect() as db:
        db.execute("DELETE FROM students WHERE id=?", (id,))

    flash("Student deleted!")
    return redirect("/")


# ADD TEACHER
@app.route("/add_teacher", methods=["POST"])
@login_required
def add_teacher():

    with connect() as db:
        db.execute("""
        INSERT INTO teachers(name,subject,phone)
        VALUES(?,?,?)
        """, (
            request.form["name"].strip(),
            request.form["subject"].strip(),
            request.form.get("phone", "").strip()
        ))

    flash("Teacher added successfully!")
    return redirect("/")


# DELETE TEACHER
@app.route("/delete_teacher/<int:id>", methods=["POST"])
@login_required
def delete_teacher(id):

    with connect() as db:
        db.execute("DELETE FROM teachers WHERE id=?", (id,))

    flash("Teacher deleted!")
    return redirect("/")

@app.route("/add_student", methods=["POST"])
@login_required
def add_student():
    roll_no = request.form.get("roll_no", "").strip()
    name = request.form.get("name", "").strip()
    father = request.form.get("father", "").strip()
    class_name = request.form.get("class_name", "").strip()
    phone = request.form.get("phone", "").strip()

    total_fee_raw = request.form.get("total_fee", "").strip()
    paid_fee_raw = request.form.get("paid_fee", "").strip()
    total_fee = float(total_fee_raw) if total_fee_raw else 0.0
    paid_fee = float(paid_fee_raw) if paid_fee_raw else 0.0
    remaining_fee = max(0.0, total_fee - paid_fee)

    with connect() as db:
        db.execute(
            """
            INSERT INTO students
            (roll_no, name, father, class_name, phone, total_fee, paid_fee, remaining_fee)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (roll_no, name, father, class_name, phone, total_fee, paid_fee, remaining_fee),
        )

    flash("Student added successfully!")
    return redirect("/")

# RUN SYSTEM
if __name__ == "__main__":
    setup()
    app.run(debug=True)
    
