"""Hors pipeline (Hatim) : decision HUMAINE de mise en production, et retour arriere.

  python src/promouvoir.py              -> la version @staging devient @production
  python src/promouvoir.py --version 1  -> @production pointe sur la version 1 (retour arriere)
  python src/promouvoir.py --etat       -> affiche les versions et leurs alias, sans rien changer

Deplacer l'alias suffit : aucun reentrainement, aucun redeploiement.
L'API de la partie 3 charge models:/prevision-nuitees@production et la recharge
avec POST /recharger.
"""
import argparse
import os

import mlflow
from mlflow import MlflowClient

from variables import lire_params, verifier_mlflow

nom = lire_params()["mlflow"]["modele"]
URI = os.environ.get("MLFLOW_TRACKING_URI", "http://127.0.0.1:5000")
verifier_mlflow(URI)
mlflow.set_tracking_uri(URI)
client = MlflowClient()

parser = argparse.ArgumentParser()
parser.add_argument("--version", type=int, help="version cible (retour arriere)")
parser.add_argument("--etat", action="store_true", help="afficher seulement l'etat du registre")
args = parser.parse_args()

if not args.etat:
    cible = args.version or int(client.get_model_version_by_alias(nom, "staging").version)
    client.set_registered_model_alias(nom, "production", cible)
    client.update_model_version(nom, cible, description="mise en production validee par l'equipe")
    print(f"@production -> version {cible}")

for v in sorted(client.search_model_versions(f"name='{nom}'"), key=lambda v: int(v.version)):
    detail = client.get_model_version(nom, v.version)       # contient les alias
    m = client.get_run(v.run_id).data.metrics
    print(f"version {v.version} | MAPE {m.get('mape')} | MAPE persistance {m.get('mape_persistance')}"
          f" | {detail.tags.get('algorithme')} | alias {list(detail.aliases)}")
