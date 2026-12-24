"""Etape DVC 4 - evaluer : erreur sur l'annee test + reference "persistance"
+ derive sur l'annee de rupture (2020).

Sorties :
- reports/metrics.json   : mape, wape, mape_persistance, wape_persistance,
                           nb_destinations_test, mape_derive
- reports/evaluation.png : reel vs prevu par destination
- les memes metriques ajoutees DANS LE RUN MLflow de entrainer.py (via run.json)

mape_derive est journalisee mais NE BLOQUE PAS le quality gate : personne ne
pouvait prevoir la pandemie. Elle sert a la surveillance (route /suivi de l'API).
"""
import json
import os

import joblib
import matplotlib
matplotlib.use("Agg")                    # pas d'affichage : on ecrit un fichier
import matplotlib.pyplot as plt
import mlflow
import numpy as np
import pandas as pd

from variables import VARIABLES, verifier_mlflow


def erreurs(df, prevu):
    """MAPE (chaque destination pese pareil) et WAPE (les grosses pesent plus)."""
    reel = df["nuitees_suivantes"]
    return {"mape": float(np.mean(np.abs(prevu - reel) / reel)),
            "wape": float(np.abs(prevu - reel).sum() / reel.sum())}


modele = joblib.load("models/model.pkl")
test = pd.read_csv("data/prepare/test.csv")
suivi = pd.read_csv("data/prepare/suivi.csv")

prevu = test["nuitees"] * np.exp(modele.predict(test[VARIABLES].astype("float64")))
mets = erreurs(test, prevu)
ref = erreurs(test, test["nuitees"])                 # persistance : N+1 = N
mets.update(mape_persistance=ref["mape"], wape_persistance=ref["wape"],
            nb_destinations_test=len(test))

if len(suivi):                                        # derive : information, pas de gate
    prevu_suivi = suivi["nuitees"] * np.exp(modele.predict(suivi[VARIABLES].astype("float64")))
    mets["mape_derive"] = erreurs(suivi, prevu_suivi)["mape"]

mets = {k: round(float(v), 4) for k, v in mets.items()}
os.makedirs("reports", exist_ok=True)
with open("reports/metrics.json", "w", encoding="utf-8") as f:
    json.dump(mets, f, indent=2)

ordre = test.assign(prevu=prevu).sort_values("nuitees_suivantes")
fig, ax = plt.subplots(figsize=(10, 0.32 * len(ordre) + 1.2))
y = np.arange(len(ordre))
ax.barh(y + 0.2, ordre["nuitees_suivantes"] / 1e3, 0.4, label="reel", color="#0f6e5f")
ax.barh(y - 0.2, ordre["prevu"] / 1e3, 0.4, label="prevu", color="#c98a1a")
ax.set_yticks(y, ordre["destination"])
ax.set_xlabel("nuitees (milliers)")
ax.set_title(f"Annee test : MAPE modele {mets['mape']:.1%} "
             f"vs persistance {mets['mape_persistance']:.1%}")
ax.legend()
plt.tight_layout()
plt.savefig("reports/evaluation.png", dpi=110)

with open("reports/run.json", encoding="utf-8") as f:
    run_id = json.load(f)["run_id"]
URI = os.environ.get("MLFLOW_TRACKING_URI", "http://127.0.0.1:5000")
verifier_mlflow(URI)
mlflow.set_tracking_uri(URI)
with mlflow.start_run(run_id=run_id):                 # on ROUVRE le run de entrainer.py
    mlflow.log_metrics(mets)
    mlflow.log_artifact("reports/evaluation.png")

print(f"evaluation : {mets}")
