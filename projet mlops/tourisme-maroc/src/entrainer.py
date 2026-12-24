"""Etape DVC 3 - entrainer : ouvre le run MLflow, entraine, journalise le modele
et ses donnees de service.

Sorties :
- models/model.pkl    : le modele, relu par evaluer.py
- un run MLflow       : parametres, tags, modele, donnees de service
- reports/run.json    : le lien DVC <-> MLflow (run_id + model_uri), lu par
                        evaluer.py et valider.py
"""
import json
import os
import subprocess
from pathlib import Path

import joblib
import mlflow
import mlflow.sklearn
import pandas as pd

from modeles import TYPES_APPROUVES, construire_modele
from variables import VARIABLES, lire_params, verifier_mlflow

P = lire_params()
algo = P["entrainement"]["algorithme"]
hp = P["entrainement"]["hyperparametres"].get(algo) or {}

train = pd.read_csv("data/prepare/train.csv")
X, y = train[VARIABLES].astype("float64"), train["cible"]
modele = construire_modele(algo, **hp).fit(X, y)
Path("models").mkdir(exist_ok=True)
joblib.dump(modele, "models/model.pkl")

URI = os.environ.get("MLFLOW_TRACKING_URI", "http://127.0.0.1:5000")
verifier_mlflow(URI)
mlflow.set_tracking_uri(URI)
mlflow.set_experiment(P["mlflow"]["experience"])
commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"],
                        capture_output=True, text=True).stdout.strip()

with mlflow.start_run(run_name=algo) as run:
    mlflow.log_params({"algorithme": algo,
                       **{f"hp_{k}": v for k, v in hp.items()},
                       "annee_test": P["preparation"]["annee_test"],
                       "nb_lignes_train": len(train),
                       "nb_destinations": train.destination.nunique()})
    mlflow.set_tags({"commit_git": commit or "inconnu",
                     "source": "MTAESS - data.gov.ma (ODbL)"})
    info = mlflow.sklearn.log_model(modele, name="model", input_example=X.head(3),
                                    skops_trusted_types=TYPES_APPROUVES)
    for f in ("historique.csv", "configuration.json", "suivi.csv"):   # ce dont l'API a besoin
        mlflow.log_artifact(f"data/prepare/{f}", artifact_path="donnees_service")

Path("reports").mkdir(exist_ok=True)
json.dump({"run_id": run.info.run_id, "model_uri": info.model_uri, "algorithme": algo},
          open("reports/run.json", "w", encoding="utf-8"), indent=2)
print(f"entrainement : {algo} {hp} sur {len(train)} lignes -> run {run.info.run_id}")
