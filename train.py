"""Train & compare models; saves best model, metrics.json and confusion matrix plot."""
import json, argparse, joblib, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix, ConfusionMatrixDisplay
from features import FEATURES, LABELS

ap = argparse.ArgumentParser(); ap.add_argument("--csv", default="data/flows.csv"); a = ap.parse_args()
df = pd.read_csv(a.csv)  # must contain FEATURES + 'label' (map CICIDS2017 columns to FEATURES)
X, y = df[FEATURES], df["label"]
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, stratify=y, random_state=7)

models = {"Decision Tree": DecisionTreeClassifier(max_depth=12, random_state=7),
          "Random Forest": RandomForestClassifier(n_estimators=150, random_state=7, n_jobs=-1),
          "Gradient Boosting": GradientBoostingClassifier(random_state=7)}
results, best, best_f1 = {}, None, -1
for name, m in models.items():
    m.fit(Xtr, ytr); p = m.predict(Xte)
    pr, rc, f1, _ = precision_recall_fscore_support(yte, p, average="weighted", zero_division=0)
    results[name] = dict(accuracy=round(accuracy_score(yte, p), 4), precision=round(pr, 4),
                         recall=round(rc, 4), f1=round(f1, 4))
    print(f"{name:18s}", results[name])
    if f1 > best_f1: best, best_f1, best_name, best_pred = m, f1, name, p

joblib.dump(best, "models/ids_model.joblib")
json.dump({"best": best_name, "results": results,
           "importance": dict(zip(FEATURES, map(float, getattr(best, "feature_importances_", []))))},
          open("models/metrics.json", "w"), indent=2)
cm = confusion_matrix(yte, best_pred, labels=LABELS)
ConfusionMatrixDisplay(cm, display_labels=LABELS).plot(cmap="Blues", xticks_rotation=30)
plt.title(f"Confusion Matrix - {best_name}"); plt.tight_layout(); plt.savefig("models/confusion_matrix.png", dpi=150)
print("Best:", best_name, "-> models/ids_model.joblib")
