"""Hors pipeline (Hatim) : comparer les 4 algorithmes + la persistance,
un run MLflow chacun, dans l'experience "tourisme-exploration".

A lancer APRES `dvc repro` (il lit data/prepare/train.csv et test.csv).
Ne cree AUCUNE version au registre : c'est de l'exploration, pas de la production.
"""
import os
import time

import mlflow
import numpy as np
import pandas as pd

from modeles import construire_modele
from variables import VARIABLES, lire_params, verifier_mlflow

P = lire_params()
train = pd.read_csv("data/prepare/train.csv")
test = pd.read_csv("data/prepare/test.csv")
X, y = train[VARIABLES].astype("float64"), train["cible"]
Xt = test[VARIABLES].astype("float64")
reel = test["nuitees_suivantes"]

mape = lambda prevu: float(np.mean(np.abs(prevu - reel) / reel))
wape = lambda prevu: float(np.abs(prevu - reel).sum() / reel.sum())

URI = os.environ.get("MLFLOW_TRACKING_URI", "http://127.0.0.1:5000")
verifier_mlflow(URI)
mlflow.set_tracking_uri(URI)
mlflow.set_experiment("tourisme-exploration")

print(f"{'persistance (reference)':24s} MAPE {mape(test['nuitees']):.4f}  "
      f"WAPE {wape(test['nuitees']):.4f}")

for algo, hp in P["entrainement"]["hyperparametres"].items():
    with mlflow.start_run(run_name=algo):
        debut = time.perf_counter()
        m = construire_modele(algo, **(hp or {})).fit(X, y)
        duree = time.perf_counter() - debut
        prevu = test["nuitees"] * np.exp(m.predict(Xt))
        mets = {"mape": mape(prevu), "wape": wape(prevu),
                "mape_persistance": mape(test["nuitees"]), "duree_s": duree}
        mlflow.log_params({"algorithme": algo, **{f"hp_{k}": v for k, v in (hp or {}).items()}})
        mlflow.log_metrics(mets)
        bat = "bat la persistance" if mets["mape"] < mets["mape_persistance"] else "BATTU par la persistance"
        print(f"{algo:24s} MAPE {mets['mape']:.4f}  WAPE {mets['wape']:.4f}  "
              f"{duree:5.2f}s  -> {bat}")
