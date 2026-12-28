
import streamlit as st
from datetime import date, time, datetime, timedelta

st.set_page_config(
    page_title="เพื่อนเตือนการบ้าน",
    page_icon="📚",
    layout="wide"
)

# ตั้งค่าหน้าเว็บ
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Prompt:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Prompt', sans-serif;
}
.stApp {
    background: #faf8ff;
}
h1, h2, h3 {
    color: #5140a8;
}
.hero {
    background: linear-gradient(120deg,#e9e1ff,#ffe6f0);
    padding: 30px;
    border-radius: 22px;
    margin-bottom: 20px;
}
.task {
    background: white;
    padding: 18px;
    border-radius: 15px;
    border: 1px solid #eee7ff;
    margin-bottom: 12px;
}
.small {
    color: #888099;
    font-size: 13px;
}
div.stButton > button {
    border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)

# เก็บข้อมูลการบ้าน
if "homework" not in st.session_state:
    st.session_state.homework = []

if "page" not in st.session_state:
    st.session_state.page = "หน้าหลัก"

tasks = st.session_state.homework

# เมนู
st.sidebar.title("🔔 เพื่อนเตือนการบ้าน")
st.sidebar.caption("HOMEWORK REMINDER")

page = st.sidebar.radio(
    "เมนูหลัก",
    ["หน้าหลัก", "เพิ่มการบ้าน", "รายการการบ้าน", "การแจ้งเตือน"]
)

st.sidebar.divider()
st.sidebar.info("จัดการการบ้านให้เสร็จตามกำหนดส่ง")

# ฟังก์ชันแสดงการบ้าน
def show_task(task, index):
    with st.container(border=True):
        col1, col2 = st.columns([4, 1])

        with col1:
            st.subheader("📚 " + task["subject"])
            st.write(task["details"])
            st.caption(
                f"กำหนดส่ง {task['due'].strftime('%d/%m/%Y')} "
                f"เวลา {task['reminder'].strftime('%H:%M')} น."
            )

            if task["done"]:
                st.success("เสร็จแล้ว")
            else:
                st.warning("ยังไม่เสร็จ")

        with col2:
            if not task["done"]:
                if st.button("✓ เสร็จแล้ว", key=f"done_{index}"):
                    task["done"] = True
                    st.rerun()
            else:
                if st.button("ยกเลิก", key=f"undo_{index}"):
                    task["done"] = False
                    st.rerun()

            if st.button("ลบ", key=f"delete_{index}"):
                st.session_state.homework.pop(index)
                st.rerun()


# =========================
# หน้าหลัก
# =========================
if page == "หน้าหลัก":

    st.markdown("""
    <div class="hero">
        <h1>สวัสดี! วันนี้มีการบ้านอะไรบ้าง? 👋</h1>
        <p>วางแผนการบ้านให้ดี แล้วทำให้เสร็จตามกำหนดส่งกันนะ</p>
    </div>
    """, unsafe_allow_html=True)

    pending = [t for t in tasks if not t["done"]]
    completed = [t for t in tasks if t["done"]]

    c1, c2 = st.columns(2)

    with c1:
        st.metric("📝 การบ้านที่ยังไม่เสร็จ", len(pending))

    with c2:
        st.metric("✅ การบ้านที่เสร็จแล้ว", len(completed))

    st.divider()
    st.subheader("📚 การบ้านที่ใกล้ถึงกำหนดส่ง")

    upcoming = sorted(
        pending,
        key=lambda x: datetime.combine(x["due"], x["reminder"])
    )[:5]

    if upcoming:
        for i, task in enumerate(upcoming):
            st.markdown(
                f"""
                <div class="task">
                <b>📖 {task['subject']}</b><br>
                {task['details']}<br>
                <span class="small">
                กำหนดส่ง {task['due'].strftime('%d/%m/%Y')}
                เวลา {task['reminder'].strftime('%H:%M')} น.
                </span>
                </div>
                """,
                unsafe_allow_html=True
            )
    else:
        st.success("ยังไม่มีการบ้านที่ต้องทำ 🎉")


# =========================
# หน้าเพิ่มการบ้าน
# =========================
elif page == "เพิ่มการบ้าน":

    st.title("📝 เพิ่มการบ้าน")
    st.write("กรอกรายละเอียดการบ้านของคุณ")

    with st.form("add_homework", clear_on_submit=True):

        subject = st.text_input(
            "ชื่อวิชา",
            placeholder="เช่น คณิตศาสตร์"
        )

        details = st.text_area(
            "รายละเอียดการบ้าน",
            placeholder="เช่น ทำแบบฝึกหัดบทที่ 2"
        )

        due = st.date_input(
            "วันกำหนดส่ง",
            value=date.today()
        )

        reminder = st.time_input(
            "เวลาแจ้งเตือน",
            value=time(20, 0)
        )

        submit = st.form_submit_button(
            "💜 บันทึกการบ้าน",
            use_container_width=True
        )

        if submit:
            if subject.strip() and details.strip():
                st.session_state.homework.append({
                    "subject": subject.strip(),
                    "details": details.strip(),
                    "due": due,
                    "reminder": reminder,
                    "done": False
                })
                st.success("เพิ่มการบ้านเรียบร้อยแล้ว!")
                st.rerun()
            else:
                st.error("กรุณากรอกชื่อวิชาและรายละเอียด")


# =========================
# หน้ารายการการบ้าน
# =========================
elif page == "รายการการบ้าน":

    st.title("📚 รายการการบ้าน")

    tab1, tab2, tab3 = st.tabs([
        "ยังไม่เสร็จ",
        "เสร็จแล้ว",
        "ทั้งหมด"
    ])

    with tab1:
        for i, task in enumerate(tasks):
            if not task["done"]:
                show_task(task, i)

        if not any(not t["done"] for t in tasks):
            st.info("ไม่มีการบ้านที่ค้างอยู่")

    with tab2:
        for i, task in enumerate(tasks):
            if task["done"]:
                show_task(task, i)

        if not any(t["done"] for t in tasks):
            st.info("ยังไม่มีการบ้านที่เสร็จแล้ว")

    with tab3:
        for i, task in enumerate(tasks):
            show_task(task, i)

        if not tasks:
            st.info("ยังไม่มีรายการการบ้าน")


# =========================
# หน้าแจ้งเตือน
# =========================
elif page == "การแจ้งเตือน":

    st.title("🔔 การแจ้งเตือน")
    st.write("การบ้านที่ใกล้ถึงกำหนดส่งภายใน 24 ชั่วโมง")

    now = datetime.now()
    limit = now + timedelta(hours=24)

    reminders = []

    for task in tasks:
        if not task["done"]:
            due_datetime = datetime.combine(
                task["due"],
                task["reminder"]
            )

            if now <= due_datetime <= limit:
                reminders.append(task)

    if reminders:
        for task in reminders:
            st.warning(
                f"🔔 {task['subject']} - {task['details']}\n\n"
                f"กำหนดส่ง {task['due'].strftime('%d/%m/%Y')} "
                f"เวลา {task['reminder'].strftime('%H:%M')} น."
            )
    else:
        st.success("ยังไม่มีการบ้านที่ใกล้ถึงกำหนดส่ง")

st.divider()
st.caption("เพื่อนเตือนการบ้าน | Homework Reminder")
