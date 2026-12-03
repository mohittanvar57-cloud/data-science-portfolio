import sqlite3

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

# 4. Run a SQL query to rank programs by lowest total annual cost
print("--- BACHELOR'S DEGREE COST COMPARISON (RANKED BY TOTAL ANNUAL COST) ---\n")
query = """
SELECT 
    name,
    country,
    program,
    (annual_tuition_cad + living_cost_cad) AS total_annual_cad,
    math_pathway
FROM universities
ORDER BY total_annual_cad ASC
"""

for row in cursor.execute(query):
    print(f"{row[0]} ({row[1]}) | {row[2]}")
    print(f"   -> Total Annual Cost: CAD ${row[3]:,} | Math Option: {row[4]}\n")

conn.close()