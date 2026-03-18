import streamlit as st
import pandas as pd
import os
import re
import time
from datetime import datetime

st.set_page_config(page_title="CivicVoice", layout="wide")

# ---------------- SESSION ----------------
if "selected_problem" not in st.session_state:
    st.session_state.selected_problem = None

if "is_admin" not in st.session_state:
    st.session_state.is_admin = False

# ---------------- CSS ----------------
st.markdown("""
<style>

.block-container {
    max-width: 1000px;
    margin: auto;
}

.header {
    background: linear-gradient(135deg, #2c3e50, #4ca1af);
    padding: 25px 20px;
    border-radius: 15px;
    text-align: center;
    margin-bottom: 25px;
}

.main-title {
    font-size: 42px;
    font-weight: 700;
    color: white;
}

.sub-title {
    font-size: 16px;
    color: #ecf0f1;
}

.card {
    background: #ffffff;
    padding: 15px;
    border-radius: 12px;
    margin-bottom: 15px;
}

.form-box {
    background: #ffffff;
    padding: 25px;
    border-radius: 15px;
}

div.stButton > button {
    width: 100%;
    height: 50px;
    border-radius: 10px;
    background: linear-gradient(135deg, #27ae60, #2ecc71);
    color: white;
}

.footer { position: fixed; bottom: 0; left: 0; width: 100%; background: linear-gradient(135deg, #2c3e50, #34495e); color: white; text-align: center; padding: 12px; font-size: 13px; z-index: 999; }

</style>
""", unsafe_allow_html=True)

# ---------------- HEADER ----------------
st.markdown("""
<div class="header">
    <div class="main-title">📢 CivicVoice</div>
    <div class="sub-title">Report civic issues easily — no login required</div>
</div>
""", unsafe_allow_html=True)

# ---------------- ADMIN LOGIN ----------------
with st.sidebar:
    st.subheader("🔐 Admin Login")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        if username == "admin" and password == "12345678":
            st.session_state.is_admin = True
            st.success("Logged in")
        else:
            st.error("Wrong credentials")

    if st.session_state.is_admin:
        if st.button("Logout"):
            st.session_state.is_admin = False
            st.success("Logged out")

menu = st.sidebar.radio("Menu", ["Report Problem", "View Complaints"])

# ---------------- FILE ----------------
file = "complaints.csv"

if not os.path.exists("images"):
    os.makedirs("images")

if os.path.exists(file):
    df = pd.read_csv(file).fillna("")
else:
    df = pd.DataFrame(columns=[
        "Name","City","Phone","Email","Problem",
        "Description","Image","Status","Time"
    ])

# ======================
# REPORT PAGE
# ======================
if menu == "Report Problem":

    if st.session_state.selected_problem is None:

        st.subheader("Select Problem Type")

        problems = [
            ("🕳 Pothole","Pothole"),
            ("🗑 Garbage","Garbage"),
            ("💡 Street Light","Street Light"),
            ("💧 Water Issue","Water Leakage"),
            ("🌊 Flood","Flood"),
            ("🚫 Illegal Dumping","Illegal Dumping"),
            ("🚗 Parking Issue","Parking Issue"),
            ("❓ Other","Other"),
        ]

        cols = st.columns(4)

        for i, (label, value) in enumerate(problems):
            with cols[i % 4]:
                if st.button(label):
                    st.session_state.selected_problem = value

    else:
        st.success(f"Selected: {st.session_state.selected_problem}")

        if st.button("⬅ Change Problem"):
            st.session_state.selected_problem = None
            st.rerun()

        st.markdown('<div class="form-box">', unsafe_allow_html=True)

        col1, col2 = st.columns(2)

        with col1:
            name = st.text_input("Name")
            city = st.text_input("City")
            Address = st.text_input("Address")
            phone = st.text_input("Phone")

        with col2:
            email = st.text_input("Email")
            description = st.text_area("Description")
            image = st.file_uploader("Upload Image", type=["jpg","png","jpeg"])

        if st.button("Submit"):

            if not all([name, city,Address, phone, email, description]):
                st.error("Fill all fields")

            elif not re.match(r"^[6-9]\d{9}$", phone):
                st.error("Invalid phone")

            elif not re.match(r"[^@]+@[^@]+\.[^@]+", email):
                st.error("Invalid email")

            else:
                image_path = ""

                if image:
                    image_path = os.path.join(
                        "images",
                        f"{int(time.time())}_{image.name}"
                    )
                    with open(image_path, "wb") as f:
                        f.write(image.getbuffer())

                time_now = datetime.now().strftime("%Y-%m-%d %H:%M")

                new = pd.DataFrame([[
                    name, city, phone, email,
                    st.session_state.selected_problem,
                    description, image_path,
                    "Pending", time_now
                ]], columns=df.columns)

                df = pd.concat([df, new], ignore_index=True)
                df.to_csv(file, index=False)

                st.success("Complaint Submitted")
                st.session_state.selected_problem = None

        st.markdown('</div>', unsafe_allow_html=True)

# ======================
# ADMIN VIEW
# ======================
elif menu == "View Complaints":

    if not st.session_state.is_admin:
        st.error("Only Admin Can View")
        st.stop()

    st.header("All Complaints")

    if df.empty:
        st.warning("No complaints")
    else:
        for i in range(len(df)):

            st.markdown('<div class="card">', unsafe_allow_html=True)

            st.write(f"👤 {df.iloc[i]['Name']}")
            st.write(f"🏙 {df.iloc[i]['City']}")
            st.write(f"📞 {df.iloc[i]['Phone']}")
            st.write(f"📧 {df.iloc[i]['Email']}")
            st.write(f"⚠ {df.iloc[i]['Problem']}")
            st.write(f"📝 {df.iloc[i]['Description']}")
            st.write(f"⏳ Status: {df.iloc[i]['Status']}")
            st.write(f"🕒 {df.iloc[i]['Time']}")

            if df.iloc[i]["Image"]:
                st.image(df.iloc[i]["Image"])

            st.markdown('</div>', unsafe_allow_html=True)

# ---------------- FOOTER ----------------
st.markdown("""
<div class="footer">
    © 2026 CivicVoice
</div>
""", unsafe_allow_html=True)