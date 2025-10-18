import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, accuracy_score
import joblib

CSV = "dataset_clinico_simulado_200.csv"
df = pd.read_csv(CSV)

X = df[["fiebre","tos","fatiga","dolor_pecho"]]
y = df["afeccion"]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
clf = RandomForestClassifier(n_estimators=200, random_state=42)
clf.fit(X_train, y_train)
pred = clf.predict(X_test)

print("Accuracy:", accuracy_score(y_test, pred))
print("\nReporte de clasificación:\n", classification_report(y_test, pred))
joblib.dump(clf, "modelo_afecciones.pkl")
print("Modelo guardado en modelo_afecciones.pkl")

ej = {"fiebre":1,"tos":1,"fatiga":0,"dolor_pecho":0}
import pandas as pd
print("Ejemplo:", ej, "=>", clf.predict(pd.DataFrame([ej]))[0])
