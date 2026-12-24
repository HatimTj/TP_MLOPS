"""Regarder la structure reelle des fichiers avant de lancer le pipeline.
Usage : python src/inspecter.py               -> chaque fichier de data/brut
        python src/inspecter.py chemin.xlsx   -> un fichier precis
"""
import sys
from pathlib import Path

import pandas as pd

fichiers = [Path(sys.argv[1])] if len(sys.argv) > 1 else sorted(Path("data/brut").rglob("*.xls*"))
for f in fichiers:
    print(f"\n##### {f}")
    for nom, df in pd.read_excel(f, sheet_name=None, header=None).items():
        print(f"--- onglet '{nom}' : {df.shape[0]} lignes x {df.shape[1]} colonnes")
        print(df.to_string(max_cols=14, max_colwidth=18))