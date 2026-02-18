"""
╔══════════════════════════════════════════════════════════════════════╗
║          MedPulse — Patient Appointment Management System          ║
║          Built for Doctors, Clinics & Receptionists                ║
║          HIPAA-Friendly • Local-Only • Zero Cloud Storage          ║
╚══════════════════════════════════════════════════════════════════════╝
"""

import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta, date, time
import json
import io
import csv
import hashlib
import random
import string
from fpdf import FPDF
from streamlit_option_menu import option_menu

# ─────────────────────────── PAGE CONFIG ───────────────────────────
st.set_page_config(
    page_title="MedPulse • Clinic Manager",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────── CUSTOM CSS ────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    /* ── Global ── */
    .stApp {
        font-family: 'Inter', sans-serif;
    }
    .block-container { padding-top: 1rem; }

    /* ── Hero Banner ── */
    .hero-banner {
        background: linear-gradient(135deg, #0f4c75 0%, #1b262c 50%, #0f4c75 100%);
        border-radius: 18px;
        padding: 28px 36px;
        margin-bottom: 24px;
        display: flex;
        align-items: center;
        gap: 22px;
        box-shadow: 0 8px 32px rgba(15,76,117,0.25);
        animation: slideDown 0.5s ease-out;
    }
    @keyframes slideDown {
        from {transform: translateY(-20px); opacity: 0;}
        to {transform: translateY(0); opacity: 1;}
    }
    .hero-banner h1 {
        color: #bbe1fa;
        font-size: 2rem;
        font-weight: 800;
        margin: 0;
        letter-spacing: -0.5px;
    }
    .hero-banner p {
        color: #ddd;
        margin: 4px 0 0 0;
        font-size: 0.95rem;
        font-weight: 300;
    }
    .hero-icon {
        font-size: 3rem;
        filter: drop-shadow(0 2px 8px rgba(0,0,0,0.3));
    }

    /* ── Stat Cards ── */
    .stat-card {
        background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%);
        border-radius: 16px;
        padding: 22px 20px;
        box-shadow: 0 4px 16px rgba(0,0,0,0.06);
        border-left: 5px solid;
        transition: transform 0.2s, box-shadow 0.2s;
        position: relative;
        overflow: hidden;
    }
    .stat-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 24px rgba(0,0,0,0.12);
    }
    .stat-card .stat-icon {
        font-size: 2.2rem;
        position: absolute;
        right: 16px;
        top: 16px;
        opacity: 0.15;
    }
    .stat-card .stat-value {
        font-size: 2rem;
        font-weight: 800;
        margin: 0;
        line-height: 1;
    }
    .stat-card .stat-label {
        font-size: 0.8rem;
        text-transform: uppercase;
        letter-spacing: 1px;
        color: #666;
        margin-top: 6px;
        font-weight: 600;
    }

    /* ── Appointment Chip ── */
    .appt-chip {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 4px 14px;
        border-radius: 20px;
        font-size: 0.78rem;
        font-weight: 600;
        letter-spacing: 0.3px;
    }
    .chip-scheduled { background: #e3f2fd; color: #1565c0; }
    .chip-completed { background: #e8f5e9; color: #2e7d32; }
    .chip-cancelled { background: #fff3e0; color: #e65100; }
    .chip-noshow    { background: #fce4ec; color: #c62828; }

    /* ── Type Badges ── */
    .type-checkup    { background: #e8f5e9; color: #1b5e20; padding: 3px 12px; border-radius: 12px; font-size: 0.75rem; font-weight: 600; }
    .type-followup   { background: #e3f2fd; color: #0d47a1; padding: 3px 12px; border-radius: 12px; font-size: 0.75rem; font-weight: 600; }
    .type-emergency  { background: #fce4ec; color: #b71c1c; padding: 3px 12px; border-radius: 12px; font-size: 0.75rem; font-weight: 600; animation: pulse 1.5s infinite; }
    .type-consultation { background: #f3e5f5; color: #4a148c; padding: 3px 12px; border-radius: 12px; font-size: 0.75rem; font-weight: 600; }
    .type-procedure  { background: #fff8e1; color: #f57f17; padding: 3px 12px; border-radius: 12px; font-size: 0.75rem; font-weight: 600; }

    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.6; }
    }

    /* ── Calendar Grid ── */
    .cal-grid {
        display: grid;
        grid-template-columns: repeat(7, 1fr);
        gap: 4px;
    }
    .cal-header {
        text-align: center;
        font-weight: 700;
        font-size: 0.75rem;
        color: #0f4c75;
        padding: 8px 0;
        text-transform: uppercase;
    }
    .cal-day {
        min-height: 80px;
        border: 1px solid #e0e0e0;
        border-radius: 8px;
        padding: 4px 6px;
        font-size: 0.75rem;
        background: #fff;
        transition: background 0.2s;
        cursor: default;
    }
    .cal-day:hover { background: #f5f5f5; }
    .cal-day.today {
        border: 2px solid #0f4c75;
        background: #e3f2fd;
    }
    .cal-day .day-num {
        font-weight: 700;
        font-size: 0.85rem;
        color: #333;
    }
    .cal-dot {
        width: 8px; height: 8px;
        border-radius: 50%;
        display: inline-block;
        margin: 1px;
    }

    /* ── Info Card ── */
    .info-card {
        background: #f0f7ff;
        border: 1px solid #bbdefb;
        border-radius: 12px;
        padding: 16px 20px;
        margin: 10px 0;
    }

    /* ── Sidebar ── */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f4c75 0%, #1b262c 100%);
    }
    section[data-testid="stSidebar"] .stMarkdown p,
    section[data-testid="stSidebar"] .stMarkdown h1,
    section[data-testid="stSidebar"] .stMarkdown h2,
    section[data-testid="stSidebar"] .stMarkdown h3 {
        color: #bbe1fa !important;
    }

    /* ── Slip Print ── */
    .slip-container {
        border: 2px solid #0f4c75;
        border-radius: 12px;
        padding: 24px;
        background: white;
        max-width: 500px;
        margin: 0 auto;
    }
    .slip-header {
        text-align: center;
        border-bottom: 2px dashed #ccc;
        padding-bottom: 12px;
        margin-bottom: 12px;
    }
    .slip-row {
        display: flex;
        justify-content: space-between;
        padding: 6px 0;
        border-bottom: 1px dotted #eee;
    }
    .slip-label { font-weight: 600; color: #555; }
    .slip-value { font-weight: 700; color: #1b262c; }

    /* ── Timeline ── */
    .timeline-item {
        border-left: 3px solid #0f4c75;
        padding: 12px 20px;
        margin-left: 20px;
        position: relative;
        margin-bottom: 8px;
        background: #fafafa;
        border-radius: 0 10px 10px 0;
    }
    .timeline-item::before {
        content: '';
        width: 12px; height: 12px;
        background: #0f4c75;
        border-radius: 50%;
        position: absolute;
        left: -8px;
        top: 16px;
    }

    /* ── Hide Streamlit Defaults ── */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    /* ── Scrollbar ── */
    ::-webkit-scrollbar { width: 6px; }
    ::-webkit-scrollbar-track { background: #f1f1f1; }
    ::-webkit-scrollbar-thumb { background: #0f4c75; border-radius: 10px; }
</style>
""", unsafe_allow_html=True)


# ══════════════════════════ DATABASE LAYER ══════════════════════════
def get_db():
    conn = sqlite3.connect("medpulse_clinic.db", check_same_thread=False)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db():
    conn = get_db()
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS doctors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            specialization TEXT,
            phone TEXT,
            email TEXT,
            working_days TEXT DEFAULT '["Monday","Tuesday","Wednesday","Thursday","Friday"]',
            start_time TEXT DEFAULT '09:00',
            end_time TEXT DEFAULT '17:00',
            break_start TEXT DEFAULT '13:00',
            break_end TEXT DEFAULT '14:00',
            slot_duration INTEGER DEFAULT 30,
            holidays TEXT DEFAULT '[]',
            is_active INTEGER DEFAULT 1,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            medical_id TEXT UNIQUE NOT NULL,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            age INTEGER,
            gender TEXT,
            phone TEXT,
            email TEXT,
            address TEXT,
            blood_type TEXT,
            allergies TEXT,
            emergency_contact TEXT,
            emergency_phone TEXT,
            notes TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER NOT NULL,
            doctor_id INTEGER NOT NULL,
            appointment_date TEXT NOT NULL,
            start_time TEXT NOT NULL,
            end_time TEXT NOT NULL,
            appointment_type TEXT DEFAULT 'Checkup',
            status TEXT DEFAULT 'Scheduled',
            reason TEXT,
            diagnosis TEXT,
            prescription TEXT,
            notes TEXT,
            is_emergency INTEGER DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT,
            FOREIGN KEY(patient_id) REFERENCES patients(id),
            FOREIGN KEY(doctor_id) REFERENCES doctors(id)
        )
    """)

    # Seed demo doctors if empty
    c.execute("SELECT COUNT(*) FROM doctors")
    if c.fetchone()[0] == 0:
        demo_doctors = [
            ("Dr. Sarah Ahmed", "General Physician", "+92-300-1234567", "sarah@clinic.com",
             '["Monday","Tuesday","Wednesday","Thursday","Friday"]', "09:00", "17:00", "13:00", "14:00", 30),
            ("Dr. Usman Khan", "Cardiologist", "+92-301-7654321", "usman@clinic.com",
             '["Monday","Wednesday","Friday"]', "10:00", "16:00", "13:00", "13:30", 30),
            ("Dr. Fatima Noor", "Pediatrician", "+92-321-9876543", "fatima@clinic.com",
             '["Monday","Tuesday","Thursday","Saturday"]', "09:00", "15:00", "12:00", "12:30", 30),
        ]
        c.executemany("""INSERT INTO doctors (name, specialization, phone, email,
                        working_days, start_time, end_time, break_start, break_end, slot_duration)
                        VALUES (?,?,?,?,?,?,?,?,?,?)""", demo_doctors)

    conn.commit()
    conn.close()


def generate_medical_id():
    """Generate a unique MED-XXXXXX ID."""
    prefix = "MED"
    numbers = ''.join(random.choices(string.digits, k=6))
    return f"{prefix}-{numbers}"


# ── Query Helpers ──
def run_query(query, params=(), fetch=True):
    conn = get_db()
    c = conn.cursor()
    c.execute(query, params)
    if fetch:
        cols = [d[0] for d in c.description] if c.description else []
        rows = c.fetchall()
        conn.close()
        return cols, rows
    conn.commit()
    conn.close()
    return None, None


def run_insert(query, params=()):
    conn = get_db()
    c = conn.cursor()
    c.execute(query, params)
    last_id = c.lastrowid
    conn.commit()
    conn.close()
    return last_id


def fetch_df(query, params=()):
    cols, rows = run_query(query, params)
    if cols and rows:
        return pd.DataFrame(rows, columns=cols)
    return pd.DataFrame()


# ══════════════════════════ INIT ══════════════════════════
init_db()


# ══════════════════════════ SIDEBAR NAV ══════════════════════════
with st.sidebar:
    st.markdown("""
    <div style="text-align:center; padding: 20px 0 10px 0;">
        <span style="font-size: 3rem;">🏥</span>
        <h2 style="margin:4px 0 0 0; font-weight:800; letter-spacing:-0.5px;">MedPulse</h2>
        <p style="font-size:0.8rem; opacity:0.7; margin-top:2px;">Clinic Management System</p>
    </div>
    """, unsafe_allow_html=True)

    nav = option_menu(
        menu_title=None,
        options=[
            "Dashboard",
            "Appointments",
            "Calendar",
            "Patients",
            "Doctors",
            "Reminders",
            "Reports",
        ],
        icons=[
            "speedometer2",
            "calendar-plus",
            "calendar3",
            "people",
            "person-badge",
            "bell",
            "file-earmark-bar-graph",
        ],
        default_index=0,
        styles={
            "container": {"background-color": "transparent"},
            "icon": {"color": "#bbe1fa", "font-size": "1rem"},
            "nav-link": {
                "color": "#ccc",
                "font-size": "0.9rem",
                "font-weight": "500",
                "border-radius": "10px",
                "margin": "2px 0",
                "--hover-color": "rgba(255,255,255,0.08)",
            },
            "nav-link-selected": {
                "background": "linear-gradient(90deg, #0f4c75 0%, #3282b8 100%)",
                "color": "#fff",
                "font-weight": "700",
            },
        },
    )

    st.markdown("---")
    st.markdown("""
    <div style="text-align:center; padding:8px; opacity:0.5; font-size:0.7rem;">
        🔒 HIPAA-Friendly · Local Only<br>
        v2.0 © 2026 MedPulse
    </div>
    """, unsafe_allow_html=True)


# ══════════════════════════ HELPER FUNCTIONS ══════════════════════════

def get_type_badge(atype):
    cls = atype.lower().replace("-", "").replace(" ", "")
    mapping = {
        "checkup": "type-checkup",
        "followup": "type-followup",
        "follow-up": "type-followup",
        "emergency": "type-emergency",
        "consultation": "type-consultation",
        "procedure": "type-procedure",
    }
    css = mapping.get(cls, "type-checkup")
    icon_map = {"checkup": "🩺", "followup": "🔄", "follow-up": "🔄",
                "emergency": "🚨", "consultation": "💬", "procedure": "🔬"}
    icon = icon_map.get(cls, "📋")
    return f'<span class="{css}">{icon} {atype}</span>'


def get_status_chip(status):
    s = status.lower().replace("-", "").replace(" ", "")
    mapping = {"scheduled": "chip-scheduled", "completed": "chip-completed",
               "cancelled": "chip-cancelled", "noshow": "chip-noshow"}
    css = mapping.get(s, "chip-scheduled")
    icon_map = {"scheduled": "🕐", "completed": "✅", "cancelled": "❌", "noshow": "👻"}
    icon = icon_map.get(s, "📋")
    return f'<span class="appt-chip {css}">{icon} {status}</span>'


def get_available_slots(doctor_id, appt_date):
    """Calculate available time slots for a doctor on a given date."""
    cols, rows = run_query("SELECT * FROM doctors WHERE id=?", (doctor_id,))
    if not rows:
        return []
    doc = dict(zip(cols, rows[0]))
    working_days = json.loads(doc["working_days"])
    day_name = appt_date.strftime("%A")
    if day_name not in working_days:
        return []

    holidays = json.loads(doc["holidays"]) if doc["holidays"] else []
    if appt_date.isoformat() in holidays:
        return []

    start = datetime.strptime(doc["start_time"], "%H:%M")
    end = datetime.strptime(doc["end_time"], "%H:%M")
    brk_s = datetime.strptime(doc["break_start"], "%H:%M")
    brk_e = datetime.strptime(doc["break_end"], "%H:%M")
    duration = doc["slot_duration"]

    # Get existing bookings for that date
    _, booked = run_query(
        "SELECT start_time FROM appointments WHERE doctor_id=? AND appointment_date=? AND status IN ('Scheduled','Completed')",
        (doctor_id, appt_date.isoformat()))
    booked_times = {r[0] for r in booked} if booked else set()

    slots = []
    current = start
    while current + timedelta(minutes=duration) <= end:
        slot_end = current + timedelta(minutes=duration)
        # Skip break
        if not (current < brk_e and slot_end > brk_s):
            tstr = current.strftime("%H:%M")
            if tstr not in booked_times:
                slots.append(tstr)
        current += timedelta(minutes=duration)
    return slots


def make_appointment_slip_html(appt, patient, doctor):
    """Generate an HTML appointment slip."""
    emergency_flag = "🚨 <b style='color:red;'>EMERGENCY</b>" if appt.get("is_emergency") else ""
    return f"""
    <div class="slip-container">
        <div class="slip-header">
            <span style="font-size:2rem;">🏥</span>
            <h3 style="margin:4px 0; color:#0f4c75;">MedPulse Clinic</h3>
            <p style="margin:0; font-size:0.8rem; color:#888;">123 Medical Center Road · +92-XXX-XXXXXXX</p>
        </div>
        <h4 style="text-align:center; margin:10px 0; color:#0f4c75;">APPOINTMENT SLIP {emergency_flag}</h4>
        <div class="slip-row"><span class="slip-label">Slip #</span><span class="slip-value">APT-{appt.get('id','')}</span></div>
        <div class="slip-row"><span class="slip-label">Patient</span><span class="slip-value">{patient.get('first_name','')} {patient.get('last_name','')}</span></div>
        <div class="slip-row"><span class="slip-label">Medical ID</span><span class="slip-value">{patient.get('medical_id','')}</span></div>
        <div class="slip-row"><span class="slip-label">Doctor</span><span class="slip-value">{doctor.get('name','')}</span></div>
        <div class="slip-row"><span class="slip-label">Specialization</span><span class="slip-value">{doctor.get('specialization','')}</span></div>
        <div class="slip-row"><span class="slip-label">Date</span><span class="slip-value">{appt.get('appointment_date','')}</span></div>
        <div class="slip-row"><span class="slip-label">Time</span><span class="slip-value">{appt.get('start_time','')} - {appt.get('end_time','')}</span></div>
        <div class="slip-row"><span class="slip-label">Type</span><span class="slip-value">{appt.get('appointment_type','')}</span></div>
        <div class="slip-row"><span class="slip-label">Reason</span><span class="slip-value">{appt.get('reason','N/A')}</span></div>
        <hr style="border:1px dashed #ccc; margin:12px 0;">
        <p style="text-align:center; font-size:0.75rem; color:#888;">Please arrive 15 minutes before your appointment.<br>
        Bring your ID, insurance card, and any previous reports.<br><br>
        <i>Generated on {datetime.now().strftime('%Y-%m-%d %H:%M')}</i></p>
    </div>
    """


def generate_pdf_report(title, dataframe):
    """Generate a PDF from a dataframe."""
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    # Header
    pdf.set_font("Helvetica", "B", 18)
    pdf.set_text_color(15, 76, 117)
    pdf.cell(0, 12, "MedPulse Clinic", ln=True, align="C")
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 6, f"Report: {title}", ln=True, align="C")
    pdf.cell(0, 6, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", ln=True, align="C")
    pdf.ln(8)

    if dataframe.empty:
        pdf.set_font("Helvetica", "", 12)
        pdf.cell(0, 10, "No data available.", ln=True, align="C")
    else:
        # Table header
        pdf.set_font("Helvetica", "B", 8)
        pdf.set_fill_color(15, 76, 117)
        pdf.set_text_color(255, 255, 255)
        col_width = (pdf.w - 20) / len(dataframe.columns)
        for col in dataframe.columns:
            pdf.cell(col_width, 8, str(col)[:18], border=1, fill=True, align="C")
        pdf.ln()

        # Table rows
        pdf.set_font("Helvetica", "", 7)
        pdf.set_text_color(0, 0, 0)
        for _, row in dataframe.head(100).iterrows():
            for val in row:
                pdf.cell(col_width, 7, str(val)[:22], border=1, align="C")
            pdf.ln()

    return bytes(pdf.output())


# ══════════════════════════ PAGE: DASHBOARD ══════════════════════════
if nav == "Dashboard":
    # Hero
    st.markdown("""
    <div class="hero-banner">
        <span class="hero-icon">🏥</span>
        <div>
            <h1>MedPulse Dashboard</h1>
            <p>Real-time clinic overview · {today}</p>
        </div>
    </div>
    """.format(today=date.today().strftime("%A, %B %d, %Y")), unsafe_allow_html=True)

    today_str = date.today().isoformat()

    # Fetch stats
    _, total_patients = run_query("SELECT COUNT(*) FROM patients")
    _, total_appts = run_query("SELECT COUNT(*) FROM appointments")
    _, today_appts = run_query("SELECT COUNT(*) FROM appointments WHERE appointment_date=?", (today_str,))
    _, scheduled = run_query("SELECT COUNT(*) FROM appointments WHERE appointment_date=? AND status='Scheduled'", (today_str,))
    _, completed_today = run_query("SELECT COUNT(*) FROM appointments WHERE appointment_date=? AND status='Completed'", (today_str,))
    _, noshow_total = run_query("SELECT COUNT(*) FROM appointments WHERE status='No-show'")
    noshow_rate = (noshow_total[0][0] / total_appts[0][0] * 100) if total_appts[0][0] > 0 else 0

    # Cards
    c1, c2, c3, c4, c5 = st.columns(5)
    cards = [
        (c1, today_appts[0][0], "Today's Appointments", "#1565c0", "📅", "📅"),
        (c2, scheduled[0][0], "Pending Today", "#f57f17", "⏳", "⏳"),
        (c3, completed_today[0][0], "Completed Today", "#2e7d32", "✅", "✅"),
        (c4, total_patients[0][0], "Total Patients", "#6a1b9a", "👥", "👥"),
        (c5, f"{noshow_rate:.1f}%", "No-show Rate", "#c62828", "📊", "📊"),
    ]
    for col, val, label, color, icon, _ in cards:
        with col:
            st.markdown(f"""
            <div class="stat-card" style="border-left-color:{color};">
                <span class="stat-icon">{icon}</span>
                <p class="stat-value" style="color:{color};">{val}</p>
                <p class="stat-label">{label}</p>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Today's Schedule & Quick Actions
    left, right = st.columns([3, 2])

    with left:
        st.markdown("### 📋 Today's Schedule")
        df_today = fetch_df("""
            SELECT a.id, a.start_time, a.end_time, p.first_name || ' ' || p.last_name as Patient,
                   d.name as Doctor, a.appointment_type as Type, a.status, a.is_emergency
            FROM appointments a
            JOIN patients p ON a.patient_id = p.id
            JOIN doctors d ON a.doctor_id = d.id
            WHERE a.appointment_date = ?
            ORDER BY a.start_time
        """, (today_str,))

        if df_today.empty:
            st.info("🌟 No appointments scheduled for today.")
        else:
            for _, row in df_today.iterrows():
                emergency = "🚨 " if row["is_emergency"] else ""
                type_badge = get_type_badge(row["Type"])
                status_chip = get_status_chip(row["status"])
                st.markdown(f"""
                <div style="background: white; border-radius: 12px; padding: 14px 18px; margin: 6px 0;
                     box-shadow: 0 2px 8px rgba(0,0,0,0.05); display:flex; align-items:center; gap:16px;
                     border-left: 4px solid {'#c62828' if row['is_emergency'] else '#0f4c75'};">
                    <div style="min-width:80px; text-align:center;">
                        <div style="font-size:1.1rem; font-weight:700; color:#0f4c75;">
                            {emergency}{row['start_time']}</div>
                        <div style="font-size:0.7rem; color:#888;">{row['end_time']}</div>
                    </div>
                    <div style="flex:1;">
                        <b>{row['Patient']}</b> · <span style="color:#666;">{row['Doctor']}</span><br>
                        {type_badge}
                    </div>
                    <div>{status_chip}</div>
                </div>
                """, unsafe_allow_html=True)

    with right:
        st.markdown("### ⚡ Quick Actions")

        if st.button("➕ New Appointment", use_container_width=True, type="primary"):
            st.session_state["quick_nav"] = "Appointments"
            st.rerun()
        if st.button("👤 Register Patient", use_container_width=True):
            st.session_state["quick_nav"] = "Patients"
            st.rerun()
        if st.button("📊 View Reports", use_container_width=True):
            st.session_state["quick_nav"] = "Reports"
            st.rerun()

        st.markdown("### 📈 Weekly Trend")
        week_data = fetch_df("""
            SELECT appointment_date as Date, COUNT(*) as Count
            FROM appointments
            WHERE appointment_date >= date('now', '-7 days')
            GROUP BY appointment_date ORDER BY Date
        """)
        if not week_data.empty:
            fig = px.area(week_data, x="Date", y="Count",
                          color_discrete_sequence=["#0f4c75"])
            fig.update_layout(height=200, margin=dict(l=0, r=0, t=10, b=0),
                              xaxis_title="", yaxis_title="", showlegend=False,
                              plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.caption("No appointment data for the past week.")


# ══════════════════════════ PAGE: APPOINTMENTS ══════════════════════════
elif nav == "Appointments":
    st.markdown("""
    <div class="hero-banner">
        <span class="hero-icon">📅</span>
        <div>
            <h1>Appointment Management</h1>
            <p>Schedule, manage, and track all patient appointments</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["📝 Book Appointment", "📋 All Appointments", "🔄 Update Status"])

    # ── TAB: Book ──
    with tab1:
        st.markdown("#### Schedule New Appointment")

        # Search / Select Patient
        patients_df = fetch_df("SELECT id, medical_id, first_name, last_name, phone FROM patients ORDER BY first_name")
        doctors_df = fetch_df("SELECT id, name, specialization FROM doctors WHERE is_active=1")

        if patients_df.empty:
            st.warning("⚠️ No patients registered. Please add a patient first in the Patients section.")
        elif doctors_df.empty:
            st.warning("⚠️ No active doctors available.")
        else:
            col1, col2 = st.columns(2)
            with col1:
                patient_options = {f"{r['first_name']} {r['last_name']} ({r['medical_id']})": r['id']
                                   for _, r in patients_df.iterrows()}
                selected_patient = st.selectbox("🔍 Select Patient", options=list(patient_options.keys()),
                                                help="Search by typing patient name")
                patient_id = patient_options[selected_patient]

            with col2:
                doctor_options = {f"{r['name']} — {r['specialization']}": r['id']
                                  for _, r in doctors_df.iterrows()}
                selected_doctor = st.selectbox("👨‍⚕️ Select Doctor", options=list(doctor_options.keys()))
                doctor_id = doctor_options[selected_doctor]

            col3, col4, col5 = st.columns(3)
            with col3:
                appt_date = st.date_input("📆 Date", min_value=date.today())
            with col4:
                appt_type = st.selectbox("📋 Type", ["Checkup", "Follow-up", "Emergency", "Consultation", "Procedure"])
            with col5:
                is_emergency = st.checkbox("🚨 Emergency Priority", value=(appt_type == "Emergency"))

            # Get available slots
            slots = get_available_slots(doctor_id, appt_date)
            if not slots:
                st.error("❌ No available slots for this doctor on the selected date.")
            else:
                col6, col7 = st.columns(2)
                with col6:
                    selected_slot = st.selectbox("🕐 Available Time Slots", slots)
                with col7:
                    # Duration
                    _, doc_row = run_query("SELECT slot_duration FROM doctors WHERE id=?", (doctor_id,))
                    duration = doc_row[0][0] if doc_row else 30
                    end_t = (datetime.strptime(selected_slot, "%H:%M") + timedelta(minutes=duration)).strftime("%H:%M")
                    st.markdown(f"<br>", unsafe_allow_html=True)
                    st.info(f"⏱️ Duration: **{duration} min** · Ends at **{end_t}**")

                reason = st.text_area("📝 Reason for Visit", height=80, max_chars=500)

                if st.button("✅ Confirm Appointment", type="primary", use_container_width=True):
                    appt_id = run_insert("""
                        INSERT INTO appointments (patient_id, doctor_id, appointment_date, start_time, end_time,
                                                  appointment_type, reason, is_emergency, status)
                        VALUES (?,?,?,?,?,?,?,?,?)
                    """, (patient_id, doctor_id, appt_date.isoformat(), selected_slot, end_t,
                          appt_type, reason, 1 if is_emergency else 0, "Scheduled"))

                    st.success(f"🎉 Appointment booked! **Slip # APT-{appt_id}**")

                    # Show slip
                    _, p_row = run_query("SELECT * FROM patients WHERE id=?", (patient_id,))
                    p_cols, _ = run_query("SELECT * FROM patients LIMIT 0")
                    pat_dict = dict(zip(p_cols, p_row[0]))
                    _, d_row = run_query("SELECT * FROM doctors WHERE id=?", (doctor_id,))
                    d_cols, _ = run_query("SELECT * FROM doctors LIMIT 0")
                    doc_dict = dict(zip(d_cols, d_row[0]))
                    appt_dict = {
                        "id": appt_id, "appointment_date": appt_date.isoformat(),
                        "start_time": selected_slot, "end_time": end_t,
                        "appointment_type": appt_type, "reason": reason,
                        "is_emergency": is_emergency
                    }
                    st.markdown(make_appointment_slip_html(appt_dict, pat_dict, doc_dict), unsafe_allow_html=True)

    # ── TAB: All Appointments ──
    with tab2:
        st.markdown("#### All Appointments")

        filt1, filt2, filt3, filt4 = st.columns(4)
        with filt1:
            f_status = st.multiselect("Status", ["Scheduled", "Completed", "Cancelled", "No-show"],
                                      default=["Scheduled", "Completed"])
        with filt2:
            f_type = st.multiselect("Type", ["Checkup", "Follow-up", "Emergency", "Consultation", "Procedure"])
        with filt3:
            f_from = st.date_input("From", value=date.today() - timedelta(days=30), key="f_from")
        with filt4:
            f_to = st.date_input("To", value=date.today() + timedelta(days=30), key="f_to")

        query = """
            SELECT a.id as ID, a.appointment_date as Date, a.start_time as Time,
                   p.first_name || ' ' || p.last_name as Patient, p.medical_id as "Med ID",
                   d.name as Doctor, a.appointment_type as Type, a.status as Status,
                   a.is_emergency as "Emg", a.reason as Reason
            FROM appointments a
            JOIN patients p ON a.patient_id = p.id
            JOIN doctors d ON a.doctor_id = d.id
            WHERE a.appointment_date BETWEEN ? AND ?
        """
        params = [f_from.isoformat(), f_to.isoformat()]

        if f_status:
            placeholders = ",".join(["?"] * len(f_status))
            query += f" AND a.status IN ({placeholders})"
            params.extend(f_status)
        if f_type:
            placeholders = ",".join(["?"] * len(f_type))
            query += f" AND a.appointment_type IN ({placeholders})"
            params.extend(f_type)

        query += " ORDER BY a.appointment_date DESC, a.start_time"

        df_all = fetch_df(query, tuple(params))

        if df_all.empty:
            st.info("No appointments match the selected filters.")
        else:
            st.dataframe(df_all, use_container_width=True, height=400)

            # Export
            exp1, exp2 = st.columns(2)
            with exp1:
                csv_data = df_all.to_csv(index=False).encode("utf-8")
                st.download_button("📥 Export CSV", csv_data, "appointments.csv", "text/csv",
                                   use_container_width=True)
            with exp2:
                pdf_bytes = generate_pdf_report("Appointments Report", df_all)
                st.download_button("📥 Export PDF", pdf_bytes, "appointments_report.pdf",
                                   "application/pdf", use_container_width=True)

    # ── TAB: Update Status ──
    with tab3:
        st.markdown("#### Update Appointment Status")

        df_pending = fetch_df("""
            SELECT a.id, a.appointment_date, a.start_time,
                   p.first_name || ' ' || p.last_name as Patient,
                   d.name as Doctor, a.appointment_type, a.status
            FROM appointments a
            JOIN patients p ON a.patient_id = p.id
            JOIN doctors d ON a.doctor_id = d.id
            WHERE a.status = 'Scheduled'
            ORDER BY a.appointment_date, a.start_time
        """)

        if df_pending.empty:
            st.info("✅ No pending appointments to update.")
        else:
            appt_options = {
                f"APT-{r['id']} | {r['appointment_date']} {r['start_time']} | {r['Patient']} → {r['Doctor']}": r['id']
                for _, r in df_pending.iterrows()
            }
            selected_appt = st.selectbox("Select Appointment", list(appt_options.keys()))
            appt_id_upd = appt_options[selected_appt]

            u1, u2 = st.columns(2)
            with u1:
                new_status = st.selectbox("New Status", ["Completed", "Cancelled", "No-show"])
            with u2:
                diagnosis = st.text_input("Diagnosis (if completed)", key="diag_input")

            notes = st.text_area("Notes / Prescription", key="notes_input", height=80)

            if st.button("💾 Update Appointment", type="primary"):
                run_query("""
                    UPDATE appointments
                    SET status=?, diagnosis=?, notes=?, prescription=?, updated_at=?
                    WHERE id=?
                """, (new_status, diagnosis, notes, notes,
                      datetime.now().isoformat(), appt_id_upd), fetch=False)
                st.success(f"✅ Appointment APT-{appt_id_upd} updated to **{new_status}**")
                st.rerun()


# ══════════════════════════ PAGE: CALENDAR ══════════════════════════
elif nav == "Calendar":
    st.markdown("""
    <div class="hero-banner">
        <span class="hero-icon">📆</span>
        <div>
            <h1>Appointment Calendar</h1>
            <p>Visual overview of all scheduled appointments</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Month / Year selector
    cal1, cal2, cal3 = st.columns([1, 1, 2])
    with cal1:
        sel_month = st.selectbox("Month", list(range(1, 13)),
                                 index=date.today().month - 1,
                                 format_func=lambda m: date(2026, m, 1).strftime("%B"))
    with cal2:
        sel_year = st.selectbox("Year", [2025, 2026, 2027], index=1)
    with cal3:
        doc_filter_df = fetch_df("SELECT id, name FROM doctors WHERE is_active=1")
        doc_filter_opts = {"All Doctors": None}
        for _, r in doc_filter_df.iterrows():
            doc_filter_opts[r["name"]] = r["id"]
        cal_doc = st.selectbox("Filter by Doctor", list(doc_filter_opts.keys()))
        cal_doc_id = doc_filter_opts[cal_doc]

    # Fetch appointments for the month
    first_day = date(sel_year, sel_month, 1)
    if sel_month == 12:
        last_day = date(sel_year + 1, 1, 1) - timedelta(days=1)
    else:
        last_day = date(sel_year, sel_month + 1, 1) - timedelta(days=1)

    cal_query = """
        SELECT a.appointment_date, a.start_time, a.appointment_type, a.status, a.is_emergency,
               p.first_name || ' ' || p.last_name as Patient, d.name as Doctor
        FROM appointments a
        JOIN patients p ON a.patient_id = p.id
        JOIN doctors d ON a.doctor_id = d.id
        WHERE a.appointment_date BETWEEN ? AND ?
    """
    cal_params = [first_day.isoformat(), last_day.isoformat()]
    if cal_doc_id:
        cal_query += " AND a.doctor_id = ?"
        cal_params.append(cal_doc_id)
    cal_query += " ORDER BY a.start_time"

    cal_df = fetch_df(cal_query, tuple(cal_params))

    # Group by date
    appt_by_date = {}
    if not cal_df.empty:
        for _, r in cal_df.iterrows():
            d = r["appointment_date"]
            if d not in appt_by_date:
                appt_by_date[d] = []
            appt_by_date[d].append(r)

    # Build calendar grid
    import calendar
    cal = calendar.Calendar(firstweekday=0)
    month_days = cal.monthdayscalendar(sel_year, sel_month)

    color_map = {
        "Checkup": "#4caf50", "Follow-up": "#2196f3", "Emergency": "#f44336",
        "Consultation": "#9c27b0", "Procedure": "#ff9800"
    }

    # Calendar header
    cal_html = '<div class="cal-grid">'
    for day_name in ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]:
        cal_html += f'<div class="cal-header">{day_name}</div>'

    today_iso = date.today().isoformat()

    for week in month_days:
        for d in week:
            if d == 0:
                cal_html += '<div class="cal-day" style="background:#fafafa;"></div>'
            else:
                dt = date(sel_year, sel_month, d)
                dt_iso = dt.isoformat()
                is_today = "today" if dt_iso == today_iso else ""
                day_appts = appt_by_date.get(dt_iso, [])

                dots = ""
                for a in day_appts[:6]:
                    c = "#f44336" if a["is_emergency"] else color_map.get(a["appointment_type"], "#999")
                    dots += f'<span class="cal-dot" style="background:{c};" title="{a["start_time"]} {a["Patient"]}"></span>'

                count_badge = f'<span style="float:right; background:#0f4c75; color:#fff; border-radius:10px; padding:1px 6px; font-size:0.65rem;">{len(day_appts)}</span>' if day_appts else ""

                cal_html += f"""
                <div class="cal-day {is_today}">
                    <span class="day-num">{d}</span>{count_badge}<br>
                    {dots}
                </div>"""

    cal_html += '</div>'

    st.markdown(cal_html, unsafe_allow_html=True)

    # Legend
    st.markdown("<br>", unsafe_allow_html=True)
    legend_cols = st.columns(5)
    for i, (lbl, clr) in enumerate(color_map.items()):
        with legend_cols[i]:
            st.markdown(f'<span class="cal-dot" style="background:{clr};"></span> {lbl}', unsafe_allow_html=True)

    # Selected date details
    st.markdown("---")
    det_date = st.date_input("View appointments for date",
                             value=date.today(), key="cal_detail_date")
    det_iso = det_date.isoformat()
    det_appts = appt_by_date.get(det_iso, [])

    if det_appts:
        st.markdown(f"### 📋 Appointments on {det_date.strftime('%B %d, %Y')}")
        for a in det_appts:
            em = "🚨" if a["is_emergency"] else ""
            st.markdown(f"""
            <div style="background:white; border-radius:10px; padding:12px 16px; margin:4px 0;
                 box-shadow:0 1px 4px rgba(0,0,0,0.06); border-left:4px solid {color_map.get(a['appointment_type'],'#999')};">
                {em} <b>{a['start_time']}</b> · {a['Patient']} → {a['Doctor']}
                · {get_type_badge(a['appointment_type'])} {get_status_chip(a['status'])}
            </div>""", unsafe_allow_html=True)
    else:
        st.info(f"No appointments on {det_date.strftime('%B %d, %Y')}")


# ══════════════════════════ PAGE: PATIENTS ══════════════════════════
elif nav == "Patients":
    st.markdown("""
    <div class="hero-banner">
        <span class="hero-icon">👥</span>
        <div>
            <h1>Patient Management</h1>
            <p>Register, search, and manage patient records</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    tab_p1, tab_p2, tab_p3 = st.tabs(["➕ Register Patient", "🔍 Search Patients", "📜 Patient History"])

    with tab_p1:
        st.markdown("#### New Patient Registration")

        with st.form("register_patient", clear_on_submit=True):
            med_id = generate_medical_id()
            st.markdown(f"""
            <div class="info-card">
                <b>🆔 Generated Medical ID:</b> <code style="font-size:1.2rem; color:#0f4c75;">{med_id}</code>
            </div>""", unsafe_allow_html=True)

            r1c1, r1c2, r1c3 = st.columns(3)
            with r1c1:
                fname = st.text_input("First Name *", max_chars=50)
            with r1c2:
                lname = st.text_input("Last Name *", max_chars=50)
            with r1c3:
                age = st.number_input("Age", min_value=0, max_value=150, value=30)

            r2c1, r2c2, r2c3 = st.columns(3)
            with r2c1:
                gender = st.selectbox("Gender", ["Male", "Female", "Other"])
            with r2c2:
                phone = st.text_input("Phone *", max_chars=20, placeholder="+92-XXX-XXXXXXX")
            with r2c3:
                email = st.text_input("Email", max_chars=100)

            r3c1, r3c2, r3c3 = st.columns(3)
            with r3c1:
                blood = st.selectbox("Blood Type", ["Unknown", "A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"])
            with r3c2:
                allergies = st.text_input("Allergies", placeholder="e.g., Penicillin, Peanuts")
            with r3c3:
                emergency_contact = st.text_input("Emergency Contact Name")

            r4c1, r4c2 = st.columns(2)
            with r4c1:
                address = st.text_area("Address", height=80)
            with r4c2:
                emergency_phone = st.text_input("Emergency Contact Phone")
                p_notes = st.text_input("Additional Notes")

            submitted = st.form_submit_button("✅ Register Patient", type="primary", use_container_width=True)
            if submitted:
                if not fname or not lname or not phone:
                    st.error("Please fill all required fields (First Name, Last Name, Phone).")
                else:
                    try:
                        run_insert("""
                            INSERT INTO patients (medical_id, first_name, last_name, age, gender, phone, email,
                                                  address, blood_type, allergies, emergency_contact, emergency_phone, notes)
                            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
                        """, (med_id, fname, lname, age, gender, phone, email,
                              address, blood, allergies, emergency_contact, emergency_phone, p_notes))
                        st.success(f"🎉 Patient **{fname} {lname}** registered! Medical ID: **{med_id}**")
                    except sqlite3.IntegrityError:
                        st.error("Medical ID conflict. Please try again.")

    with tab_p2:
        st.markdown("#### 🔍 Quick Patient Lookup")
        search = st.text_input("Search by Name, Medical ID, or Phone", placeholder="Type to search...",
                               key="patient_search")

        if search:
            term = f"%{search}%"
            df_search = fetch_df("""
                SELECT medical_id as "Medical ID", first_name as "First", last_name as "Last",
                       age as Age, gender as Gender, phone as Phone, blood_type as "Blood",
                       allergies as Allergies
                FROM patients
                WHERE first_name LIKE ? OR last_name LIKE ? OR medical_id LIKE ? OR phone LIKE ?
                ORDER BY first_name
            """, (term, term, term, term))

            if df_search.empty:
                st.warning("No patients found matching your search.")
            else:
                st.success(f"Found **{len(df_search)}** patient(s)")
                st.dataframe(df_search, use_container_width=True, height=300)
        else:
            # Show all patients
            df_all_p = fetch_df("""
                SELECT medical_id as "Medical ID", first_name as "First", last_name as "Last",
                       age as Age, gender as Gender, phone as Phone, blood_type as "Blood",
                       allergies as Allergies, created_at as "Registered"
                FROM patients ORDER BY created_at DESC
            """)
            if not df_all_p.empty:
                st.dataframe(df_all_p, use_container_width=True, height=400)
            else:
                st.info("No patients registered yet. Use the Register tab to add patients.")

    with tab_p3:
        st.markdown("#### 📜 Patient Visit History")

        patients_hist = fetch_df("SELECT id, medical_id, first_name, last_name FROM patients ORDER BY first_name")
        if patients_hist.empty:
            st.info("No patients registered yet.")
        else:
            hist_options = {f"{r['first_name']} {r['last_name']} ({r['medical_id']})": r['id']
                           for _, r in patients_hist.iterrows()}
            sel_hist_patient = st.selectbox("Select Patient", list(hist_options.keys()), key="hist_pat")
            sel_hist_id = hist_options[sel_hist_patient]

            # Patient info card
            _, pat_info = run_query("SELECT * FROM patients WHERE id=?", (sel_hist_id,))
            p_cols_h, _ = run_query("SELECT * FROM patients LIMIT 0")
            pat = dict(zip(p_cols_h, pat_info[0]))

            st.markdown(f"""
            <div class="info-card">
                <div style="display:flex; gap:30px; flex-wrap:wrap;">
                    <div><b>🆔 Medical ID:</b> {pat['medical_id']}</div>
                    <div><b>👤 Name:</b> {pat['first_name']} {pat['last_name']}</div>
                    <div><b>🎂 Age:</b> {pat['age']}</div>
                    <div><b>⚧ Gender:</b> {pat['gender']}</div>
                    <div><b>🩸 Blood:</b> {pat['blood_type']}</div>
                    <div><b>⚠️ Allergies:</b> {pat['allergies'] or 'None'}</div>
                    <div><b>📞 Phone:</b> {pat['phone']}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            # Visit history timeline
            hist_df = fetch_df("""
                SELECT a.id, a.appointment_date, a.start_time, a.appointment_type,
                       a.status, a.reason, a.diagnosis, a.notes, a.is_emergency, d.name as Doctor
                FROM appointments a
                JOIN doctors d ON a.doctor_id = d.id
                WHERE a.patient_id = ?
                ORDER BY a.appointment_date DESC, a.start_time DESC
            """, (sel_hist_id,))

            if hist_df.empty:
                st.info("No visit history for this patient.")
            else:
                st.markdown(f"**Total Visits:** {len(hist_df)}")
                for _, v in hist_df.iterrows():
                    em = "🚨 " if v["is_emergency"] else ""
                    diag = f"<br><b>Diagnosis:</b> {v['diagnosis']}" if v['diagnosis'] else ""
                    notes_h = f"<br><b>Notes:</b> {v['notes']}" if v['notes'] else ""
                    st.markdown(f"""
                    <div class="timeline-item">
                        <b>{em}{v['appointment_date']}</b> at {v['start_time']} · {get_type_badge(v['appointment_type'])} {get_status_chip(v['status'])}
                        <br><span style="color:#666;">Doctor: {v['Doctor']}</span>
                        <br><span style="color:#666;">Reason: {v['reason'] or 'N/A'}</span>
                        {diag} {notes_h}
                    </div>
                    """, unsafe_allow_html=True)

                # Export patient history
                st.markdown("---")
                pdf_hist = generate_pdf_report(f"Patient History - {pat['first_name']} {pat['last_name']}", hist_df)
                st.download_button("📥 Export Patient History (PDF)", pdf_hist,
                                   f"patient_history_{pat['medical_id']}.pdf", "application/pdf")


# ══════════════════════════ PAGE: DOCTORS ══════════════════════════
elif nav == "Doctors":
    st.markdown("""
    <div class="hero-banner">
        <span class="hero-icon">👨‍⚕️</span>
        <div>
            <h1>Doctor Management</h1>
            <p>Manage doctor profiles, schedules, and availability</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    tab_d1, tab_d2, tab_d3 = st.tabs(["👥 Doctor Profiles", "➕ Add Doctor", "📅 Manage Schedule"])

    with tab_d1:
        docs_df = fetch_df("SELECT * FROM doctors WHERE is_active=1")
        if docs_df.empty:
            st.info("No doctors registered.")
        else:
            for _, doc in docs_df.iterrows():
                working = json.loads(doc["working_days"])
                days_str = ", ".join([d[:3] for d in working])
                st.markdown(f"""
                <div style="background:white; border-radius:14px; padding:20px; margin:8px 0;
                     box-shadow:0 3px 12px rgba(0,0,0,0.06); border-left:5px solid #0f4c75;">
                    <div style="display:flex; align-items:center; gap:16px;">
                        <div style="width:56px; height:56px; background:linear-gradient(135deg,#0f4c75,#3282b8);
                             border-radius:50%; display:flex; align-items:center; justify-content:center;
                             font-size:1.5rem; color:white;">👨‍⚕️</div>
                        <div style="flex:1;">
                            <h4 style="margin:0; color:#1b262c;">{doc['name']}</h4>
                            <p style="margin:2px 0; color:#666; font-size:0.85rem;">{doc['specialization']}</p>
                        </div>
                        <div style="text-align:right; font-size:0.8rem; color:#888;">
                            📞 {doc['phone']}<br>
                            📧 {doc['email']}
                        </div>
                    </div>
                    <div style="margin-top:12px; display:flex; gap:20px; font-size:0.8rem; color:#555;">
                        <span>🗓 {days_str}</span>
                        <span>🕐 {doc['start_time']} - {doc['end_time']}</span>
                        <span>☕ Break: {doc['break_start']} - {doc['break_end']}</span>
                        <span>⏱ Slot: {doc['slot_duration']} min</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)

    with tab_d2:
        st.markdown("#### Add New Doctor")
        with st.form("add_doctor", clear_on_submit=True):
            dc1, dc2 = st.columns(2)
            with dc1:
                d_name = st.text_input("Full Name *", placeholder="Dr. ...")
                d_spec = st.text_input("Specialization *", placeholder="e.g., Cardiologist")
            with dc2:
                d_phone = st.text_input("Phone", placeholder="+92-XXX-XXXXXXX")
                d_email = st.text_input("Email")

            dc3, dc4, dc5 = st.columns(3)
            with dc3:
                d_start = st.time_input("Working Start", value=time(9, 0))
                d_end = st.time_input("Working End", value=time(17, 0))
            with dc4:
                d_brk_s = st.time_input("Break Start", value=time(13, 0))
                d_brk_e = st.time_input("Break End", value=time(14, 0))
            with dc5:
                d_slot = st.selectbox("Slot Duration (min)", [15, 20, 30, 45, 60], index=2)

            all_days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
            d_days = st.multiselect("Working Days", all_days,
                                    default=["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"])

            if st.form_submit_button("✅ Add Doctor", type="primary", use_container_width=True):
                if not d_name or not d_spec:
                    st.error("Name and Specialization are required.")
                else:
                    run_insert("""
                        INSERT INTO doctors (name, specialization, phone, email, working_days,
                                             start_time, end_time, break_start, break_end, slot_duration)
                        VALUES (?,?,?,?,?,?,?,?,?,?)
                    """, (d_name, d_spec, d_phone, d_email, json.dumps(d_days),
                          d_start.strftime("%H:%M"), d_end.strftime("%H:%M"),
                          d_brk_s.strftime("%H:%M"), d_brk_e.strftime("%H:%M"), d_slot))
                    st.success(f"✅ **{d_name}** added successfully!")
                    st.rerun()

    with tab_d3:
        st.markdown("#### Manage Doctor Schedule")
        docs_sched = fetch_df("SELECT id, name FROM doctors WHERE is_active=1")
        if docs_sched.empty:
            st.info("No doctors to manage.")
        else:
            doc_sch_opts = {r["name"]: r["id"] for _, r in docs_sched.iterrows()}
            sel_doc_sch = st.selectbox("Select Doctor", list(doc_sch_opts.keys()), key="sch_doc")
            doc_sch_id = doc_sch_opts[sel_doc_sch]

            _, sch_row = run_query("SELECT * FROM doctors WHERE id=?", (doc_sch_id,))
            sch_cols, _ = run_query("SELECT * FROM doctors LIMIT 0")
            sch = dict(zip(sch_cols, sch_row[0]))
            holidays = json.loads(sch["holidays"]) if sch["holidays"] else []

            st.markdown("**Add Holiday / Day Off:**")
            hol_date = st.date_input("Holiday Date", key="hol_date")
            if st.button("🏖️ Add Holiday"):
                if hol_date.isoformat() not in holidays:
                    holidays.append(hol_date.isoformat())
                    run_query("UPDATE doctors SET holidays=? WHERE id=?",
                              (json.dumps(holidays), doc_sch_id), fetch=False)
                    st.success(f"Holiday added: {hol_date}")
                    st.rerun()
                else:
                    st.warning("Date already marked as holiday.")

            if holidays:
                st.markdown("**Scheduled Holidays:**")
                for h in sorted(holidays):
                    hc1, hc2 = st.columns([3, 1])
                    with hc1:
                        st.write(f"📅 {h}")
                    with hc2:
                        if st.button("🗑️", key=f"del_hol_{h}"):
                            holidays.remove(h)
                            run_query("UPDATE doctors SET holidays=? WHERE id=?",
                                      (json.dumps(holidays), doc_sch_id), fetch=False)
                            st.rerun()


# ══════════════════════════ PAGE: REMINDERS ══════════════════════════
elif nav == "Reminders":
    st.markdown("""
    <div class="hero-banner">
        <span class="hero-icon">🔔</span>
        <div>
            <h1>Appointment Reminders</h1>
            <p>Generate call lists for upcoming appointment reminders</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    rem_date = st.date_input("Generate reminders for date", value=date.today() + timedelta(days=1),
                             key="rem_date")

    rem_df = fetch_df("""
        SELECT a.id, a.start_time, a.end_time, a.appointment_type,
               p.first_name || ' ' || p.last_name as Patient, p.phone as Phone, p.medical_id,
               d.name as Doctor, a.is_emergency, a.reason
        FROM appointments a
        JOIN patients p ON a.patient_id = p.id
        JOIN doctors d ON a.doctor_id = d.id
        WHERE a.appointment_date = ? AND a.status = 'Scheduled'
        ORDER BY a.start_time
    """, (rem_date.isoformat(),))

    if rem_df.empty:
        st.info(f"📭 No scheduled appointments on {rem_date.strftime('%B %d, %Y')} requiring reminders.")
    else:
        st.success(f"📞 **{len(rem_df)}** patients to remind for **{rem_date.strftime('%B %d, %Y')}**")

        # Reminder cards
        for _, r in rem_df.iterrows():
            em = "🚨 EMERGENCY · " if r["is_emergency"] else ""
            st.markdown(f"""
            <div style="background:white; border-radius:12px; padding:16px 20px; margin:8px 0;
                 box-shadow:0 2px 8px rgba(0,0,0,0.05);
                 border-left:4px solid {'#f44336' if r['is_emergency'] else '#4caf50'};">
                <div style="display:flex; justify-content:space-between; align-items:start;">
                    <div>
                        <h4 style="margin:0;">{em}{r['Patient']}</h4>
                        <p style="margin:4px 0; color:#666; font-size:0.85rem;">
                            📋 {r['medical_id']} · 📞 <b>{r['Phone']}</b>
                        </p>
                        <p style="margin:2px 0; font-size:0.85rem;">
                            🕐 {r['start_time']} - {r['end_time']} · 👨‍⚕️ {r['Doctor']}
                            · {get_type_badge(r['appointment_type'])}
                        </p>
                        <p style="margin:2px 0; font-size:0.8rem; color:#888;">Reason: {r['reason'] or 'N/A'}</p>
                    </div>
                    <div style="text-align:right;">
                        <span style="background:#e8f5e9; color:#2e7d32; padding:6px 14px; border-radius:20px;
                               font-size:0.8rem; font-weight:600;">📞 Call</span>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("---")
        # Printable list
        st.markdown("### 🖨️ Printable Reminder List")
        print_df = rem_df[["Patient", "Phone", "start_time", "end_time", "Doctor", "appointment_type"]]
        print_df.columns = ["Patient", "Phone", "Start", "End", "Doctor", "Type"]
        st.dataframe(print_df, use_container_width=True)

        # Export
        ec1, ec2 = st.columns(2)
        with ec1:
            csv_rem = print_df.to_csv(index=False).encode("utf-8")
            st.download_button("📥 Export CSV", csv_rem,
                               f"reminders_{rem_date.isoformat()}.csv", "text/csv",
                               use_container_width=True)
        with ec2:
            pdf_rem = generate_pdf_report(f"Reminder List - {rem_date.isoformat()}", print_df)
            st.download_button("📥 Export PDF", pdf_rem,
                               f"reminders_{rem_date.isoformat()}.pdf", "application/pdf",
                               use_container_width=True)


# ══════════════════════════ PAGE: REPORTS ══════════════════════════
elif nav == "Reports":
    st.markdown("""
    <div class="hero-banner">
        <span class="hero-icon">📊</span>
        <div>
            <h1>Clinic Analytics & Reports</h1>
            <p>Comprehensive insights into clinic performance</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    report_tab1, report_tab2, report_tab3, report_tab4 = st.tabs([
        "📈 Overview", "🗓 Daily/Weekly", "👨‍⚕️ Doctor Analytics", "👥 Patient Demographics"
    ])

    # ── Overview ──
    with report_tab1:
        _, total_p = run_query("SELECT COUNT(*) FROM patients")
        _, total_a = run_query("SELECT COUNT(*) FROM appointments")
        _, total_completed = run_query("SELECT COUNT(*) FROM appointments WHERE status='Completed'")
        _, total_noshow = run_query("SELECT COUNT(*) FROM appointments WHERE status='No-show'")
        _, total_cancelled = run_query("SELECT COUNT(*) FROM appointments WHERE status='Cancelled'")
        _, total_scheduled = run_query("SELECT COUNT(*) FROM appointments WHERE status='Scheduled'")

        ov1, ov2, ov3, ov4 = st.columns(4)
        with ov1:
            st.metric("Total Patients", total_p[0][0])
        with ov2:
            st.metric("Total Appointments", total_a[0][0])
        with ov3:
            st.metric("Completion Rate",
                       f"{total_completed[0][0]/total_a[0][0]*100:.1f}%" if total_a[0][0] else "N/A")
        with ov4:
            st.metric("No-show Rate",
                       f"{total_noshow[0][0]/total_a[0][0]*100:.1f}%" if total_a[0][0] else "N/A")

        st.markdown("---")

        # Status distribution pie
        ch1, ch2 = st.columns(2)
        with ch1:
            st.markdown("#### Appointment Status Distribution")
            status_data = fetch_df("""
                SELECT status as Status, COUNT(*) as Count
                FROM appointments GROUP BY status
            """)
            if not status_data.empty:
                colors = {"Scheduled": "#2196f3", "Completed": "#4caf50",
                          "Cancelled": "#ff9800", "No-show": "#f44336"}
                fig_pie = px.pie(status_data, names="Status", values="Count",
                                 color="Status", color_discrete_map=colors,
                                 hole=0.45)
                fig_pie.update_layout(height=350, margin=dict(l=0, r=0, t=30, b=0),
                                      plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
                fig_pie.update_traces(textposition='inside', textinfo='percent+label')
                st.plotly_chart(fig_pie, use_container_width=True)
            else:
                st.info("No data for chart.")

        with ch2:
            st.markdown("#### Appointment Types Breakdown")
            type_data = fetch_df("""
                SELECT appointment_type as Type, COUNT(*) as Count
                FROM appointments GROUP BY appointment_type
            """)
            if not type_data.empty:
                type_colors = {"Checkup": "#4caf50", "Follow-up": "#2196f3",
                               "Emergency": "#f44336", "Consultation": "#9c27b0",
                               "Procedure": "#ff9800"}
                fig_type = px.bar(type_data, x="Type", y="Count", color="Type",
                                  color_discrete_map=type_colors)
                fig_type.update_layout(height=350, margin=dict(l=0, r=0, t=30, b=0),
                                       showlegend=False,
                                       plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
                st.plotly_chart(fig_type, use_container_width=True)
            else:
                st.info("No data for chart.")

        # Monthly trend
        st.markdown("#### Monthly Appointment Trend")
        trend_data = fetch_df("""
            SELECT substr(appointment_date, 1, 7) as Month, COUNT(*) as Appointments,
                   SUM(CASE WHEN status='Completed' THEN 1 ELSE 0 END) as Completed,
                   SUM(CASE WHEN status='No-show' THEN 1 ELSE 0 END) as "No-shows"
            FROM appointments
            GROUP BY substr(appointment_date, 1, 7)
            ORDER BY Month
        """)
        if not trend_data.empty:
            fig_trend = go.Figure()
            fig_trend.add_trace(go.Scatter(x=trend_data["Month"], y=trend_data["Appointments"],
                                           mode="lines+markers", name="Total", line=dict(color="#0f4c75", width=3)))
            fig_trend.add_trace(go.Scatter(x=trend_data["Month"], y=trend_data["Completed"],
                                           mode="lines+markers", name="Completed", line=dict(color="#4caf50", width=2)))
            fig_trend.add_trace(go.Scatter(x=trend_data["Month"], y=trend_data["No-shows"],
                                           mode="lines+markers", name="No-shows", line=dict(color="#f44336", width=2)))
            fig_trend.update_layout(height=300, margin=dict(l=0, r=0, t=10, b=0),
                                    plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                                    legend=dict(orientation="h", y=-0.2))
            st.plotly_chart(fig_trend, use_container_width=True)

    # ── Daily/Weekly ──
    with report_tab2:
        st.markdown("#### Daily Appointment Report")

        rp_date = st.date_input("Select date", value=date.today(), key="rp_date")
        daily_df = fetch_df("""
            SELECT a.start_time as Time, p.first_name || ' ' || p.last_name as Patient,
                   p.medical_id as "Med ID", d.name as Doctor, a.appointment_type as Type,
                   a.status as Status, a.reason as Reason
            FROM appointments a
            JOIN patients p ON a.patient_id = p.id
            JOIN doctors d ON a.doctor_id = d.id
            WHERE a.appointment_date = ?
            ORDER BY a.start_time
        """, (rp_date.isoformat(),))

        if daily_df.empty:
            st.info(f"No appointments on {rp_date}")
        else:
            st.dataframe(daily_df, use_container_width=True)
            rc1, rc2 = st.columns(2)
            with rc1:
                st.download_button("📥 CSV", daily_df.to_csv(index=False).encode(),
                                   f"daily_{rp_date}.csv", "text/csv", use_container_width=True)
            with rc2:
                st.download_button("📥 PDF", generate_pdf_report(f"Daily Report - {rp_date}", daily_df),
                                   f"daily_{rp_date}.pdf", "application/pdf", use_container_width=True)

        st.markdown("---")
        st.markdown("#### Weekly Summary")

        week_start = st.date_input("Week starting", value=date.today() - timedelta(days=date.today().weekday()),
                                   key="week_start")
        week_end = week_start + timedelta(days=6)

        weekly_df = fetch_df("""
            SELECT appointment_date as Date, COUNT(*) as Total,
                   SUM(CASE WHEN status='Completed' THEN 1 ELSE 0 END) as Completed,
                   SUM(CASE WHEN status='No-show' THEN 1 ELSE 0 END) as "No-show",
                   SUM(CASE WHEN status='Cancelled' THEN 1 ELSE 0 END) as Cancelled
            FROM appointments
            WHERE appointment_date BETWEEN ? AND ?
            GROUP BY appointment_date ORDER BY Date
        """, (week_start.isoformat(), week_end.isoformat()))

        if not weekly_df.empty:
            fig_week = px.bar(weekly_df, x="Date", y=["Completed", "No-show", "Cancelled"],
                              barmode="stack",
                              color_discrete_map={"Completed": "#4caf50", "No-show": "#f44336",
                                                  "Cancelled": "#ff9800"})
            fig_week.update_layout(height=300, margin=dict(l=0, r=0, t=10, b=0),
                                   plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                                   legend=dict(orientation="h", y=-0.3))
            st.plotly_chart(fig_week, use_container_width=True)

            st.dataframe(weekly_df, use_container_width=True)
            st.download_button("📥 Export Weekly PDF",
                               generate_pdf_report(f"Weekly Report {week_start} to {week_end}", weekly_df),
                               f"weekly_{week_start}.pdf", "application/pdf")
        else:
            st.info("No appointment data for this week.")

    # ── Doctor Analytics ──
    with report_tab3:
        st.markdown("#### Doctor Workload Comparison")

        doc_workload = fetch_df("""
            SELECT d.name as Doctor, COUNT(a.id) as "Total Appointments",
                   SUM(CASE WHEN a.status='Completed' THEN 1 ELSE 0 END) as Completed,
                   SUM(CASE WHEN a.status='No-show' THEN 1 ELSE 0 END) as "No-shows",
                   ROUND(AVG(CASE WHEN a.status='Completed' THEN 1.0 ELSE 0.0 END) * 100, 1) as "Completion %"
            FROM doctors d
            LEFT JOIN appointments a ON d.id = a.doctor_id
            WHERE d.is_active = 1
            GROUP BY d.id, d.name
        """)

        if not doc_workload.empty:
            fig_doc = px.bar(doc_workload, x="Doctor", y="Total Appointments",
                             color="Doctor",
                             color_discrete_sequence=["#0f4c75", "#3282b8", "#bbe1fa", "#1b262c"])
            fig_doc.update_layout(height=350, margin=dict(l=0, r=0, t=10, b=0),
                                  showlegend=False,
                                  plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig_doc, use_container_width=True)

            st.dataframe(doc_workload, use_container_width=True)
        else:
            st.info("No doctor data available.")

        # Avg appointments per day
        st.markdown("#### Average Appointments Per Day")
        avg_data = fetch_df("""
            SELECT d.name as Doctor,
                   ROUND(CAST(COUNT(a.id) AS FLOAT) /
                         MAX(1, (julianday('now') - julianday(MIN(a.appointment_date)))), 1) as "Avg/Day"
            FROM doctors d
            LEFT JOIN appointments a ON d.id = a.doctor_id
            WHERE d.is_active = 1
            GROUP BY d.id, d.name
        """)
        if not avg_data.empty:
            st.dataframe(avg_data, use_container_width=True)

    # ── Patient Demographics ──
    with report_tab4:
        st.markdown("#### Patient Demographics")

        dem1, dem2 = st.columns(2)

        with dem1:
            st.markdown("##### Gender Distribution")
            gender_data = fetch_df("SELECT gender as Gender, COUNT(*) as Count FROM patients GROUP BY gender")
            if not gender_data.empty:
                fig_gen = px.pie(gender_data, names="Gender", values="Count",
                                 color_discrete_sequence=["#0f4c75", "#3282b8", "#bbe1fa"],
                                 hole=0.4)
                fig_gen.update_layout(height=300, margin=dict(l=0, r=0, t=10, b=0),
                                      plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
                st.plotly_chart(fig_gen, use_container_width=True)

        with dem2:
            st.markdown("##### Age Distribution")
            age_data = fetch_df("""
                SELECT CASE
                    WHEN age < 18 THEN 'Under 18'
                    WHEN age BETWEEN 18 AND 30 THEN '18-30'
                    WHEN age BETWEEN 31 AND 45 THEN '31-45'
                    WHEN age BETWEEN 46 AND 60 THEN '46-60'
                    ELSE '60+'
                END as "Age Group", COUNT(*) as Count
                FROM patients GROUP BY "Age Group"
            """)
            if not age_data.empty:
                fig_age = px.bar(age_data, x="Age Group", y="Count",
                                 color_discrete_sequence=["#3282b8"])
                fig_age.update_layout(height=300, margin=dict(l=0, r=0, t=10, b=0),
                                      showlegend=False,
                                      plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
                st.plotly_chart(fig_age, use_container_width=True)

        st.markdown("##### Blood Type Distribution")
        blood_data = fetch_df("SELECT blood_type as 'Blood Type', COUNT(*) as Count FROM patients WHERE blood_type != 'Unknown' GROUP BY blood_type")
        if not blood_data.empty:
            fig_blood = px.bar(blood_data, x="Blood Type", y="Count",
                               color="Blood Type",
                               color_discrete_sequence=px.colors.qualitative.Set2)
            fig_blood.update_layout(height=280, margin=dict(l=0, r=0, t=10, b=0),
                                    showlegend=False,
                                    plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig_blood, use_container_width=True)

        # Visit frequency
        st.markdown("##### Top Patients by Visit Frequency")
        freq_data = fetch_df("""
            SELECT p.first_name || ' ' || p.last_name as Patient, p.medical_id as "Medical ID",
                   COUNT(a.id) as Visits, MAX(a.appointment_date) as "Last Visit"
            FROM patients p
            JOIN appointments a ON p.id = a.patient_id
            GROUP BY p.id ORDER BY Visits DESC LIMIT 10
        """)
        if not freq_data.empty:
            st.dataframe(freq_data, use_container_width=True)

        # Monthly stats PDF
        st.markdown("---")
        if st.button("📥 Generate Monthly Statistics Report (PDF)", use_container_width=True):
            monthly_stats = fetch_df("""
                SELECT substr(appointment_date, 1, 7) as Month,
                       COUNT(*) as Total,
                       SUM(CASE WHEN status='Completed' THEN 1 ELSE 0 END) as Completed,
                       SUM(CASE WHEN status='No-show' THEN 1 ELSE 0 END) as NoShow,
                       SUM(CASE WHEN status='Cancelled' THEN 1 ELSE 0 END) as Cancelled,
                       SUM(CASE WHEN is_emergency=1 THEN 1 ELSE 0 END) as Emergencies
                FROM appointments GROUP BY Month ORDER BY Month DESC
            """)
            if not monthly_stats.empty:
                pdf_stats = generate_pdf_report("Monthly Clinic Statistics", monthly_stats)
                st.download_button("⬇️ Download PDF", pdf_stats,
                                   "monthly_statistics.pdf", "application/pdf")
            else:
                st.info("No data for monthly report.")

# ── Handle quick nav from Dashboard ──
if "quick_nav" in st.session_state:
    target = st.session_state.pop("quick_nav")
    # Will redirect on next rerun via session state update
