import streamlit as st
import sqlite3
import pandas as pd
import hashlib

# ---------------- DATABASE ---------------- #

conn = sqlite3.connect("final.db", check_same_thread=False)
cursor = conn.cursor()

# Users table
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT
)
""")

# Tables metadata (stores user tables)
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

# ---------------- FUNCTIONS ---------------- #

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

# Create user table
def create_table(username, table_name):
    cursor.execute(
        "INSERT INTO user_tables (username, table_name) VALUES (?, ?)",
        (username, table_name)
    )

    cursor.execute(f"""
    CREATE TABLE IF NOT EXISTS {username}_{table_name} (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        value TEXT
    )
    """)
    conn.commit()

# Insert data
def insert_data(username, table_name, value):
    cursor.execute(
        f"INSERT INTO {username}_{table_name} (value) VALUES (?)",
        (value,)
    )
    conn.commit()

# Fetch data
def get_data(username, table_name):
    cursor.execute(f"SELECT * FROM {username}_{table_name}")
    return cursor.fetchall()

# Get user tables
def get_user_tables(username):
    cursor.execute(
        "SELECT table_name FROM user_tables WHERE username=?",
        (username,)
    )
    return [t[0] for t in cursor.fetchall()]

# ---------------- SESSION ---------------- #

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "username" not in st.session_state:
    st.session_state.username = ""

# ---------------- UI ---------------- #

st.markdown("""
    <h1 style='text-align: center; color: gold;'>SHUBHAM PVT LTD</h1>
    <h3 style='text-align: center;'>Data Manager PRO 🔥</h3>
    <hr>
""", unsafe_allow_html=True)

menu = ["Login", "Register"]
choice = st.sidebar.selectbox("Menu", menu)

# -------- REGISTER -------- #
if choice == "Register":
    st.subheader("Create Account")

    u = st.text_input("Username")
    p = st.text_input("Password", type="password")

    if st.button("Register"):
        if register_user(u, p):
            st.success("Account Created ✅")
        else:
            st.error("Username already exists ❌")

# -------- LOGIN -------- #
elif choice == "Login":

    if not st.session_state.logged_in:
        st.subheader("Login")

        u = st.text_input("Username")
        p = st.text_input("Password", type="password")

        if st.button("Login"):
            if login_user(u, p):
                st.session_state.logged_in = True
                st.session_state.username = u
                st.rerun()
            else:
                st.error("Invalid Credentials ❌")

    else:
        user = st.session_state.username
        st.success(f"Welcome {user} 🎉")

        st.subheader("📊 Dashboard")

        # Create table
        new_table = st.text_input("New Table Name")

        if st.button("Create Table"):
            if new_table != "":
                create_table(user, new_table)
                st.success("Table Created ✅")

        # Show tables
        tables = get_user_tables(user)

        if tables:
            selected = st.selectbox("Select Table", tables)

            value = st.text_input("Enter Data")

            if st.button("Add Data"):
                insert_data(user, selected, value)
                st.success("Data Added ✅")

            if st.button("Show Data"):
                data = get_data(user, selected)
                df = pd.DataFrame(data, columns=["ID", "Value"])
                st.dataframe(df)

        else:
            st.info("No tables yet")

        # Logout
        if st.button("Logout"):
            st.session_state.logged_in = False
            st.session_state.username = ""
            st.rerun()