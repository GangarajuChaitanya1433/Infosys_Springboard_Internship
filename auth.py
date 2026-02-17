import streamlit as st
import hashlib
from database import get_connection

# ---------- PASSWORD HASH ----------
def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

# ---------- ENSURE ADMIN ----------
def ensure_admin():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT * FROM users WHERE role='admin'")
    admin = cur.fetchone()

    if not admin:
        cur.execute("""
        INSERT INTO users (username, password, role, email, gender, country)
        VALUES (?,?,?,?,?,?)
        """, (
            "admin",
            hash_password("admin123"),
            "admin",
            "admin@bookflix.com",
            "male",
            "India"
        ))
        conn.commit()

    conn.close()

# ---------- REGISTER ----------
def register_user(username, email, gender, country, password, role):
    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute("""
        INSERT INTO users (username, email, gender, country, password, role)
        VALUES (?,?,?,?,?,?)
        """, (
            username,
            email,
            gender,
            country,
            hash_password(password),
            role
        ))
        conn.commit()
        return True
    except:
        return False
    finally:
        conn.close()

# ---------- LOGIN ----------
def login_user(username, password):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        "SELECT password, role FROM users WHERE username=?",
        (username,)
    )
    data = cur.fetchone()
    conn.close()

    if not data:
        return None

    stored_hash, role = data
    if stored_hash == hash_password(password):
        return role

    return None

# ---------- LOGOUT ----------
def logout():
    st.session_state.clear()
