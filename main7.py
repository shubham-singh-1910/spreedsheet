# Fixed Dynamic Streamlit Database App

import streamlit as st
import sqlite3
import pandas as pd
import hashlib
import re

# ---------------- PAGE CONFIG ---------------- #

st.set_page_config(
    page_title="Data Manager PRO",
    page_icon="🔥",
    layout="wide"
)

# ---------------- BACKGROUND & UI DESIGN ---------------- #

page_bg = """
<style>

/* ================= MAIN BACKGROUND ================= */

.stApp {
    background-image: url("https://images.unsplash.com/photo-1498050108023-c5249f4df085?q=80&w=2072&auto=format&fit=crop");
    background-size: cover;
    background-position: center;
    background-repeat: no-repeat;
    background-attachment: fixed;
}

/* ================= DARK OVERLAY ================= */

[data-testid="stAppViewContainer"] {
    background: rgba(0, 0, 0, 0.78);
    color: white;
}

/* ================= SIDEBAR ================= */

[data-testid="stSidebar"] {
    background: rgba(10, 10, 10, 0.92);
    border-right: 2px solid cyan;
}

/* ================= SIDEBAR LABEL ================= */

section[data-testid="stSidebar"] label {
    color: #00ffff !important;
    font-size: 18px;
    font-weight: bold;
}

/* ================= SIDEBAR SELECTBOX ================= */

section[data-testid="stSidebar"] .stSelectbox div[data-baseweb="select"] {
    background: white !important;
    border: 2px solid cyan;
    border-radius: 12px;
}

/* ================= LOGIN / REGISTER TEXT ================= */

section[data-testid="stSidebar"] .stSelectbox div[data-baseweb="select"] span {
    color: black !important;
    font-weight: bold;
    font-size: 16px;
}

/* Dropdown Items */

div[role="listbox"] ul li {
    color: black !important;
    background: white !important;
}
/* ================= GLOBAL TEXT COLORS ================= */

/* Main Page Text */

body,
p,
div {
    color: blue;
    font-weight: 500;
}

/* Labels */

label {
    color: #00ffff !important;
    font-weight: bold;
}

/* Small Text / Span */

span {
    color: #ffcc00 !important;
}

/* Paragraph Text */

p {
    color: #dddddd;
}

/* Sidebar Text */

section[data-testid="stSidebar"] * {
    color: black !important;
}

/* Login/Register Dropdown Text */

section[data-testid="stSidebar"] .stSelectbox div[data-baseweb="select"] span {
    color: black !important;
    font-weight: bold;
}

/* Headers */

h1 {
    color: gold !important;
}

h2 {
    color: cyan !important;
}

h3 {
    color: #00ff99 !important;
}


/* ================= TEXT INPUT ================= */

.stTextInput>div>div>input {
    background: rgba(15,15,15,0.85);
    color: white !important;
    border: 2px solid cyan;
    border-radius: 14px;
    padding: 12px;
    font-size: 16px;
}

/* Placeholder */

.stTextInput input::placeholder {
    color: #bbbbbb;
}

/* Focus Effect */

.stTextInput>div>div>input:focus {
    border: 2px solid #00ffff;
    box-shadow: 0px 0px 15px cyan;
}

/* ================= SELECTBOX ================= */

.stSelectbox div[data-baseweb="select"] {
    border-radius: 12px;
    border: 2px solid cyan;
}

/* ================= NUMBER INPUT ================= */

.stNumberInput input {
    background: rgba(15,15,15,0.85);
    color: white !important;
    border: 2px solid cyan;
    border-radius: 12px;
}

/* ================= BUTTONS ================= */

.stButton>button {
    background: linear-gradient(45deg, #00ffff, #0066ff);
    color: white;
    border-radius: 14px;
    border: none;
    height: 3em;
    font-size: 16px;
    font-weight: bold;
    transition: 0.3s;
}

.stButton>button:hover {
    transform: scale(1.03);
    box-shadow: 0px 0px 20px cyan;
}

/* ================= DATAFRAME ================= */

[data-testid="stDataFrame"] {
    background: rgba(20,20,20,0.75);
    border-radius: 14px;
    border: 1px solid cyan;
}

/* ================= SCROLLBAR ================= */

::-webkit-scrollbar {
    width: 10px;
}

::-webkit-scrollbar-thumb {
    background: cyan;
    border-radius: 10px;
}

::-webkit-scrollbar-track {
    background: black;
}

</style>
"""

