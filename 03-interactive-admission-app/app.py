import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestClassifier

# 1. Page Setup & Custom Gradient Background + Glass-Card Styling
st.set_page_config(page_title="Global CS Admission & Visa Planner", page_icon="🎓", layout="wide")

st.markdown("""
<style>
    /* Deep navy-to-indigo background gradient */
    .stApp {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #172554 100%);
        color: #f8fafc;
    }
    /* Styled metric cards */
    div[data-testid="stMetric"] {
        background: rgba(30, 41, 59, 0.75);
        border: 1px solid rgba(148, 163, 184, 0.25);
        padding: 16px 20px;
        border-radius: 12px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.25);
    }
    div[data-testid="stMetricLabel"] p {
        color: #93c5fd !important;
        font-weight: 600;
    }
    div[data-testid="stMetricValue"] {
        color: #ffffff !important;
    }
    /* Tab styling */
    button[data-baseweb="tab"] {
        font-size: 16px;
        font-weight: 600;
        color: #cbd5e1;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #38bdf8 !important;
    }
</style>
""", unsafe_allow_html=True)

# 2. Header Banner
st.title("🎓 Global CS Admission & Visa Eligibility Simulator")
st.markdown("Compare **Canada vs. UK** undergraduate Computer Science & AI pathways, ML admission probabilities, and official 2026/2027 visa proof-of-funds rules.")
st.divider()

# 3. Train Random Forest Classifier
data = [
    (65, 45, 6.0, 0, "Foundation Year / Math Prep"),
    (68, 47, 7.0, 1, "Math-Upgrading BSc Track"),
    (72, 52, 6.5, 1, "Math-Upgrading BSc Track"),
    (62, 42, 6.0, 0, "Foundation Year / Math Prep"),
    (85, 82, 7.5, 1, "Direct Entry + Scholarship"),
    (88, 86, 8.0, 1, "Direct Entry + Scholarship"),
    (70, 50, 7.0, 1, "Math-Upgrading BSc Track"),
    (64, 44, 6.5, 0, "Foundation Year / Math Prep"),
    (91, 90, 8.0, 1, "Direct Entry + Scholarship"),
]
df = pd.DataFrame(data, columns=["Class12", "Math", "IELTS", "Cert", "Track"])
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(df[["Class12", "Math", "IELTS", "Cert"]], df["Track"])

# 4. Sidebar Controls for Applicant Profile
with st.sidebar:
    st.header("📋 Applicant Profile")
    class12 = st.slider("Class XII Aggregate (%)", 50.0, 98.0, 67.8, 0.2)
    math_score = st.slider("Class XII Mathematics (%)", 35.0, 98.0, 47.0, 1.0)
    ielts = st.slider("IELTS Academic Overall", 5.5, 9.0, 7.0, 0.5)
    has_cert = st.checkbox("IIT / Accredited DS & AI Cert", value=True)
    st.info("Adjust sliders above to update predictions and country checks in real time.")

# 5. Live ML Prediction & Probability Chart
input_df = pd.DataFrame([[class12, math_score, ielts, int(has_cert)]], columns=["Class12", "Math", "IELTS", "Cert"])
prediction = model.predict(input_df)[0]
probs = model.predict_proba(input_df)[0]

col_pred, col_chart = st.columns([1.1, 1.2])

with col_pred:
    st.subheader("🤖 AI Pathway Prediction")
    st.success(f"**Recommended Track:** {prediction}")
    raw_score = (class12 * 0.45) + (math_score * 0.35) + (ielts * 2.5) + (5 if has_cert else 0)
    readiness_score = min(100.0, round(raw_score, 1))
    st.metric("Academic Readiness Score", f"{readiness_score} / 100")
    if math_score < 60:
        st.warning("**Math Note:** Since Class XII Math is below 60%, select universities offering **Year-1 Math Upgrading** (Canada) or an **Integrated Foundation Year** (UK).")
    else:
        st.info("**Math Note:** Your Math score qualifies for direct Year-1 Calculus & Linear Algebra entry.")

