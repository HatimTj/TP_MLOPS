"""Etape DVC 1 - ingerer : tableaux du ministere (destinations x annees) -> une table longue.
Sortie : data/interim/tourisme.csv (destination, annee, nuitees, lits)
"""
import re
import unicodedata
from pathlib import Path

import pandas as pd

from variables import lire_params

EXCLUS = ("total", "ensemble", "maroc", "source", "unite")
ANNEE = re.compile(r"^\s*((?:19|20)\d{2})(?:\.0)?\s*(?:[*(].*)?$")


def cle(texte):
    """' Fès ' -> 'fes', 'Agadir+Taghazout' -> 'agadir taghazout' : rapproche les noms."""
    t = unicodedata.normalize("NFKD", str(texte)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]+", " ", t).strip()


def annee_de(v):
    m = ANNEE.match(str(v))
    return int(m.group(1)) if m and 1990 <= int(m.group(1)) <= 2035 else None


def nombre(v):
    """12345, '12 345', '12345,0' -> float ; '-', 'n.d.' -> NaN."""
    if isinstance(v, (int, float)):
        return float(v)
    t = re.sub(r"[\s\u00a0\u202f]", "", str(v)).replace(",", ".")
    return pd.to_numeric(t, errors="coerce")


def lire_tableau(chemin):
    for brut in pd.read_excel(chemin, sheet_name=None, header=None).values():
        for i in range(min(30, len(brut))):
            annees = {j: annee_de(v) for j, v in brut.iloc[i].items() if annee_de(v)}
            if len(annees) >= 3:
                break
        else:
            continue
        col_lib = next(j for j in range(min(annees))
                       if brut.iloc[i + 1:, j].astype(str).str.contains("[A-Za-z]").mean() > 0.5)
        lignes = []
        for k in range(i + 1, len(brut)):
            nom = brut.iat[k, col_lib]
            if pd.isna(nom) or not cle(nom) or cle(nom).startswith(EXCLUS):
                continue
            for j, a in annees.items():
                lignes.append((str(nom).strip(), a, nombre(brut.iat[k, j])))
        return pd.DataFrame(lignes, columns=["destination", "annee", "valeur"])
    raise SystemExit(f"{chemin} : aucune ligne d'annees trouvee -> lancer src/inspecter.py")


def main():
    D = lire_params()["donnees"]
    tables = {}
    for nom, dossier in D["tableaux"].items():
        fichiers = [f for f in sorted(Path(D["dossier_brut"], dossier).glob("*.xls*"))
                    if not f.name.startswith("~$")]
        if not fichiers:
            raise SystemExit(f"aucun fichier dans {D['dossier_brut']}/{dossier}")
        t = pd.concat([lire_tableau(f) for f in fichiers]).drop_duplicates(["destination", "annee"], keep="last")
        t["cle"] = t["destination"].map(cle)
        tables[nom] = t
        print(f"{nom:8s} {t.destination.nunique():3d} destinations {t.annee.min()}-{t.annee.max()} "
              f"{t.valeur.notna().sum()} valeurs")

    n, l = tables["nuitees"], tables["lits"]
    sans_lits = sorted(set(n.cle) - set(l.cle))
    if sans_lits:
        print(f"  ATTENTION destinations sans capacite (noms differents ?) : {sans_lits}")
    longue = (n.rename(columns={"valeur": "nuitees"})
              .merge(l[["cle", "annee", "valeur"]].rename(columns={"valeur": "lits"}),
                     on=["cle", "annee"], how="left")
              .drop(columns="cle").sort_values(["destination", "annee"]))
    Path("data/interim").mkdir(parents=True, exist_ok=True)
    longue.to_csv("data/interim/tourisme.csv", index=False)
    print(f"ingestion : {len(longue)} lignes (destination x annee) -> data/interim/tourisme.csv")


if __name__ == "__main__":
    main()