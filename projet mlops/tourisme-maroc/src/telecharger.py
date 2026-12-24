"""Telecharger les tableaux du Ministere du Tourisme via l'API CKAN de data.gov.ma.
Usage : python src/telecharger.py  (ecrit dans data/brut/<tableau>/)
"""
from pathlib import Path

import requests

API = "https://data.gov.ma/data/api/3/action/package_show"
JEUX = {
    "evolution-nuitees-realisees-etablissements-d-hebergement-touristique-par-destination-2012-2020":
        "nuitees_destination",
    "evolution-par-destination-de-la-capacite-hoteliere-classee-en-lits-2012-2020":
        "capacite_destination",
}

for jeu, dossier in JEUX.items():
    r = requests.get(API, params={"id": jeu}, timeout=60)
    r.raise_for_status()
    ressources = [x for x in r.json()["result"]["resources"]
                  if str(x.get("format", "")).upper() in ("XLSX", "XLS")]
    Path("data/brut", dossier).mkdir(parents=True, exist_ok=True)
    for x in ressources:
        nom = x["url"].rsplit("/", 1)[-1]
        Path("data/brut", dossier, nom).write_bytes(requests.get(x["url"], timeout=120).content)
        print(f"{dossier}/{nom}")
print("Termine. Etape suivante : python src/inspecter.py")