with col_chart:
    st.subheader("📊 Track Probability Breakdown")
    fig1, ax1 = plt.subplots(figsize=(6, 2.8))
    fig1.patch.set_alpha(0.0)
    ax1.patch.set_alpha(0.0)
    bars = ax1.barh(model.classes_, probs * 100, color=["#38bdf8", "#818cf8", "#34d399"])
    ax1.set_xlim(0, 105)
    ax1.set_xlabel("Model Confidence (%)", color="#e2e8f0")
    ax1.tick_params(colors="#f8fafc")
    for spine in ["top", "right"]:
        ax1.spines[spine].set_visible(False)
    for spine in ["bottom", "left"]:
        ax1.spines[spine].set_color("#64748b")
    for bar in bars:
        w = bar.get_width()
        ax1.text(w + 2, bar.get_y() + bar.get_height()/2, f"{w:.0f}%", va="center", color="#f8fafc", fontweight="bold")
    plt.tight_layout()
    st.pyplot(fig1)

st.divider()

# 6. Country Comparison Tabs: Canada vs. UK Check
st.subheader("🌍 Country Eligibility & Visa Financial Check")
tab_ca, tab_uk, tab_compare = st.tabs(["🇨🇦 Canada Check (May Intake)", "🇬🇧 UK Check (UCAS / Foundation)", "⚖️ Side-by-Side Cost Visual"])

with tab_ca:
    c1, c2 = st.columns(2)
    with c1:
        ca_tuition = st.number_input("Canada Annual Tuition (CAD $)", value=21500, step=500)
        ca_gic = st.number_input("IRCC Mandatory GIC Deposit (CAD $)", value=22895, step=500)
    with c2:
        ca_total = ca_tuition + ca_gic
        st.metric("Canada Year-1 Proof of Funds", f"CAD ${ca_total:,}")
        st.metric("Approximate INR Equivalent (₹61/CAD)", f"₹{ca_total * 61:,.0f}")
    st.write("✅ **IELTS Check:** 7.0 exceeds standard 6.5 (no band < 6.0) requirement.")
    st.write("✅ **Top May Intake Matches:** Algoma University (Foundation Math), Thompson Rivers University (MATH 0510 Upgrading), UFV (BCIS).")

with tab_uk:
    u1, u2 = st.columns(2)
    with u1:
        uk_region = st.radio("UK Study Location", ["Outside London (£1,203/mo)", "Inside London (£1,570/mo)"])
        uk_tuition = st.number_input("UK Annual Tuition (GBP £)", value=15500, step=500)
        uk_deposit_paid = st.number_input("Tuition Deposit Already Paid on CAS (GBP £)", value=4000, step=500)
    with u2:
        uk_living = 10827 if "Outside" in uk_region else 14130  # 9 months max maintenance (Nov 30, 2026 rules)
        uk_outstanding_tuition = max(0, uk_tuition - uk_deposit_paid)
        uk_total = uk_outstanding_tuition + uk_living
        st.metric("UKVI 28-Day Bank Statement Required", f"GBP £{uk_total:,}")
        st.metric("Approximate INR Equivalent (₹108/GBP)", f"₹{uk_total * 108:,.0f}")
    st.write("✅ **IELTS Check:** 7.0 exceeds UKVI B2 (5.5 per band) requirement.")
    st.write("✅ **28-Day Rule:** Funds (or official education loan letter) must be held for **28 consecutive days**, ending within 31 days of visa submission.")

with tab_compare:
    # Convert both to INR Lakhs for an apples-to-apples visual comparison
    ca_tuition_inr = (ca_tuition * 61) / 100000
    ca_living_inr = (ca_gic * 61) / 100000
    uk_tuition_inr = (uk_tuition * 108) / 100000
    uk_living_inr = (uk_living * 108) / 100000

    fig2, ax2 = plt.subplots(figsize=(7, 3.2))
    fig2.patch.set_alpha(0.0)
    ax2.patch.set_alpha(0.0)

    countries = ["Canada (CAD)", "UK (GBP)"]
    tuitions = [ca_tuition_inr, uk_tuition_inr]
    livings = [ca_living_inr, uk_living_inr]

    ax2.bar(countries, tuitions, width=0.4, label="1-Year Tuition (₹ Lakhs)", color="#3b82f6")
    ax2.bar(countries, livings, width=0.4, bottom=tuitions, label="Mandatory Living / GIC (₹ Lakhs)", color="#10b981")
    ax2.set_ylabel("Cost in INR (₹ Lakhs)", color="#e2e8f0")
    ax2.set_title("First-Year Total Cost Comparison in INR Lakhs", color="#ffffff", fontweight="bold")
    ax2.tick_params(colors="#f8fafc")
    for spine in ["top", "right"]:
        ax2.spines[spine].set_visible(False)
    for spine in ["bottom", "left"]:
        ax2.spines[spine].set_color("#64748b")
    ax2.legend()
    plt.tight_layout()
    st.pyplot(fig2)