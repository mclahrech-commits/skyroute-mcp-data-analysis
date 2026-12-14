import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import accuracy_score, f1_score, classification_report, confusion_matrix
from sklearn.model_selection import StratifiedGroupKFold, cross_val_predict
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from config import TARGET, NUMERIC, CATEGORICAL

df = pd.read_csv("data/airports_clean.csv", keep_default_na=False, na_values=[""])
df[CATEGORICAL] = df[CATEGORICAL].fillna("Unknown")
X, y, groups = df[NUMERIC + CATEGORICAL], df[TARGET], df["country"]

prep = ColumnTransformer([
    ("num", SimpleImputer(strategy="median"), NUMERIC),
    ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL),
])

models = {
    "Baseline": DummyClassifier(strategy="most_frequent"),
    "RandomForest": RandomForestClassifier(n_estimators=300, min_samples_leaf=3,
                                           class_weight="balanced",
                                           random_state=42, n_jobs=-1),
}

cv = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)

for name, model in models.items():
    pipe = Pipeline([("prep", prep), ("model", model)])
    pred = cross_val_predict(pipe, X, y, groups=groups, cv=cv)
    print(f"\n{name}: accuracy={accuracy_score(y, pred):.3f} "
          f"macro-F1={f1_score(y, pred, average='macro'):.3f}")

print(classification_report(y, pred, zero_division=0))
labels = ["Unconnected", "Feeder", "Regional", "Major", "Global hub"]
print(pd.DataFrame(confusion_matrix(y, pred, labels=labels), index=labels, columns=labels))

pipe.fit(X, y)
joblib.dump(pipe, "model.joblib")
print("Saved model.joblib")
