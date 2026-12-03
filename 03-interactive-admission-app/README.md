# Global CS Admission & Visa Eligibility Simulator

[![Open Live App](https://img.shields.io/badge/Launch_Live_Web_App-Streamlit-ff4b4b?style=for-the-badge&logo=streamlit&logoColor=white)](https://mohit-cs-admission-planner.streamlit.app)

An interactive web application built with **Streamlit**, **scikit-learn**, and **Matplotlib** that predicts undergraduate Computer Science admission tracks and compares **Canada vs. UK** first-year tuition and visa financial requirements.

## Key Features
- **AI Admission Classifier:** Random Forest model predicting `Foundation Year / Math Prep`, `Math-Upgrading BSc Track`, or `Direct Entry + Scholarship` with live probability breakdown charts and a capped `0–100` Academic Readiness Score.
- **Canada May Intake Check:** Calculates annual tuition plus IRCC GIC (`CAD $22,895` effective Sept 1, 2026) proof of funds.
- **UK Student Visa Check:** Calculates outside-London (`£1,203/mo` / `£10,827` for 9 months) vs. London (`£1,570/mo` / `£14,130` for 9 months) maintenance funds under rules effective Nov 30, 2026, alongside 28-day bank statement requirements.
- **Side-by-Side INR Comparison:** Visualizes first-year total investment in INR Lakhs.

## Tech Stack
- **Python 3.13**
- **Streamlit** (interactive UI, custom CSS glass-card styling & cloud deployment)
- **scikit-learn** (`RandomForestClassifier`)
- **Pandas & Matplotlib** (data processing & dark-theme visualizations)

## Run Locally
```bash
pip install -r 03-interactive-admission-app/requirements.txt
python -m streamlit run 03-interactive-admission-app/app.py