"""Fonctions partagees par le pipeline (preparer.py) ET l'API (api/main.py).
Entree : table longue destination | annee | nuitees | lits.
Pour chaque destination et annee N, les variables n'utilisent que N et les annees d'avant ;
la cible est la croissance des nuitees de N a N+1 (en log).
"""
import urllib.request

import numpy as np
import pandas as pd
import yaml

VARIABLES = ["log_nuitees", "croissance_1", "croissance_2", "log_lits", "croissance_lits",
             "occupation", "part_nationale", "croissance_nationale"]


def lire_params(chemin="params.yaml"):
    with open(chemin, encoding="utf-8") as f:
        return yaml.safe_load(f)


def verifier_mlflow(uri):
    """Arrete avec un message clair si le serveur MLflow ne repond pas."""
    try:
        urllib.request.urlopen(f"{uri}/health", timeout=5)
    except Exception as e:
        raise SystemExit(f"Serveur MLflow injoignable sur {uri} ({e}). "
                         "Lancer d'abord : mlflow server --host 127.0.0.1 --port 5000 ...")


def construire_variables(longue):
    df = longue[["destination", "annee", "nuitees", "lits"]].copy()
    df["annee"] = df["annee"].astype(int)
    df = df[df["nuitees"] > 0].sort_values(["destination", "annee"])
    total = df.groupby("annee")["nuitees"].sum()
    g = df.groupby("destination")
    prec = lambda col, k=1: g[col].shift(k)                          # meme destination, k ans avant
    meme_suite = lambda k: (df["annee"] - g["annee"].shift(k)) == k  # pas d'annee manquante

    log_n = np.log(df["nuitees"])
    out = pd.DataFrame({"destination": df["destination"], "annee": df["annee"]})
    out["log_nuitees"] = log_n
    out["croissance_1"] = (log_n - np.log(prec("nuitees"))).where(meme_suite(1))
    out["croissance_2"] = (np.log(prec("nuitees")) - np.log(prec("nuitees", 2))).where(meme_suite(2))
    out["log_lits"] = np.log(df["lits"])
    out["croissance_lits"] = (np.log(df["lits"]) - np.log(prec("lits"))).where(meme_suite(1))
    out["occupation"] = df["nuitees"] / (df["lits"] * 365)
    out["part_nationale"] = df["nuitees"] / df["annee"].map(total)
    out["croissance_nationale"] = np.log(df["annee"].map(total) / df["annee"].map(total.shift(1)))
    out["nuitees"] = df["nuitees"]

    suivante = g["nuitees"].shift(-1).where((g["annee"].shift(-1) - df["annee"]) == 1)
    out["annee_cible"] = out["annee"] + 1
    out["nuitees_suivantes"] = suivante
    out["cible"] = np.log(suivante) - log_n                          # croissance N -> N+1 (log)
    out[VARIABLES] = out[VARIABLES].astype("float64")
    return out.reset_index(drop=True)


def variables_pour(longue, destination, annee_cible, lits_supplementaires=0.0):
    """Ligne de variables pour prevoir annee_cible (a partir de l'annee precedente)."""
    d = longue.copy()
    if lits_supplementaires:
        masque = (d["destination"] == destination) & (d["annee"] == annee_cible - 1)
        d.loc[masque, "lits"] = d.loc[masque, "lits"] + lits_supplementaires
    var = construire_variables(d)
    ligne = var[(var["destination"] == destination) & (var["annee"] == annee_cible - 1)]
    if ligne.empty:
        raise ValueError(f"Pas de donnees {annee_cible - 1} pour {destination} : prevision {annee_cible} impossible")
    if ligne["croissance_1"].isna().iloc[0]:
        raise ValueError(f"Il faut au moins deux annees consecutives avant {annee_cible} pour {destination}")
    return ligne.reset_index(drop=True)