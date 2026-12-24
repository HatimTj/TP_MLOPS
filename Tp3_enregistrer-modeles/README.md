# TP 3 — Enregistrer modèles et artefacts dans MLflow — Correction

## Contenu du dossier

| Fichier | Rôle |
|---|---|
| `src/train_complet.py` | Étape 1 — entraîne, journalise params/métriques/tags/artefacts et package le modèle avec sa signature |
| `src/registre.py` | Étape 3 — enregistre les 3 meilleures exécutions comme versions du modèle `fraude` |
| `src/alias.py` | Étape 4 — pose les alias `staging` (v2) et `production` (v1), documente la v1 |
| `src/retour_arriere.py` | Étape 5 — démontre le retour arrière par simple déplacement de l'alias `production` |
| `data/transactions.csv` | Jeu de données (identique au TP 2) |
| `reports/` | Artefacts produits : `confusion.png`, `importances.json`, trace des appels HTTP, état du registre |
| `requirements.txt` / `constraints.txt` | Dépendances directes / versions exactes de l'environnement (hérité du TP 2) |
| `COMPTE-RENDU.md` | Résultats obtenus, réponses aux 5 questions |

## Écart assumé avec l'énoncé (portage macOS)

L'énoncé est écrit pour PowerShell/Windows ; commandes converties en bash/zsh. Par ailleurs
un serveur MLflow est **déjà** démarré sur le port 5000 pour le TP 1 et sur le port 5001
pour le TP 2 sur cette machine. Pour garder chaque TP strictement indépendant (son propre
`mlflow.db` / `mlartifacts`), ce TP utilise son **propre serveur sur le port 5002** plutôt
que de partager celui du port 5000 prescrit par l'énoncé. Le comportement observé est
identique (mêmes commandes mlflow, seul le port change).

## Marche à suivre

```bash
# 0. environnement (une seule fois) — Python 3.11
python3.11 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -c constraints.txt

# serveur MLflow dédié au TP3 — TERMINAL 1, à laisser ouvert
mlflow server --host 127.0.0.1 --port 5002 \
  --backend-store-uri sqlite:///mlflow.db \
  --default-artifact-root ./mlartifacts

# TERMINAL 2 (venv activé)
# étape 1 — 3 exécutions journalisées (params, métriques, tags, artefacts, modèle signé)
for p in "200 8" "300 12" "500 16"; do python src/train_complet.py $p; done

# étape 2 — inspecter le modèle packagé
find mlartifacts -name MLmodel | head -1 | xargs dirname | xargs ls
find mlartifacts -name MLmodel | head -1 | xargs head -30

# étape 3 — enregistrer les 3 meilleures exécutions comme versions
python src/registre.py

# étape 4 — alias staging/production
python src/alias.py

# étape 5 — retour arrière sans reconstruire
python src/retour_arriere.py

# étape 6 — servir le modèle promu en HTTP (TERMINAL 3, venv activé)
export MLFLOW_TRACKING_URI="http://127.0.0.1:5002"
mlflow models serve -m 'models:/fraude@production' -p 8000 --env-manager local

# TERMINAL 2 — appel valide
curl -s -X POST http://127.0.0.1:8000/invocations \
  -H 'Content-Type: application/json' \
  -d '{"dataframe_records": [{"montant": 8500.0, "anciennete": 3, "freq_24h": 9, "nuit": 1}]}'

# étape 7 — appel invalide (colonnes manquantes)
curl -s -X POST http://127.0.0.1:8000/invocations \
  -H 'Content-Type: application/json' \
  -d '{"dataframe_records": [{"montant": 8500.0, "anciennete": 3}]}'
```

**Piège rencontré et corrigé** : `mlflow.sklearn.log_model` sérialise par défaut avec `skops`
depuis MLflow 3.x ; `skops` refuse de recharger lui-même un `RandomForestClassifier` (type
`sklearn.tree._tree.Tree` jugé non sûr), ce qui fait échouer `log_model`. Le script force donc
`serialization_format='pickle'`, qui correspond aussi au `model.pkl` attendu par l'énoncé.

**Piège rencontré et corrigé** : `mlflow models serve --env-manager local` exécute `uvicorn`
via un sous-shell qui suit le `PATH` courant ; sans activer le venv avant de lancer la
commande, c'est l'installation Python globale (sans mlflow) qui était trouvée en premier.
Il faut lancer `mlflow models serve` depuis un shell où `source .venv/bin/activate` a
déjà été exécuté.

**Piège rencontré et corrigé** : la signature inférée déclare `montant` en `double` (les
montants du jeu de données sont décimaux). Un appel client avec `montant: 8500` (entier)
est rejeté par l'enforcement de schéma (`Can not safely convert int64 to float64`) — il
faut envoyer `8500.0`. C'est une illustration supplémentaire, non prévue explicitement par
l'énoncé à cette étape, de ce que l'étape 7 vient démontrer.

## Résultats obtenus (macOS, Python 3.11.2, MLflow 3.16.1, scikit-learn 1.9.1)

Voir `COMPTE-RENDU.md`.
