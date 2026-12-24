# TP 1 — Découvrir la boîte à outils MLOps — Correction

## Contenu du dossier

| Fichier | Rôle |
|---|---|
| `donnees.py` | Étape 1 — génère `data/transactions.csv` (5000 lignes, graine fixe) |
| `src/train.py` | Étapes 3-4 — entraîne un RandomForest et journalise dans MLflow |
| `src/register.py` | Étape 5 — enregistre la **meilleure** exécution et pose l'alias `@production` |
| `src/predict.py` | Étape 6 — recharge le modèle par son alias et prédit |
| `run_tp1.sh` | Étape 8 — rejoue tout le TP en une commande |
| `COMPTE-RENDU.md` | Réponses aux 5 questions |

## Marche à suivre

```bash
# 0. environnement (une seule fois)
python -m venv .venv && source .venv/bin/activate
pip install mlflow dvc scikit-learn pandas numpy joblib

# 1. données
python donnees.py

# 2. serveur MLflow — TERMINAL 1, à laisser ouvert
mlflow server --host 127.0.0.1 --port 5000 \
  --backend-store-uri sqlite:///mlflow.db \
  --default-artifact-root ./mlartifacts

# 3-4. entraînements — TERMINAL 2
./run_tp1.sh

# 5. registre + alias
python src/register.py

# 6. rechargement par alias
python src/predict.py

# 7. versioning des données
git init && dvc init
dvc add data/transactions.csv
cat data/transactions.csv.dvc
```

## Écarts assumés avec l'énoncé

**Étape 5 — le Run ID n'est plus copié à la main.** L'énoncé fait coller un `RUN_ID` relevé
dans l'interface. `src/register.py` retrouve la meilleure exécution par
`client.search_runs(order_by=['metrics.f1_test DESC'])`. C'est reproductible, scriptable, et
c'est le geste réel en MLOps : la promotion doit pouvoir tourner sans humain dans la boucle.

**Étape 7 — `git init` avant `dvc init`.** L'ordre de l'énoncé est le bon : `dvc init` exige
un dépôt Git existant, sinon il échoue avec *"failed to initiate DVC - ... is not tracked by
any supported SCM tool"*. En cas de besoin : `dvc init --no-scm` (déconseillé, on perd le
lien code/données).

## Erreur de l'énoncé corrigée (étape 6)

Le code de l'étape 6 **échoue tel quel** avec MLflow 3.x :

```
MlflowException: Failed to enforce schema of data ... Error: Incompatible input
types for column montant. Can not safely convert int64 to float64.
```

`donnees.py` écrit `montant` avec `np.round(...)`, donc en **float**. La signature du
modèle, déduite automatiquement par `autolog`, déclare `montant: double`. L'énoncé écrit
ensuite `{'montant': 8500}` — un **int64** — et MLflow refuse la conversion implicite
int → float, qui peut perdre de l'information.

Correction dans `src/predict.py` : `'montant': 8500.0`. La prédiction rend alors bien `[1]`.

C'est une illustration utile du cours : la signature du modèle est un **contrat**, et c'est
précisément son rôle d'attraper ce genre d'écart entre les données d'entraînement et celles
d'inférence avant qu'il ne produise une prédiction silencieusement fausse.

## Pièges rencontrés

- **MLflow refuse `./mlruns`.** Le `--backend-store-uri sqlite:///mlflow.db` est obligatoire
  pour que le **registre de modèles** fonctionne : un backend fichier ne supporte pas
  l'enregistrement de modèles (`INVALID_PARAMETER_VALUE: Model registry functionality is
  unavailable`).
- **Ordre des colonnes à l'inférence.** Le DataFrame de `predict.py` doit reprendre les
  colonnes dans l'ordre de l'entraînement (`montant, anciennete, freq_24h, nuit`), sinon la
  signature du modèle déclenche un avertissement, voire une erreur de schéma.
- **`autolog` journalise déjà un modèle** sous l'artefact `model` : c'est ce chemin
  (`runs:/<id>/model`) qu'utilise `register_model`. Pas besoin d'appeler `log_model` à la main.
