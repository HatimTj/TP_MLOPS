"""Etape DVC 5 - valider : LE QUALITY GATE.

Deux conditions, toutes les deux obligatoires :
  1. metrique <= validation.seuil_max          (le modele est assez precis)
  2. metrique <  metrique_persistance          (le modele sert a quelque chose)
     (condition activee par validation.battre_reference)

ACCEPTE -> une version au registre MLflow + alias @staging
REFUSE  -> sys.exit(1), donc `dvc repro` ECHOUE : rien ne peut aller plus loin.

La mise en @production n'est PAS faite ici : c'est une decision humaine
(src/promouvoir.py).
"""
import json
import os
import sys

import mlflow
from mlflow import MlflowClient

from variables import lire_params, verifier_mlflow

P = lire_params()
V, nom = P["validation"], P["mlflow"]["modele"]

with open("reports/metrics.json", encoding="utf-8") as f:
    mets = json.load(f)
with open("reports/run.json", encoding="utf-8") as f:
    run = json.load(f)

valeur = mets[V["metrique"]]
reference = mets[f"{V['metrique']}_persistance"]

raisons = []
if valeur > V["seuil_max"]:
    raisons.append(f"{V['metrique']} {valeur} > seuil {V['seuil_max']}")
if V.get("battre_reference") and valeur >= reference:
    raisons.append(f"{V['metrique']} {valeur} >= persistance {reference}")

URI = os.environ.get("MLFLOW_TRACKING_URI", "http://127.0.0.1:5000")
verifier_mlflow(URI)
mlflow.set_tracking_uri(URI)
client = MlflowClient()

decision = {"metrique": V["metrique"], "valeur": valeur,
            "seuil_max": V["seuil_max"], "persistance": reference}

if not raisons:
    deja = client.search_model_versions(f"run_id='{run['run_id']}'")       # idempotent
    version = deja[0].version if deja else mlflow.register_model(run["model_uri"], nom).version
    client.set_registered_model_alias(nom, "staging", version)
    client.set_model_version_tag(nom, version, "algorithme", run["algorithme"])
    client.set_tag(run["run_id"], "statut", "accepte")
    decision.update(statut="accepte", version=int(version))
    print(f"validation : ACCEPTE ({V['metrique']} {valeur}, persistance {reference}) "
          f"-> version {version} @staging")
else:
    client.set_tag(run["run_id"], "statut", "refuse")
    decision.update(statut="refuse", raisons=raisons)
    print("validation : REFUSE -> " + " ; ".join(raisons))

with open("reports/decision.json", "w", encoding="utf-8") as f:
    json.dump(decision, f, indent=2, ensure_ascii=False)

sys.exit(0 if decision["statut"] == "accepte" else 1)
