# Top-5 Country University & Visa Eligibility Finder

[![Open Live App](https://img.shields.io/badge/Launch_Live_Web_App-Streamlit-ff4b4b?style=for-the-badge&logo=streamlit&logoColor=white)](https://mohittanvar57-c-04-five-country-university-finderapp-wy7fab.streamlit.app/)

An interactive Python and Streamlit application comparing undergraduate IT, Computer Science, and AI/ML pathways across **Canada, USA, UK, Australia, and New Zealand** with automated academic/IELTS eligibility checks, pathway routing (Direct Entry, Math Upgrading, Integrated Foundation Year, and Diploma-to-Degree), and tuition + living expense visualizations.

## Key Features
- **Top-5 Destination Selector:** Switch dynamically between **Canada, USA, UK, Australia, and New Zealand** with official 2026/2027 student visa maintenance and proof-of-funds rules.
- **Automated Eligibility Engine:** Evaluates your Class XII aggregate, Class XII Mathematics percentage, IELTS Academic band, and annual INR budget against university cutoffs.
- **All Admission Pathways Included:** Covers Direct Entry, Year-1 Math Upgrading, 4-Year Integrated Foundation Years, and Diploma-to-Degree tracks alongside annual tuition and living costs.
- **Cost Breakdown Visualizations:** Generates side-by-side stacked bar charts comparing annual tuition against mandatory living expenses in local currency and INR Lakhs.

## Tech Stack
- **Python 3.13**
- **Streamlit** (interactive sidebar filters, dynamic tables & custom glass-card UI)
- **Pandas & Matplotlib** (eligibility filtering & stacked cost visualizations)

## Run Locally
```bash
pip install -r 04-five-country-university-finder/requirements.txt
python -m streamlit run 04-five-country-university-finder/app.py