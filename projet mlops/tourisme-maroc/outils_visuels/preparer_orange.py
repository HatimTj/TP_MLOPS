"""Copie de train.csv pour Orange, avec les roles dans les noms de colonnes
(c# = cible, m# = meta) : plus besoin de les regler a la main dans Orange.
Ecrit dans data/interim/ et NON dans data/prepare/, qui est une sortie du pipeline DVC
(un fichier en plus dans data/prepare changerait son empreinte)."""
import pandas as pd

META = ["destination", "annee", "annee_cible", "nuitees", "nuitees_suivantes"]
t = pd.read_csv("data/prepare/train.csv")
t = t.rename(columns={"cible": "c#cible", **{c: f"m#{c}" for c in META}})
t.to_csv("data/interim/train_orange.csv", index=False)
print("data/interim/train_orange.csv cree")