st.markdown(page_bg, unsafe_allow_html=True)

# ---------------- DATABASE ---------------- #

conn = sqlite3.connect(
    "final.db",
    check_same_thread=False
)

cursor = conn.cursor()

# ---------------- USERS TABLE ---------------- #

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT
)
""")

# ---------------- USER TABLES ---------------- #

cursor.execute("""
CREATE TABLE IF NOT EXISTS user_tables (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    table_name TEXT
)
""")

conn.commit()

# ---------------- SECURITY ---------------- #

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def safe_name(name):
    return re.sub(r'[^a-zA-Z0-9_]', '', name)

# ---------------- AUTH ---------------- #

def register_user(username, password):

    try:

        hashed = hash_password(password)

        cursor.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            (username, hashed)
        )

        conn.commit()

        return True

    except:

        return False

def login_user(username, password):

    hashed = hash_password(password)

    cursor.execute(
        "SELECT * FROM users WHERE username=? AND password=?",
        (username, hashed)
    )

    return cursor.fetchone()

# ---------------- TABLE FUNCTIONS ---------------- #

def create_table(username, table_name, columns):

    table_name = safe_name(table_name)

    full_table = f"{username}_{table_name}"

    column_query = ", ".join(
        [f"{safe_name(col)} TEXT" for col in columns]
    )

    cursor.execute(
        "INSERT INTO user_tables (username, table_name) VALUES (?, ?)",
        (username, table_name)
    )

    cursor.execute(f'''
    CREATE TABLE IF NOT EXISTS {full_table} (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        {column_query}
    )
    ''')

    conn.commit()

# insert row

def insert_data(username, table_name, data_dict):

    table_name = safe_name(table_name)

    full_table = f"{username}_{table_name}"

    columns = ", ".join(data_dict.keys())

    placeholders = ", ".join(["?"] * len(data_dict))

    values = list(data_dict.values())

    cursor.execute(
        f"INSERT INTO {full_table} ({columns}) VALUES ({placeholders})",
        values
    )

    conn.commit()

# get data

def get_data(username, table_name):

    table_name = safe_name(table_name)

    full_table = f"{username}_{table_name}"

    cursor.execute(f"SELECT * FROM {full_table}")

    return cursor.fetchall()

# get columns

def get_columns(username, table_name):

    table_name = safe_name(table_name)

    full_table = f"{username}_{table_name}"

    cursor.execute(
        f"PRAGMA table_info({full_table})"
    )

    cols = cursor.fetchall()

    return [
        col[1]
        for col in cols
        if col[1] != "id"
    ]

# update row

def update_data(username, table_name, row_id, column_name, new_value):

    table_name = safe_name(table_name)

    full_table = f"{username}_{table_name}"

    column_name = safe_name(column_name)

    cursor.execute(
        f"UPDATE {full_table} SET {column_name}=? WHERE id=?",
        (new_value, row_id)
    )

    conn.commit()

# delete row

def delete_data(username, table_name, row_id):

    table_name = safe_name(table_name)

    full_table = f"{username}_{table_name}"

    cursor.execute(
        f"DELETE FROM {full_table} WHERE id=?",
        (row_id,)
    )

    conn.commit()

# get user tables

def get_user_tables(username):

    cursor.execute(
        "SELECT table_name FROM user_tables WHERE username=?",
        (username,)
    )

    return [x[0] for x in cursor.fetchall()]

# ---------------- SESSION ---------------- #

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "username" not in st.session_state:
    st.session_state.username = ""

# ---------------- UI ---------------- #

st.markdown(
    """
    <h1 style='text-align:center;color:gold;'>
    SHUBHAM PVT LTD
    </h1>

    <h3 style='text-align:center;'>
    Data Manager PRO 🔥
    </h3>

    <hr>
    """,
    unsafe_allow_html=True
)

menu = ["Login", "Register"]

choice = st.sidebar.selectbox(
    "Menu",
    menu
)

# ---------------- REGISTER ---------------- #

if choice == "Register":

    st.subheader("Create Account")

    u = st.text_input("Username")

    p = st.text_input(
        "Password",
        type="password"
    )

    if st.button("Register"):

        if u and p:

            if register_user(u, p):
                st.success("Account Created Successfully ✅")
            else:
                st.error("Username already exists ❌")

        else:
            st.warning("Enter all fields")

# ---------------- LOGIN ---------------- #

elif choice == "Login":

    if not st.session_state.logged_in:

        st.subheader("Login")

        u = st.text_input("Username")

        p = st.text_input(
            "Password",
            type="password"
        )

        if st.button("Login"):

            user = login_user(u, p)

            if user:

                st.session_state.logged_in = True
                st.session_state.username = u

                st.rerun()

            else:

                st.error("Invalid Credentials ❌")

    else:

        user = st.session_state.username

        st.success(f"Welcome {user} 🎉")

        st.subheader("📊 Dashboard")

        # CREATE TABLE

        new_table = st.text_input(
            "New Table Name"
        )

        column_input = st.text_input(
            "Columns (comma separated)"
        )

        if st.button("Create Table"):

            if new_table and column_input:

                columns = [
                    col.strip()
                    for col in column_input.split(",")
                ]

                create_table(
                    user,
                    new_table,
                    columns
                )

                st.success("Table Created ✅")

            else:

                st.warning(
                    "Enter table and columns"
                )

        # TABLE LIST

        tables = get_user_tables(user)

        if tables:

            selected = st.selectbox(
                "Select Table",
                tables
            )

            columns = get_columns(
                user,
                selected
            )

            # ADD ROW

            st.subheader("➕ Add Row")

            row_data = {}

            for col in columns:

                row_data[col] = st.text_input(
                    f"Enter {col}",
                    key=f"add_{col}"
                )

            if st.button("Add Data"):

                insert_data(
                    user,
                    selected,
                    row_data
                )

                st.success("Row Added ✅")

            # SHOW DATA

            st.subheader("📋 Table Data")

            data = get_data(user, selected)

            if data:

                df = pd.DataFrame(
                    data,
                    columns=["ID"] + columns
                )

                st.dataframe(
                    df,
                    use_container_width=True
                )

            else:

                st.info("No Data Available")

            # UPDATE DATA

            st.subheader("✏️ Update Data")

            update_id = st.number_input(
                "Row ID",
                min_value=1,
                step=1
            )

            update_column = st.selectbox(
                "Column",
                columns,
                key="update_col"
            )

            update_value = st.text_input(
                "New Value"
            )

            if st.button("Update Data"):

                update_data(
                    user,
                    selected,
                    update_id,
                    update_column,
                    update_value
                )

                st.success("Data Updated ✅")

            # DELETE DATA

            st.subheader("🗑️ Delete Row")

            delete_id = st.number_input(
                "Enter Row ID To Delete",
                min_value=1,
                step=1,
                key="delete"
            )

            if st.button("Delete Data"):

                delete_data(
                    user,
                    selected,
                    delete_id
                )

                st.success("Row Deleted ✅")

        else:

            st.info("No Tables Yet")

        # LOGOUT

        if st.button("Logout"):

            st.session_state.logged_in = False
            st.session_state.username = ""

            st.rerun()