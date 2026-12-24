# TP 4 — Versionner données et expérimentations avec DVC

Correction du TP 4, construite sur le pipeline du TP 2 (`src/preparer.py`,
`src/entrainer.py`, `src/evaluer.py`, `params.yaml`, `data/transactions.csv`).

## Reproduire

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

dvc pull        # recupere data/transactions.csv, data/prepare, models/model.pkl, reports/confusion.png
dvc repro       # rejoue le pipeline si necessaire (cache sinon)
dvc dag         # graphe des etapes
dvc metrics show
dvc exp show --only-changed
```

Le stockage distant par défaut est `/tmp/dvcstore` (voir `.dvc/config`) ; recréez-le avec
`mkdir -p /tmp/dvcstore` si vous clonez sur une nouvelle machine.

## Contenu

- `dvc.yaml` / `dvc.lock` — pipeline en trois étapes (`preparer` → `entrainer` → `evaluer`)
- `data/transactions.csv.dvc` — pointeur DVC vers le jeu de données (tags `v1`, `v2`, `v3`)
- `COMPTE-RENDU.md` — déroulé complet des 8 étapes avec les sorties réelles, les deux bugs
  corrigés dans `src/entrainer.py` / `src/evaluer.py` / `dvc.yaml`, et les réponses aux 5
  questions du sujet
