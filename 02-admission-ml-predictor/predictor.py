import pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score

# 1. International applicant dataset (Grades, IELTS, Certifications -> Admission Tier)
data = [
    (65, 45, 6.0, 0, "Foundation_Pathway"),
    (68, 47, 7.0, 1, "Direct_or_Pathway"),
    (72, 52, 6.5, 1, "Direct_or_Pathway"),
    (62, 42, 6.0, 0, "Foundation_Pathway"),
    (85, 82, 7.5, 1, "Merit_Scholarship"),
    (88, 86, 8.0, 1, "Merit_Scholarship"),
    (70, 50, 7.0, 1, "Direct_or_Pathway"),
    (64, 44, 6.5, 0, "Foundation_Pathway"),
    (75, 60, 7.0, 1, "Direct_or_Pathway"),
    (91, 90, 8.0, 1, "Merit_Scholarship"),
    (67, 48, 7.0, 1, "Direct_or_Pathway"),
    (60, 40, 6.0, 0, "Foundation_Pathway"),
    (82, 78, 7.5, 1, "Merit_Scholarship"),
    (74, 58, 6.5, 0, "Direct_or_Pathway"),
    (86, 84, 7.5, 1, "Merit_Scholarship"),
]

columns = ["Class12_Pct", "Math_Pct", "IELTS_Score", "Tech_Cert", "Admission_Tier"]
df = pd.DataFrame(data, columns=columns)

# 2. Split features (X) and target label (y)
X = df[["Class12_Pct", "Math_Pct", "IELTS_Score", "Tech_Cert"]]
y = df["Admission_Tier"]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42)

# 3. Train a Random Forest Classifier
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# 4. Evaluate accuracy & predict on your exact academic profile
preds = model.predict(X_test)
print(f"Model Validation Accuracy: {accuracy_score(y_test, preds) * 100:.1f}%\n")

mohit_profile = pd.DataFrame([[67.8, 47.0, 7.0, 1]], columns=X.columns)
prediction = model.predict(mohit_profile)[0]
print(f"Predicted Track for Profile (67.8% Agg, 47% Math, IELTS 7.0, IITM Cert): {prediction}")

# 5. Plot and save Feature Importance chart
plt.figure(figsize=(8, 4))
plt.barh(X.columns, model.feature_importances_, color="#16a34a")
plt.title("Feature Importance: University Admission & Pathway Classifier", fontweight="bold")
plt.xlabel("Relative Importance Score")
plt.tight_layout()
plt.savefig("02-admission-ml-predictor/feature_importance.png", dpi=150)
print("Saved feature_importance.png successfully!")