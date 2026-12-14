import pandas as pd
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score
from sklearn.model_selection import StratifiedGroupKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.compose import make_column_transformer
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder
from config import TARGET, NUMERIC, CATEGORICAL

df = pd.read_csv("data/airports_clean.csv", keep_default_na=False, na_values=[""])
df[CATEGORICAL] = df[CATEGORICAL].fillna("Unknown")
X, groups = df[NUMERIC + CATEGORICAL], df["country"]
prep = make_column_transformer(
    (SimpleImputer(strategy="median"), NUMERIC),
    (OneHotEncoder(handle_unknown="ignore", sparse_output=False), CATEGORICAL))
cv = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)

def rf(weight):
    return RandomForestClassifier(n_estimators=300, min_samples_leaf=3,
                                  class_weight=weight, random_state=42, n_jobs=-1)

binary = df[TARGET].ne("Unconnected").map({True: "Connected", False: "Unconnected"})
tests = [
    ("5 classes, RF no weights", rf(None), df[TARGET]),
    ("5 classes, Boosting balanced",
     HistGradientBoostingClassifier(class_weight="balanced", random_state=42), df[TARGET]),
    ("2 classes, RF balanced", rf("balanced"), binary),
]

for name, model, y in tests:
    pred = cross_val_predict(make_pipeline(prep, model), X, y, groups=groups, cv=cv)
    print(f"{name}: acc={accuracy_score(y, pred):.3f} "
          f"bal_acc={balanced_accuracy_score(y, pred):.3f} "
          f"macro-F1={f1_score(y, pred, average='macro'):.3f}")
