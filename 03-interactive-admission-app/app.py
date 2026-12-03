import streamlit as st
import pandas as pd
from sklearn.ensemble import RandomForestClassifier

st.set_page_config(page_title="CS Admission & Budget Planner", layout="centered")

st.title("🎓 International CS Admission & Budget Simulator")
st.write("Adjust your academic profile and funding details to predict your undergraduate pathway and first-year budget.")

# 1. Train the Random Forest model
data = [
    (65, 45, 6.0, 0, "Foundation Pathway (1-Yr Math Prep + BSc)"),
    (68, 47, 7.0, 1, "Direct Entry or Math-Upgrading BSc Track"),
    (72, 52, 6.5, 1, "Direct Entry or Math-Upgrading BSc Track"),
    (62, 42, 6.0, 0, "Foundation Pathway (1-Yr Math Prep + BSc)"),
    (85, 82, 7.5, 1, "Direct Entry + Merit Scholarship Eligible"),
    (88, 86, 8.0, 1, "Direct Entry + Merit Scholarship Eligible"),
    (70, 50, 7.0, 1, "Direct Entry or Math-Upgrading BSc Track"),
    (64, 44, 6.5, 0, "Foundation Pathway (1-Yr Math Prep + BSc)"),
    (91, 90, 8.0, 1, "Direct Entry + Merit Scholarship Eligible"),
]
df = pd.DataFrame(data, columns=["Class12", "Math", "IELTS", "Cert", "Track"])
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(df[["Class12", "Math", "IELTS", "Cert"]], df["Track"])

# 2. Interactive User Inputs
st.subheader("1. Academic Profile")
col1, col2 = st.columns(2)
with col1:
    class12 = st.slider("Class XII Aggregate (%)", 50.0, 98.0, 67.8, 0.2)
    ielts = st.slider("IELTS Academic Band", 5.5, 9.0, 7.0, 0.5)
with col2:
    math_score = st.slider("Class XII Mathematics (%)", 35.0, 98.0, 47.0, 1.0)
    has_cert = st.checkbox("Completed Data Science / AI Certification", value=True)

# 3. Live Prediction
input_df = pd.DataFrame([[class12, math_score, ielts, int(has_cert)]], columns=["Class12", "Math", "IELTS", "Cert"])
prediction = model.predict(input_df)[0]
st.success(f"**Recommended Admission Track:** {prediction}")

# 4. Interactive First-Year Canada Budget Calculator
st.subheader("2. First-Year Canada Financial Planner (CAD)")
tuition = st.number_input("Estimated Annual Tuition (CAD $)", value=21500, step=500)
gic = st.number_input("Mandatory GIC Living Deposit (CAD $)", value=23448, step=500)
total_cad = tuition + gic

st.metric(label="Total First-Year Proof of Funds Needed", value=f"CAD ${total_cad:,}")