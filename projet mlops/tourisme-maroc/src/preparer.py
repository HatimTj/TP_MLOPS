"""Etape DVC 2 - preparer : variables + cible + decoupage CHRONOLOGIQUE.
- train : annees a predire strictement avant annee_test
- test  : annee_test (prevoir 2019 a partir de 2018) -> quality gate
- suivi : annee_derive (2020, COVID) -> jamais utilisee pour entrainer, sert a montrer la derive
"""
import json
from pathlib import Path

import pandas as pd

from variables import VARIABLES, construire_variables, lire_params

P = lire_params()["preparation"]
longue = pd.read_csv("data/interim/tourisme.csv")
var = construire_variables(longue)
utilisable = var.dropna(subset=["cible", "croissance_1"])

train = utilisable[utilisable.annee_cible < P["annee_test"]]
test = utilisable[utilisable.annee_cible == P["annee_test"]]
suivi = utilisable[utilisable.annee_cible == P["annee_derive"]]

Path("data/prepare").mkdir(parents=True, exist_ok=True)
train.to_csv("data/prepare/train.csv", index=False)
test.to_csv("data/prepare/test.csv", index=False)
suivi.to_csv("data/prepare/suivi.csv", index=False)
longue.to_csv("data/prepare/historique.csv", index=False)  # servira a l'API
with open("data/prepare/configuration.json", "w", encoding="utf-8") as f:
    json.dump({"variables": VARIABLES, "annee_test": P["annee_test"], "annee_derive": P["annee_derive"],
               "derniere_annee": int(longue.annee.max()),
               "destinations": sorted(longue.destination.unique())},
              f, indent=2, ensure_ascii=False)

print(f"preparation : train {len(train)} lignes (annees predites {train.annee_cible.min()}-{train.annee_cible.max()}),"
      f" test {len(test)} ({P['annee_test']}), suivi {len(suivi)} ({P['annee_derive']}),"
      f" {longue.destination.nunique()} destinations")