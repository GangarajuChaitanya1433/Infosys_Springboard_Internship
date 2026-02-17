import streamlit as st
import time
from export_utils import text_to_speech
from database import create_tables, get_connection
from auth import register_user, login_user, logout
from preprocessing import clean_text, chunk_text
from summarizer import generate_summary
from pdf_utils import extract_text_from_pdf

# ---------- INITIALIZE ----------
create_tables()

if "view" not in st.session_state:
    st.session_state.view = "landing"
if "user" not in st.session_state:
    st.session_state.user = None

# ---------- PAGE CONFIG ----------
st.set_page_config(page_title="BookFlix AI", page_icon="📕", layout="wide")

# ---------- PREMIUM REACT-STYLE CSS INJECTION ----------
# This block meticulously replicates the styling from your React code snippet
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap');

    /* BASE RESET & DYNAMIC MESH BACKGROUND */
    .stApp {
        background: #000 !important;
        font-family: 'Inter', sans-serif !important;
        color: white !important;
    }

    /* Mesh Gradient & Grid Pattern (Replica of MeshGradientBackground & GridPattern) */
    .stApp::before {
        content: "";
        position: fixed;
        inset: 0;
        z-index: -2;
        background: 
            radial-gradient(circle at 20% 50%, rgba(99, 102, 241, 0.15) 0%, transparent 50%),
            radial-gradient(circle at 80% 50%, rgba(168, 85, 247, 0.15) 0%, transparent 50%),
            radial-gradient(circle at 50% 80%, rgba(236, 72, 153, 0.15) 0%, transparent 50%);
        background-color: #000;
    }

    .stApp::after {
        content: "";
        position: fixed;
        inset: 0;
        z-index: -1;
        background-image: linear-gradient(to right, #ffffff05 1px, transparent 1px),
                          linear-gradient(to bottom, #ffffff05 1px, transparent 1px);
        background-size: 4rem 4rem;
        mask-image: radial-gradient(ellipse 80% 50% at 50% 0%, #000, transparent);
        pointer-events: none;
    }

    /* TYPING TEXT ANIMATION */
    .typing-text::after {
        content: "|";
        color: #6366f1;
        animation: blink 0.7s infinite;
    }
    @keyframes blink { 0%, 100% { opacity: 1; } 50% { opacity: 0; } }

    /* HERO BADGE */
    .hero-badge {
        display: inline-flex;
        padding: 8px 16px;
        background: rgba(255,255,255,0.05);
        border: 1px solid rgba(255,255,255,0.1);
        border-radius: 9999px;
        color: #818cf8;
        font-size: 14px;
        margin-bottom: 2rem;
        animation: float 3s ease-in-out infinite;
    }

    /* LOGO MARQUEE (Replica of LogoMarquee) */
    @keyframes marquee { 0% { transform: translateX(0); } 100% { transform: translateX(-50%); } }
    .marquee { display: flex; overflow: hidden; gap: 2rem; padding: 4rem 0; }
    .marquee-content { display: flex; gap: 2rem; animation: marquee 25s linear infinite; }
    .marquee-item {
        background: rgba(255,255,255,0.03);
        border: 1px solid rgba(255,255,255,0.1);
        padding: 12px 24px;
        border-radius: 12px;
        white-space: nowrap;
        font-weight: 600;
        color: #9ca3af;
    }

    /* BENTO & PRICING CARDS (Glassmorphism) */
    .bento-card {
        background: rgba(255, 255, 255, 0.02);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 24px;
        padding: 2rem;
        backdrop-filter: blur(12px);
        transition: all 0.3s ease;
    }
    .bento-card:hover {
        border-color: #6366f1;
        background: rgba(99, 102, 241, 0.05);
        transform: translateY(-10px);
    }

    /* THE FLYING BOOKS ANIMATION (Replica of BooksAnalysisAnimation) */
    .books-container {
        height: 500px;
        position: relative;
        display: flex;
        justify-content: center;
        align-items: center;
        margin: 4rem 0;
    }
    .person-center {
        width: 140px;
        height: 140px;
        background: linear-gradient(135deg, #6366f1, #a855f7);
        border-radius: 50%;
        display: flex;
        justify-content: center;
        align-items: center;
        font-size: 60px;
        z-index: 10;
        box-shadow: 0 0 60px rgba(99, 102, 241, 0.4);
    }
    @keyframes orbit {
        from { transform: rotate(0deg) translateX(180px) rotate(0deg); }
        to { transform: rotate(360deg) translateX(180px) rotate(-360deg); }
    }
    .orbit-book {
        position: absolute;
        width: 70px;
        height: 90px;
        background: #1e1e1e;
        border: 1px solid #333;
        border-radius: 6px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 10px;
        font-weight: 800;
        text-align: center;
        animation: orbit 10s linear infinite;
    }

    /* BUTTONS STYLING */
    div.stButton > button {
        background: linear-gradient(to right, #4f46e5, #9333ea) !important;
        color: white !important;
        border: none !important;
        padding: 14px 40px !important;
        border-radius: 12px !important;
        font-weight: 700 !important;
        box-shadow: 0 10px 20px rgba(79, 70, 229, 0.3) !important;
        transition: 0.3s !important;
    }
    div.stButton > button:hover { transform: scale(1.05) !important; }

    /* FOOTER */
    .premium-footer {
        border-top: 1px solid rgba(255,255,255,0.1);
        padding: 3rem 0;
        margin-top: 5rem;
        text-align: center;
        color: #6b7280;
    }
</style>
""", unsafe_allow_html=True)

# ================= VIEW 1: THE LANDING VIEW =================
if st.session_state.view == "landing":
    
    # Hero Section
    st.markdown("""
        <div style="text-align: center; padding-top: 80px;">
            <div class="hero-badge">✨ Powered by Advanced AI • Join 10K+ Users</div>
            <h1 style="font-size: clamp(3rem, 7vw, 5.5rem); font-weight: 800; margin-bottom: 20px; line-height:1.1;">
                Transform Books Into <br/><span class="typing-text" style="background: linear-gradient(to right, #fff, #818cf8, #c084fc); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">Intelligent Summaries</span>
            </h1>
            <p style="font-size: 20px; color: #9ca3af; max-width: 800px; margin: 0 auto 40px auto;">
                Extract key insights from any book in seconds with our AI-powered summarization platform. 
                <span style="color: #818cf8; font-weight: 600;">Save 10+ hours every week.</span>
            </p>
        </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 0.4, 1])
    with col2:
        if st.button("Start Free Trial"):
            st.session_state.view = "auth"
            st.rerun()

    # The Flying Books Components
    st.markdown("""
        <div class="books-container">
            <div class="person-center">👤</div>
            <div class="orbit-book" style="animation-delay: -0s; background: #6366f1;">AI RESEARCH</div>
            <div class="orbit-book" style="animation-delay: -2.5s; background: #a855f7;">DATA SCI</div>
            <div class="orbit-book" style="animation-delay: -5s; background: #ec4899;">MACHINE L</div>
            <div class="orbit-book" style="animation-delay: -7.5s; background: #22c55e;">DEEP L</div>
        </div>
    """, unsafe_allow_html=True)

    # Logo Marquee
    st.markdown("""
        <p style="text-align:center; color:#4b5563; text-transform:uppercase; letter-spacing:2px; font-size:12px;">Trusted by thousands of</p>
        <div class="marquee">
            <div class="marquee-content">
                <div class="marquee-item">👤 Students</div><div class="marquee-item">🔍 Researchers</div>
                <div class="marquee-item">💼 Professionals</div><div class="marquee-item">📚 Book Lovers</div>
                <div class="marquee-item">🎓 Educators</div><div class="marquee-item">✍️ Writers</div>
                <div class="marquee-item">👤 Students</div><div class="marquee-item">🔍 Researchers</div>
                <div class="marquee-item">💼 Professionals</div>
            </div>
        </div>
    """, unsafe_allow_html=True)

    # Bento Grid
    st.markdown("<h2 style='text-align:center; margin-top:80px;'>Everything You Need</h2>", unsafe_allow_html=True)
    f1, f2, f3 = st.columns(3)
    with f1:
        st.markdown('<div class="bento-card"><h3>⚡ Lightning Fast</h3><p>Process entire books in seconds using our neural core.</p></div>', unsafe_allow_html=True)
    with f2:
        st.markdown('<div class="bento-card"><h3>🧠 AI-Powered</h3><p>Advanced NLP algorithms that understand complex context.</p></div>', unsafe_allow_html=True)
    with f3:
        st.markdown('<div class="bento-card"><h3>🔒 Secure</h3><p>Your documents are encrypted and strictly private.</p></div>', unsafe_allow_html=True)

    # Pricing (Converted from PricingSection)
    st.markdown("<h2 style='text-align:center; margin-top:100px;'>Simple Pricing</h2>", unsafe_allow_html=True)
    p1, p2, p3 = st.columns(3)
    p1.markdown('<div class="bento-card"><h4>Free</h4><h1>$0</h1><p>5 Summaries/mo</p></div>', unsafe_allow_html=True)
    p2.markdown('<div class="bento-card" style="border-color:#6366f1;"><h4>Pro</h4><h1>$19</h1><p>Unlimited Access</p></div>', unsafe_allow_html=True)
    p3.markdown('<div class="bento-card"><h4>Team</h4><h1>$49</h1><p>Workspace Access</p></div>', unsafe_allow_html=True)

    st.markdown("""<div class="premium-footer">© 2026 BookMind AI. Built for Chaitanya.</div>""", unsafe_allow_html=True)
    st.stop()

# ================= VIEW 2: AUTH (Login/Registration) =================
elif st.session_state.view == "auth" and st.session_state.user is None:
    st.markdown("<div style='height:100px'></div>", unsafe_allow_html=True)
    col_a, col_b = st.columns([1, 1.2])
    
    with col_a:
        st.markdown("<h1 style='font-size:4rem;'>Join the<br/><span style='color:#6366f1'>Modern Library</span></h1>", unsafe_allow_html=True)
        if st.button("← Back to Home"):
            st.session_state.view = "landing"
            st.rerun()

    with col_b:
        mode = st.radio("Auth", ["Login", "Register"], horizontal=True, label_visibility="collapsed")
        
        if mode == "Login":
            u = st.text_input("Username")
            p = st.text_input("Password", type="password")
            if st.button("Sign In"):
                role = login_user(u, p)
                if role:
                    st.session_state.user, st.session_state.role, st.session_state.view = u, role, "app"
                    st.rerun()
                else: st.error("Wrong credentials")
        else:
            u_r = st.text_input("New Username")
            e_r = st.text_input("Email")
            p_r = st.text_input("Create Password", type="password")
            r_r = st.selectbox("Role", ["user", "admin"])
            if st.button("Register Now"):
                if register_user(u_r, e_r, "N/A", "N/A", p_r, r_r): st.success("Created! Now Login.")
                else: st.error("Error creating account")
    st.stop()

# ================= VIEW 3: THE MAIN APP =================
elif st.session_state.user:
    
    # Premium Sticky Navbar
    st.markdown(f"""
        <div style="display:flex; justify-content:space-between; align-items:center; padding: 1rem 5%; background: rgba(0,0,0,0.8); border-bottom: 1px solid rgba(255,255,255,0.1); position: sticky; top:0; z-index:999; backdrop-filter:blur(15px);">
            <div style="font-weight: 900; font-size: 24px; color: #6366f1;">BOOKFLIX</div>
            <div style="font-size:14px; color:#9ca3af;">👤 {st.session_state.user}</div>
        </div>
    """, unsafe_allow_html=True)

    with st.sidebar:
        page = st.radio("Menu", ["Dashboard", "Summarizer", "Library", "About"])
        st.markdown("---")
        if st.button("Logout"):
            logout()
            st.session_state.view = "landing"
            st.rerun()

    if page == "Summarizer":
        st.subheader("📘 AI Summarization")
        bt = st.text_input("Book Title")
        ba = st.text_input("Author")
        pdf = st.file_uploader("Upload PDF", type=["pdf"])
        txt = st.text_area("Or Paste Text")

        if st.button("✨ Generate AI Summary"):
            with st.status("Analyzing content...", expanded=True):
                time.sleep(2)
                if pdf: txt = extract_text_from_pdf(pdf)
                summary = generate_summary(chunk_text(clean_text(txt)))
            
            st.success("Analysis Ready!")
            st.write(summary)

            # DB Logic
            conn = get_connection(); cur = conn.cursor()
            cur.execute("INSERT INTO books(title,author,content,uploaded_by,uploaded_at) VALUES(?,?,?,?,datetime('now'))", (bt, ba, txt, st.session_state.user))
            cur.execute("INSERT INTO summaries(book_id,summary,generated_at) VALUES(?,?,datetime('now'))", (cur.lastrowid, summary))
            conn.commit(); conn.close()
            
            audio = text_to_speech(summary)
            if audio: st.audio(audio)

    elif page == "Library":
        st.subheader("📚 Your Personal Vault")
        conn = get_connection(); cur = conn.cursor()
        rows = cur.execute("SELECT b.title, b.author, s.summary FROM books b JOIN summaries s ON b.id=s.book_id WHERE b.uploaded_by=?", (st.session_state.user,)).fetchall()
        conn.close()
        for t, a, s in rows:
            with st.expander(f"📖 {t} - {a}"):
                st.write(s)
                if st.button(f"Generate Audio: {t}"): st.audio(text_to_speech(s))

    else:
        st.markdown("<h1>Dashboard</h1>", unsafe_allow_html=True)
        st.info("Start by summarizing a book to populate your insights!")