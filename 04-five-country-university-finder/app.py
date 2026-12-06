import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# 1. Page Setup & Dark Glass-Card Styling
st.set_page_config(page_title="5-Country CS & AI University Finder", page_icon="🌏", layout="wide")

st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #090d16 0%, #111827 55%, #1e1b4b 100%);
        color: #f8fafc;
    }
    div[data-testid="stMetric"] {
        background: rgba(30, 41, 59, 0.8);
        border: 1px solid rgba(148, 163, 184, 0.25);
        padding: 16px 20px;
        border-radius: 12px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
    }
    div[data-testid="stMetricLabel"] p {
        color: #93c5fd !important;
        font-weight: 600;
    }
    div[data-testid="stMetricValue"] {
        color: #ffffff !important;
    }
</style>
""", unsafe_allow_html=True)

# 2. Header
st.title("🌏 Top-5 Country University & Visa Eligibility Engine")
st.markdown("Select among **Canada, USA, UK, Australia, and New Zealand** to check visa eligibility, explore every admission pathway (Direct, Math-Upgrading, Foundation, or Diploma-to-Degree), and compare tuition + living expenses.")
st.divider()

# 3. Sidebar: Applicant Profile & Country Selector
with st.sidebar:
    st.header("🎯 1. Select Target Country")
    selected_country = st.selectbox(
        "Destination Country",
        ["Canada", "USA", "UK", "Australia", "New Zealand"]
    )

    st.header("📋 2. Your Academic Profile")
    class12_pct = st.slider("Class XII Aggregate (%)", 50.0, 98.0, 67.8, 0.2)
    math_pct = st.slider("Class XII Mathematics (%)", 35.0, 98.0, 47.0, 1.0)
    ielts_score = st.slider("IELTS Academic Overall", 5.0, 9.0, 7.0, 0.5)
    has_cert = st.checkbox("IIT / Accredited DS & AI Certificate", value=True)
    max_budget_inr = st.slider("Max Annual Budget (INR Lakhs)", 15, 65, 35, 1)

# 4. Country-Specific Visa & Proof-of-Funds Rules (2026/2027 Benchmarks)
visa_rules = {
    "Canada": {
        "currency": "CAD $",
        "fx_inr": 61,
        "min_ielts": 6.0,
        "living_req": 22895,
        "living_label": "IRCC Mandatory GIC (CAD $22,895/yr)",
        "visa_fee": "CAD $150 (Study Permit) + PAL Required",
        "work_rights": "Up to 24 hrs/week off-campus during term; full-time in breaks",
        "intakes": "January, May (Spring/Summer), September"
    },
    "USA": {
        "currency": "USD $",
        "fx_inr": 85,
        "min_ielts": 6.0,
        "living_req": 16000,
        "living_label": "I-20 Estimated Living & Insurance (~USD $16,000/yr)",
        "visa_fee": "USD $185 (F-1 MRV) + USD $350 (SEVIS I-901)",
        "work_rights": "Up to 20 hrs/week on-campus; 3-Year STEM OPT after BSc",
        "intakes": "January (Spring), May (Summer), August/September (Fall)"
    },
    "UK": {
        "currency": "GBP £",
        "fx_inr": 108,
        "min_ielts": 5.5,
        "living_req": 10827,
        "living_label": "UKVI Maintenance (£1,203/mo × 9 mos Outside London; £14,130 London)",
        "visa_fee": "GBP £490 (Student Visa) + IHS Health Surcharge",
        "work_rights": "Up to 20 hrs/week during term; 2-Year Graduate Route PSW",
        "intakes": "January, May/Summer (Selected), September"
    },
    "Australia": {
        "currency": "AUD $",
        "fx_inr": 56,
        "min_ielts": 6.0,
        "living_req": 29710,
        "living_label": "Home Affairs 12-Month Living Benchmark (AUD $29,710/yr)",
        "visa_fee": "AUD $2,500 (Subclass 500 Student Visa)",
        "work_rights": "Up to 48 hrs/fortnight during study sessions",
        "intakes": "February, July, November"
    },
    "New Zealand": {
        "currency": "NZD $",
        "fx_inr": 51,
        "min_ielts": 6.0,
        "living_req": 20000,
        "living_label": "INZ Tertiary Maintenance / FTS (NZD $20,000/yr)",
        "visa_fee": "NZD $850+ (Fee Paying Student Visa)",
        "work_rights": "Up to 25 hrs/week during term; up to 3-Year PSW",
        "intakes": "February, July, November"
    }
}

# 5. University Database Across All 5 Countries (All Pathways Included)
universities_data = [
    # CANADA
    {"Country": "Canada", "University": "Algoma University", "Program": "BSc Computer Science",
     "Pathway": "Year-1 Foundation Math Upgrading", "Min_Class12": 65, "Min_Math": 45, "Min_IELTS": 6.0,
     "Tuition_Local": 21500, "Living_Local": 22895, "Intakes": "Jan, May, Sep"},
    {"Country": "Canada", "University": "Thompson Rivers University", "Program": "BSc Computing Science",
     "Pathway": "MATH 0510 Pre-Calculus Upgrading", "Min_Class12": 60, "Min_Math": 40, "Min_IELTS": 6.5,
     "Tuition_Local": 22800, "Living_Local": 22895, "Intakes": "Jan, May, Sep"},
    {"Country": "Canada", "University": "University of the Fraser Valley", "Program": "Bachelor of Computer Info Systems (BCIS)",
     "Pathway": "Applied IT Track (Flexible Math)", "Min_Class12": 65, "Min_Math": 45, "Min_IELTS": 6.5,
     "Tuition_Local": 20500, "Living_Local": 22895, "Intakes": "Jan, May, Sep"},
    {"Country": "Canada", "University": "Conestoga College (Polytechnic)", "Program": "Bachelor of Data Science & AI (Co-op)",
     "Pathway": "Direct / Bridging Math Track", "Min_Class12": 65, "Min_Math": 50, "Min_IELTS": 6.5,
     "Tuition_Local": 17000, "Living_Local": 22895, "Intakes": "Jan, May, Sep"},
    {"Country": "Canada", "University": "University of Regina", "Program": "BSc Computer Science",
     "Pathway": "Qualifying Math Pathway", "Min_Class12": 65, "Min_Math": 45, "Min_IELTS": 6.5,
     "Tuition_Local": 18500, "Living_Local": 22895, "Intakes": "Jan, May, Sep"},

    # USA
    {"Country": "USA", "University": "Arizona State University (ASU)", "Program": "BS Computer Science / Data Science",
     "Pathway": "ASU Global Launch / Earned Admission", "Min_Class12": 65, "Min_Math": 45, "Min_IELTS": 6.0,
     "Tuition_Local": 34500, "Living_Local": 16500, "Intakes": "Jan, May, Aug"},
    {"Country": "USA", "University": "University of North Texas (UNT)", "Program": "BS Information Technology / CS",
     "Pathway": "Direct Entry + College Algebra Placement", "Min_Class12": 65, "Min_Math": 45, "Min_IELTS": 6.0,
     "Tuition_Local": 21800, "Living_Local": 14500, "Intakes": "Jan, May, Aug"},
    {"Country": "USA", "University": "Wichita State University", "Program": "BS Computer Science",
     "Pathway": "Direct Entry + Pre-Calculus Track", "Min_Class12": 60, "Min_Math": 40, "Min_IELTS": 6.0,
     "Tuition_Local": 18500, "Living_Local": 13500, "Intakes": "Jan, May, Aug"},
    {"Country": "USA", "University": "Colorado State University (INTO)", "Program": "BS Computer Science (AI & ML)",
     "Pathway": "International Year One Pathway", "Min_Class12": 60, "Min_Math": 45, "Min_IELTS": 5.5,
     "Tuition_Local": 33000, "Living_Local": 16000, "Intakes": "Jan, May, Aug"},

    # UK
    {"Country": "UK", "University": "University of Hertfordshire", "Program": "BSc (Hons) Computer Science (AI)",
     "Pathway": "4-Year Integrated Foundation Year", "Min_Class12": 55, "Min_Math": 40, "Min_IELTS": 6.0,
     "Tuition_Local": 15500, "Living_Local": 10827, "Intakes": "Jan, May, Sep"},
    {"Country": "UK", "University": "University of East London (UEL)", "Program": "BSc (Hons) Data Science & AI",
     "Pathway": "Extended Degree with Foundation Year", "Min_Class12": 55, "Min_Math": 40, "Min_IELTS": 5.5,
     "Tuition_Local": 14800, "Living_Local": 14130, "Intakes": "Jan, May, Sep"},
    {"Country": "UK", "University": "De Montfort University", "Program": "BSc (Hons) Artificial Intelligence",
     "Pathway": "International Year Zero (DMUIC)", "Min_Class12": 55, "Min_Math": 40, "Min_IELTS": 5.5,
     "Tuition_Local": 15750, "Living_Local": 10827, "Intakes": "Jan, Apr/May, Sep"},
    {"Country": "UK", "University": "Coventry University", "Program": "BSc (Hons) Computer Science",
     "Pathway": "Foundation Year / Direct Entry", "Min_Class12": 60, "Min_Math": 45, "Min_IELTS": 6.0,
     "Tuition_Local": 16800, "Living_Local": 10827, "Intakes": "Jan, May, Sep"},

    # AUSTRALIA
    {"Country": "Australia", "University": "Deakin University (Deakin College)", "Program": "Bachelor of Information Technology / AI",
     "Pathway": "Diploma of IT -> Year 2 Direct Entry", "Min_Class12": 60, "Min_Math": 40, "Min_IELTS": 5.5,
     "Tuition_Local": 33400, "Living_Local": 29710, "Intakes": "Mar, Jun, Oct"},
    {"Country": "Australia", "University": "Edith Cowan University (ECC)", "Program": "Bachelor of Computer Science (Data Science)",
     "Pathway": "Diploma of Science (Computing) -> Year 2", "Min_Class12": 60, "Min_Math": 40, "Min_IELTS": 5.5,
     "Tuition_Local": 31500, "Living_Local": 29710, "Intakes": "Feb, Jun, Oct"},
    {"Country": "Australia", "University": "Griffith University (Griffith College)", "Program": "Bachelor of Computer Science",
     "Pathway": "Diploma of Information Technology -> Year 2", "Min_Class12": 60, "Min_Math": 40, "Min_IELTS": 5.5,
     "Tuition_Local": 32500, "Living_Local": 29710, "Intakes": "Mar, Jul, Oct"},
    {"Country": "Australia", "University": "Victoria University", "Program": "Bachelor of Information Technology",
     "Pathway": "Block Model Direct / Foundation Track", "Min_Class12": 60, "Min_Math": 45, "Min_IELTS": 6.0,
     "Tuition_Local": 29800, "Living_Local": 29710, "Intakes": "Feb, May, Jul, Oct"},

    # NEW ZEALAND
    {"Country": "New Zealand", "University": "Auckland University of Technology (AUT)", "Program": "Bachelor of Computer & Info Sciences",
     "Pathway": "UP Education Foundation Certificate -> Year 1", "Min_Class12": 60, "Min_Math": 40, "Min_IELTS": 5.5,
     "Tuition_Local": 36500, "Living_Local": 20000, "Intakes": "Feb, Jul, Oct"},
    {"Country": "New Zealand", "University": "University of Waikato", "Program": "Bachelor of Computer Science",
     "Pathway": "International Diploma (Computer Science) -> Year 2", "Min_Class12": 60, "Min_Math": 40, "Min_IELTS": 5.5,
     "Tuition_Local": 33800, "Living_Local": 20000, "Intakes": "Mar, Jul, Nov"},
    {"Country": "New Zealand", "University": "Unitec Institute of Technology", "Program": "Bachelor of Computing Systems",
     "Pathway": "NZ Diploma in IT Technical Support -> Degree", "Min_Class12": 55, "Min_Math": 40, "Min_IELTS": 6.0,
     "Tuition_Local": 25500, "Living_Local": 20000, "Intakes": "Feb, Jul"},
    {"Country": "New Zealand", "University": "Massey University", "Program": "Bachelor of Information Sciences (Data Science)",
     "Pathway": "Diploma in Science & Technology -> Degree", "Min_Class12": 60, "Min_Math": 45, "Min_IELTS": 6.0,
     "Tuition_Local": 34200, "Living_Local": 20000, "Intakes": "Feb, Jul"}
]

df_all = pd.DataFrame(universities_data)
rule = visa_rules[selected_country]
fx = rule["fx_inr"]
curr = rule["currency"]

# 6. Top Summary Metrics for Selected Country
st.subheader(f"🏳️ {selected_country} — Visa & Financial Eligibility Snapshot")
m1, m2, m3, m4 = st.columns(4)

country_df = df_all[df_all["Country"] == selected_country].copy()
country_df["Total_Local"] = country_df["Tuition_Local"] + country_df["Living_Local"]
country_df["Total_INR_Lakhs"] = round((country_df["Total_Local"] * fx) / 100000, 2)

# Check eligibility per university
def check_status(row):
    if class12_pct >= row["Min_Class12"] and math_pct >= row["Min_Math"] and ielts_score >= row["Min_IELTS"]:
        if country_df.loc[row.name, "Total_INR_Lakhs"] <= max_budget_inr:
            return "✅ Eligible & Within Budget"
        return "⚠️ Eligible (Above Budget)"
    return "❌ Below Academic/IELTS Cutoff"

country_df["Eligibility_Status"] = country_df.apply(check_status, axis=1)
eligible_count = country_df["Eligibility_Status"].str.contains("Eligible").sum()

with m1:
    st.metric("Eligible Universities Found", f"{eligible_count} / {len(country_df)}")
with m2:
    st.metric("Mandatory Living Proof", f"{curr}{rule['living_req']:,}/yr")
with m3:
    st.metric("IELTS Visa Requirement", f"{rule['min_ielts']}+ (Yours: {ielts_score})")
with m4:
    avg_total_lakhs = round(country_df["Total_INR_Lakhs"].mean(), 1)
    st.metric("Avg Year-1 Cost (Tuition+Living)", f"₹{avg_total_lakhs} Lakhs")

st.info(f"**Official Visa Rule:** {rule['living_label']} | **Visa Fee:** {rule['visa_fee']} | **Work Rights:** {rule['work_rights']}")

# 7. Display Full University Table with Pathways, Tuition, and Living Expenses
st.subheader(f"🎓 Applicable Universities & Pathways in {selected_country}")

display_df = country_df[[
    "Eligibility_Status", "University", "Program", "Pathway",
    "Tuition_Local", "Living_Local", "Total_Local", "Total_INR_Lakhs", "Intakes"
]].rename(columns={
    "Eligibility_Status": "Status",
    "Pathway": "Admission Pathway",
    "Tuition_Local": f"Tuition ({curr})",
    "Living_Local": f"Living ({curr})",
    "Total_Local": f"Total/Yr ({curr})",
    "Total_INR_Lakhs": "Total (₹ Lakhs)"
})

st.dataframe(display_df, use_container_width=True, hide_index=True)

# 8. Visual Bar Chart Comparing Tuition vs Living Expenses Across Universities
st.subheader(f"📊 {selected_country} University Cost Breakdown (Tuition vs. Living)")
fig, ax = plt.subplots(figsize=(9, 3.6))
fig.patch.set_alpha(0.0)
ax.patch.set_alpha(0.0)

ax.bar(country_df["University"], country_df["Tuition_Local"], width=0.45, label=f"Annual Tuition ({curr})", color="#38bdf8")
ax.bar(country_df["University"], country_df["Living_Local"], width=0.45, bottom=country_df["Tuition_Local"], label=f"Living Expense ({curr})", color="#34d399")
ax.set_ylabel(f"Annual Cost ({curr})", color="#e2e8f0")
ax.tick_params(axis="x", rotation=10, colors="#f8fafc")
ax.tick_params(axis="y", colors="#f8fafc")
for spine in ["top", "right"]:
    ax.spines[spine].set_visible(False)
for spine in ["bottom", "left"]:
    ax.spines[spine].set_color("#64748b")
ax.legend()
plt.tight_layout()
st.pyplot(fig)