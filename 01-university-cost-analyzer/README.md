# University Cost & Math Pathway Analyzer

A Python, SQLite, and Pandas data pipeline comparing Bachelor's in Computer Science programs across Canada and the UK by annual tuition, living expenses, and math-upgrading pathways.

## Cost Comparison Chart
![Cost Comparison Chart](cost_comparison_chart.png)

## University Cost Data (Excel / CSV)

[![Download CSV Dataset](https://img.shields.io/badge/View_Full_CSV_Table-university__costs__2027.csv-2563eb?style=for-the-badge&logo=microsoft-excel&logoColor=white)](university_costs_2027.csv)

| University | Country | Program | Tuition (CAD) | Living (CAD) | Total Annual (CAD) | Math Pathway |
| :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| **Memorial University** | Canada | BSc Computer Science | $20,000 | $13,800 | **$33,800** | Pre-Calculus Placement |
| **Algoma University** | Canada | BSc Computer Science | $21,500 | $14,500 | **$36,000** | Foundation Math Available |
| **Thompson Rivers University** | Canada | BSc Computing Science | $22,800 | $15,000 | **$37,800** | MATH 0510 Upgrading |
| **University of Hertfordshire** | UK | BSc Computer Science (4-Yr Foundation) | $26,500 | $18,000 | **$44,500** | Integrated Foundation Year |
## Tech Stack
- **Python 3.13**
- **SQLite3** (relational table creation & SQL cost ranking)
- **Pandas** (DataFrame transformation & CSV reporting)
- **Matplotlib** (stacked bar chart visualization)