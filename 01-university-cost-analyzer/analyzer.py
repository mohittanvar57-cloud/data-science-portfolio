import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

# 1. Create an in-memory SQLite database
conn = sqlite3.connect(":memory:")
cursor = conn.cursor()

# 2. Create a SQL table for Canadian & UK degree options
cursor.execute("""
CREATE TABLE universities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    country TEXT,
    program TEXT,
    annual_tuition_cad INTEGER,
    living_cost_cad INTEGER,
    math_pathway TEXT
)
""")

# 3. Insert realistic May 2027 bachelor's data
programs = [
    ("Algoma University", "Canada", "BSc Computer Science", 21500, 14500, "Foundation Math Available"),
    ("Thompson Rivers University", "Canada", "BSc Computing Science", 22800, 15000, "MATH 0510 Upgrading"),
    ("University of Hertfordshire", "UK", "BSc Computer Science (4-Yr Foundation)", 26500, 18000, "Integrated Foundation Year"),
    ("Memorial University", "Canada", "BSc Computer Science", 20000, 13800, "Pre-Calculus Placement")
]

cursor.executemany("""
INSERT INTO universities (name, country, program, annual_tuition_cad, living_cost_cad, math_pathway)
VALUES (?, ?, ?, ?, ?, ?)
""", programs)
conn.commit()

# 4. Query SQLite directly into a Pandas DataFrame
query = """
SELECT 
    name AS University,
    country AS Country,
    program AS Program,
    annual_tuition_cad AS Tuition_CAD,
    living_cost_cad AS Living_CAD,
    (annual_tuition_cad + living_cost_cad) AS Total_Annual_CAD,
    math_pathway AS Math_Pathway
FROM universities
ORDER BY Total_Annual_CAD ASC
"""
df = pd.read_sql_query(query, conn)
conn.close()

# 5. Print table & export clean CSV report
print("--- BACHELOR'S DEGREE COST COMPARISON (PANDAS + SQLITE) ---\n")
print(df.to_string(index=False))
df.to_csv("01-university-cost-analyzer/university_costs_2027.csv", index=False)

# 6. Generate and save a stacked bar chart
plt.figure(figsize=(9, 5))
plt.bar(df["University"], df["Tuition_CAD"], label="Annual Tuition (CAD)", color="#2563eb")
plt.bar(df["University"], df["Living_CAD"], bottom=df["Tuition_CAD"], label="Living Cost (CAD)", color="#60a5fa")

plt.title("Annual Bachelor's Cost Comparison (Canada vs. UK - May 2027)", fontsize=12, fontweight="bold")
plt.ylabel("Cost in CAD ($)")
plt.xticks(rotation=12, ha="right")
plt.legend()
plt.tight_layout()
plt.savefig("01-university-cost-analyzer/cost_comparison_chart.png", dpi=150)
print("\nSaved CSV report and cost_comparison_chart.png successfully!")