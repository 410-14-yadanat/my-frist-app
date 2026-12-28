
from flask import Flask, render_template_string, request, redirect, url_for, flash
import sqlite3
from datetime import datetime, timedelta

app = Flask(__name__)
app.secret_key = "homework-secret"
DB = "homework.db"

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as db:
        db.execute("""
        CREATE TABLE IF NOT EXISTS homework (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT NOT NULL,
            details TEXT NOT NULL,
            due_date TEXT NOT NULL,
            reminder_time TEXT NOT NULL,
            done INTEGER DEFAULT 0
        )
        """)

HTML = """
<!DOCTYPE html>
<html lang="th">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>เพื่อนเตือนการบ้าน</title>
<style>
@import url('https://fonts.googleapis.com/css2?family=Prompt:wght@400;500;600;700&display=swap');

* { box-sizing:border-box; }

body {
    margin:0;
    font-family:'Prompt',sans-serif;
    background:#f8f6ff;
    color:#30265e;
}

header {
    background:#5943b9;
    color:white;
    padding:20px;
    text-align:center;
    font-size:23px;
    font-weight:bold;
}

nav {
    background:white;
    padding:15px;
    display:flex;
    justify-content:center;
    gap:12px;
    flex-wrap:wrap;
    box-shadow:0 3px 10px #ddd;
}

nav a {
    text-decoration:none;
    color:#5943b9;
    font-size:14px;
    padding:8px 13px;
    border-radius:12px;
}

nav a:hover {
    background:#eee9ff;
}

.container {
    max-width:850px;
    margin:30px auto;
    padding:15px;
}

.welcome {
    background:linear-gradient(120deg,#e5dcff,#ffe5f0);
    padding:30px;
    border-radius:22px;
    margin-bottom:20px;
}

h1 { font-size:25px; }
h2 { font-size:21px; }

.card {
    background:white;
    padding:20px;
    border-radius:18px;
    margin:15px 0;
    box-shadow:0 3px 12px #ddd;
}

input, textarea {
    width:100%;
    padding:12px;
    margin:8px 0 16px;
    border:1px solid #d8d0f2;
    border-radius:10px;
    font-family:inherit;
}

button, .btn {
    background:#6049c4;
    color:white;
    padding:11px 18px;
    border:none;
    border-radius:12px;
    cursor:pointer;
    text-decoration:none;
    font-family:inherit;
    display:inline-block;
}

button:hover, .btn:hover {
    background:#443298;
}

.delete {
    background:#ed7198;
}

.done {
    color:#24976b;
}

.pending {
    color:#db6090;
}

.task {
    display:flex;
    justify-content:space-between;
    align-items:center;
    gap:10px;
    flex-wrap:wrap;
}

.small {
    color:#89839f;
    font-size:13px;
}

footer {
    text-align:center;
    color:#aaa;
    padding:25px;
    font-size:13px;
}

@media(max-width:600px) {
    .welcome { padding:20px; }
    h1 { font-size:21px; }
}
</style>
</head>

<body>

<header>🔔 เพื่อนเตือนการบ้าน</header>

<nav>
<a href="/">หน้าหลัก</a>
<a href="/add">เพิ่มการบ้าน</a>
<a href="/tasks">รายการการบ้าน</a>
<a href="/notifications">การแจ้งเตือน</a>
</nav>

<div class="container">

{% with messages = get_flashed_messages() %}
{% for message in messages %}
<div class="card">{{ message }}</div>
{% endfor %}
{% endwith %}

{% if page == 'home' %}

<div class="welcome">
<h1>สวัสดีครับ! วันนี้มีการบ้านอะไรบ้าง?</h1>
<p>อย่าลืมทำการบ้านกันนะ 👍</p>
<a class="btn" href="/add">＋ เพิ่มการบ้าน</a>
</div>

<div class="card">
<h2>📚 การบ้านที่ใกล้ถึงกำหนดส่ง</h2>
{% if tasks %}
{% for t in tasks %}
<div class="task">
<div>
<strong>{{ t.subject }}</strong>
<p>{{ t.details }}</p>
<span class="small">กำหนดส่ง {{ t.due_date }} เวลา {{ t.reminder_time }} น.</span>
</div>
<span class="pending">ยังไม่เสร็จ</span>
</div>
<hr>
{% endfor %}
{% else %}
<p>ยังไม่มีการบ้าน</p>
{% endif %}
</div>

{% elif page == 'add' %}

<div class="card">
<h1>📝 เพิ่มการบ้าน</h1>
<form method="POST">
<label>ชื่อวิชา</label>
<input name="subject" placeholder="เช่น คณิตศาสตร์" required>

<label>รายละเอียดการบ้าน</label>
<textarea name="details" placeholder="เช่น ทำแบบฝึกหัดบทที่ 2" required></textarea>

<label>วันกำหนดส่ง</label>
<input type="date" name="due_date" required>

<label>เวลาแจ้งเตือน</label>
<input type="time" name="reminder_time" value="20:00" required>

<button type="submit">บันทึกข้อมูล</button>
</form>
</div>

{% elif page == 'tasks' %}

<h1>📚 รายการการบ้าน</h1>

<div class="card">
{% if tasks %}
{% for t in tasks %}
<div class="task">
<div>
<strong>{{ t.subject }}</strong>
<p>{{ t.details }}</p>
<span class="small">วันส่ง {{ t.due_date }} เวลา {{ t.reminder_time }}</span>
<p class="{{ 'done' if t.done else 'pending' }}">
{{ 'เสร็จแล้ว' if t.done else 'ยังไม่เสร็จ' }}
</p>
</div>

<div>
<form method="POST" action="/complete/{{ t.id }}">
<button type="submit">{{ 'ยกเลิกเสร็จ' if t.done else '✓ เสร็จแล้ว' }}</button>
</form>

<form method="POST" action="/delete/{{ t.id }}">
<button class="delete" type="submit">ลบ</button>
</form>
</div>
</div>
<hr>
{% endfor %}
{% else %}
<p>ไม่มีรายการการบ้าน</p>
{% endif %}
</div>

{% elif page == 'notifications' %}

<div class="card">
<h1>🔔 การแจ้งเตือน</h1>
<p>การบ้านที่ใกล้ถึงกำหนดส่งภายใน 24 ชั่วโมง</p>

{% if tasks %}
{% for t in tasks %}
<div class="card">
<h3>🔔 ถึงเวลาทำการบ้านแล้ว!</h3>
<strong>{{ t.subject }}</strong>
<p>{{ t.details }}</p>
<p>กำหนดส่ง {{ t.due_date }} เวลา {{ t.reminder_time }} น.</p>
</div>
{% endfor %}
{% else %}
<p>ยังไม่มีการบ้านที่ใกล้ถึงกำหนดส่ง</p>
{% endif %}
</div>

{% endif %}

</div>

<footer>เพื่อนเตือนการบ้าน | Homework Reminder</footer>

</body>
</html>
"""

