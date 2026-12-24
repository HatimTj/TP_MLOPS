# TP 2 — Mettre en œuvre un pipeline MLOps simple — Correction

## Contenu du dossier

| Fichier | Rôle |
|---|---|
| `params.yaml` | Étape 1 — **tous** les réglages (découpage, modèle, seuil de validation, contraintes du défi) |
| `src/valider.py` | Défi 3 — étape 0 : contrôle les données brutes avant toute préparation |
| `src/preparer.py` | Étape 2 — découpage train / test → `data/prepare/{train,test}.csv` |
| `src/entrainer.py` | Étape 3 — entraîne le modèle → `models/model.pkl` |
| `src/evaluer.py` | Étape 4 — F1 / précision / rappel → `reports/metrics.json` + `reports/confusion.png` |
| `pipeline.py` | Étape 5 — orchestre les étapes (exécution parente + enfants MLflow) et applique la règle de validation |
| `MLproject` | Étape 7 — rend le pipeline rejouable par `mlflow run .` |
| `src/mesurer.py`, `pipeline_defi.py` | Défi 1 — taille et latence du modèle, journalisées sur le serveur de la salle |
| `src/seuil_cout.py` | Défi 2 — seuil de décision qui minimise le coût métier |
| `donnees.py` | Copie du TP 1 : régénère `data/transactions.csv` à l'identique (graine fixe) |
| `requirements.txt` / `constraints.txt` | Dépendances directes / versions exactes de **tout** l'environnement |
| `COMPTE-RENDU.md` | Schéma du pipeline, réponses aux 6 questions, analyse des défis |

## Marche à suivre

```bash
# 0. environnement (une seule fois) — Python 3.11
python3.11 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -c constraints.txt
python donnees.py                       # seulement si data/transactions.csv est absent

# serveur MLflow — TERMINAL 1, à laisser ouvert
mlflow server --host 127.0.0.1 --port 5000 \
  --backend-store-uri sqlite:///mlflow.db \
  --default-artifact-root ./mlartifacts

# TERMINAL 2 (venv activé)
python pipeline.py                      # étape 5 : valider -> preparer -> entrainer -> evaluer -> registre

# étape 6 : garde-fou (macOS : sed -i '' ; Linux : sed -i)
sed -i '' 's/max_depth: 12/max_depth: 2/' params.yaml
python pipeline.py; echo "code de sortie : $?"      # modele refuse, code 1
sed -i '' 's/max_depth: 2/max_depth: 12/' params.yaml

# étape 7 : pipeline portable
export MLFLOW_TRACKING_URI=http://127.0.0.1:5000
mlflow run . --env-manager local --experiment-name tp2-pipeline
```

### Défis

```bash
# défi 1 — base, puis modèle optimisé (modele: logreg_log dans params.yaml)
export MLFLOW_TRACKING_URI=http://IP_DU_PROF:5000     # serveur de la salle (127.0.0.1 par défaut)
python pipeline_defi.py binome-XX

# défi 2
python src/seuil_cout.py

# défi 3
python src/valider.py                                 # validation OK
python src/valider.py data/transactions_corrompu.csv  # VALIDATION ECHOUEE, code 1
```

## Résultats obtenus (macOS 12.7, x86_64, Python 3.11.2, MLflow 3.16.1)

| Étape | Sortie |
|---|---|
| 2 — préparation | `3750 lignes train / 1250 lignes test` |
| 4 — évaluation | `{'f1': 0.8636, 'precision': 0.8769, 'recall': 0.8507}` |
| 5 — pipeline | `modele accepte (F1 0.8636 >= 0.82) et enregistre` → `fraude-tp2` v1 |
| 6 — garde-fou | `modele refuse : F1 0.2013 < seuil 0.82`, code de sortie 1, tag `statut=refuse` |
| 7 — `mlflow run` | `fraude-tp2` v2, `=== Run (...) succeeded ===` |
| Défi 3 dans le pipeline | données corrompues : arrêt à `valider`, code 1 ; données saines : `fraude-tp2` v3 |
| Défi 1 | base 8,15 Mo / 48,9 ms → `logreg_log` **F1 0,8655 / 0,004 Mo / 5,1 ms**, contraintes OK |
| Défi 2 | seuil 0,06 : 7 600 MAD au lieu de 20 800 (−63 %), fausses alertes 16 → 112 |

## Écarts assumés avec l'énoncé

**`entrainer.py` choisit son algorithme dans `params.yaml`** (`modele: random_forest | logreg_log`).
Le défi 1 autorise à changer d'algorithme ; le mettre en paramètre plutôt que réécrire le
script garde le modèle de base intact (les sorties des étapes 2 à 7 restent celles de
l'énoncé) et laisse la trace du choix dans MLflow (`log_params`).
Le modèle `logreg_log` est un `sklearn.Pipeline` : la transformation `log10(montant)` est
**dans** l'artefact, donc `evaluer.py` et `mesurer.py` n'ont pas besoin d'être modifiés.

**`valider` est en tête de `pipeline.py`** (défi 3) : la parente a donc quatre enfants.

**`pipeline_defi.py` lit l'adresse du serveur dans `MLFLOW_TRACKING_URI`** au lieu d'avoir
`IP_DU_PROF` en dur : le même fichier sert en local et en salle, sans modification.

**`seuil_cout.py` convertit les compteurs en `int`.** Avec numpy 2, `confusion_matrix(...).ravel()`
rend des `np.int64`, et l'affichage devient `(np.int64(20800), ...)` au lieu de `(20800, 20, 16)`.

## Pièges rencontrés

- **`sed -i` sur macOS.** Le `sed` BSD exige un suffixe de sauvegarde : `sed -i '' 's/…/…/'`.
  La commande de l'énoncé (`sed -i 's/…/…/'`) échoue avec *"invalid command code"*.
- **`python` dans `subprocess`.** `pipeline.py` lance `python src/….py` : c'est le `python`
  du `PATH`. Sans venv activé, les étapes tournent avec un autre interpréteur (ou échouent
  faute de `yaml`). Toujours `source .venv/bin/activate` avant.
- **Installation sur macOS 12 / Intel.** Sans contrainte, pip résout des versions récentes
  de dépendances (ex. `cryptography`) qui n'ont plus de wheel pour cette plateforme et tente
  une compilation Rust interminable. `constraints.txt` (le `pip freeze` du TP 1) fige
  toutes les versions transitives sur des wheels qui existent : installation en ~1 min.
- **`mlflow run`** sans `--experiment-name` → *"active experiment ID does not match"* ;
  sans `--env-manager local` → tentative de recréer un environnement conda.