@app.route("/")
def home():
    with get_db() as db:
        tasks = db.execute(
            "SELECT * FROM homework WHERE done=0 ORDER BY due_date"
        ).fetchall()
    return render_template_string(HTML, page="home", tasks=tasks)

@app.route("/add", methods=["GET", "POST"])
def add():
    if request.method == "POST":
        subject = request.form["subject"]
        details = request.form["details"]
        due_date = request.form["due_date"]
        reminder_time = request.form["reminder_time"]

        with get_db() as db:
            db.execute("""
            INSERT INTO homework
            (subject, details, due_date, reminder_time)
            VALUES (?, ?, ?, ?)
            """, (subject, details, due_date, reminder_time))

        flash("เพิ่มการบ้านเรียบร้อยแล้ว!")
        return redirect(url_for("tasks"))

    return render_template_string(HTML, page="add")

@app.route("/tasks")
def tasks():
    with get_db() as db:
        tasks = db.execute(
            "SELECT * FROM homework ORDER BY due_date"
        ).fetchall()
    return render_template_string(HTML, page="tasks", tasks=tasks)

@app.route("/complete/<int:id>", methods=["POST"])
def complete(id):
    with get_db() as db:
        db.execute(
            "UPDATE homework SET done=1-done WHERE id=?", (id,)
        )
    return redirect(url_for("tasks"))

@app.route("/delete/<int:id>", methods=["POST"])
def delete(id):
    with get_db() as db:
        db.execute("DELETE FROM homework WHERE id=?", (id,))
    return redirect(url_for("tasks"))

@app.route("/notifications")
def notifications():
    now = datetime.now()
    limit = now + timedelta(hours=24)

    with get_db() as db:
        all_tasks = db.execute(
            "SELECT * FROM homework WHERE done=0"
        ).fetchall()

    tasks = []
    for t in all_tasks:
        due = datetime.strptime(
            t["due_date"] + " " + t["reminder_time"],
            "%Y-%m-%d %H:%M"
        )
        if now <= due <= limit:
            tasks.append(t)

    return render_template_string(
        HTML, page="notifications", tasks=tasks
    )

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
