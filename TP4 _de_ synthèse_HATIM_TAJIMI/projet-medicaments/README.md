# TP de synthèse — Projet « Médicaments » — Correction

## Contenu du dossier

| Fichier | Rôle |
|---|---|
| `data/brut/ref-des-medicaments-cnops-2014.csv` | Jeu de données CNOPS (export CSV du XLSX data.gov.ma, mêmes 5 917 lignes) |
| `src/variables.py` | Fonction unique `construire_variables` : tableau brut → variables numériques + cible (phase A.3) |
| `src/explorer.py` | Phase A — exploration (dimensions, valeurs manquantes, répartitions, statistiques) |
| `src/comparer_algorithmes.py` | Phase B — 7 algorithmes de 7 familles, tracés dans `medicaments-exploration` |
| `src/preparer.py` | Phase C, étape 1 — écrit `data/prepare/train.csv` et `test.csv` |
| `src/entrainer.py` | Phase C, étape 2 — entraîne le modèle choisi par `params.yaml` |
| `src/evaluer.py` | Phase C, étape 3 — écrit `reports/metrics.json` et `reports/confusion.png` |
| `pipeline.py` | Orchestre les 3 étapes en runs imbriqués, applique la règle de validation, enregistre le modèle |
| `src/registre.py` | Phase D — alias `production`/`staging`, promotion, retour arrière |
| `params.yaml` | Tous les réglages : découpage, algorithme, hyperparamètres, seuil de validation |
| `MLproject` | Rend le pipeline rejouable par `mlflow run .` |
| `reports/` | Artefacts produits : `confusion.png`, `metrics.json`, `appels_http.txt`, `registre.txt` |
| `requirements.txt` / `constraints.txt` | Dépendances directes / versions exactes de l'environnement |
| `COMPTE-RENDU.md` | Résultats obtenus, tableau de synthèse, réponses aux 6 questions |

## Écarts assumés avec l'énoncé (portage macOS + environnement partagé)

- **Données** : l'énoncé demande de télécharger le XLSX sur data.gov.ma et de vérifier son empreinte MD5. Le fichier fourni ici est l'export **CSV** de cette même ressource (`ref-des-medicaments-cnops-2014(Réf.csv`, encodage **ISO-8859-1**, séparateur `;`) : mêmes 5 917 lignes et 12 colonnes, mêmes valeurs (vérifié par les points de contrôle de la phase A, tous conformes). Son empreinte MD5 diffère donc nécessairement de celle du XLSX d'origine ; licence et date de mise à jour sont à relever sur la fiche du portail comme demandé.
- **Port du serveur MLflow** : cette machine fait déjà tourner, en permanence, un serveur MLflow par TP précédent (TP1 → port 5000, TP2 → port 5001, TP3 → port 5002). Pour garder ce TP strictement indépendant (son propre `mlflow.db` / `mlartifacts/`), le serveur de ce projet tourne sur le **port 5003** plutôt que le port 5000 prescrit par l'énoncé. Comportement identique, seul le port change.
- **Port du service HTTP** : pour la même raison (port 8000 déjà occupé par le service du TP3), le modèle est servi sur le **port 8001**.
- **Environnement Python** : commandes converties en bash/zsh (l'énoncé est écrit pour PowerShell/Windows).

## Marche à suivre

```bash
# 0. environnement (une seule fois) — Python 3.11
python3.11 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -c constraints.txt

# serveur MLflow dédié — TERMINAL 1, à laisser ouvert
mlflow server --host 127.0.0.1 --port 5003 \
  --backend-store-uri sqlite:///mlflow.db \
  --default-artifact-root ./mlartifacts

# TERMINAL 2 (venv activé)
export MLFLOW_TRACKING_URI="http://127.0.0.1:5003"

# phase A — vérification des données + exploration
md5 data/brut/ref-des-medicaments-cnops-2014.csv        # ou md5sum sous Linux
python src/explorer.py

# phase B — comparaison de 7 algorithmes (4 minimum exigés par l'énoncé)
python src/comparer_algorithmes.py

# phase C — pipeline en 3 étapes, règle de validation
python pipeline.py                                       # modele: hist_gb dans params.yaml -> accepte (v1)
# defi : provoquer un refus volontaire
sed -i '' 's/modele: hist_gb/modele: arbre_simple/' params.yaml
python pipeline.py; echo "code de sortie : $?"            # -> refuse, code de sortie != 0
# 2e version, plus simple, qui passe quand meme le seuil
sed -i '' 's/modele: arbre_simple/modele: hist_gb_simple/' params.yaml
python pipeline.py                                        # -> accepte (v2)
sed -i '' 's/modele: hist_gb_simple/modele: hist_gb/' params.yaml   # on revient au meilleur reglage

# relance du pipeline comme MLproject, sans nouvel environnement
mlflow run . --env-manager local --experiment-name medicaments-pipeline

# phase D — alias, promotion, retour arriere
python src/registre.py | tee reports/registre.txt

# phase D — servir le modele production en HTTP (TERMINAL 3, venv active)
export MLFLOW_TRACKING_URI="http://127.0.0.1:5003"
mlflow models serve -m 'models:/medicament-generique@production' -p 8001 --env-manager local

# TERMINAL 2 — appel valide (un generique reel + un princeps reel)
curl -s -X POST http://127.0.0.1:8001/invocations -H 'Content-Type: application/json' \
  -d '{"dataframe_records": [{"DOSAGE1": 5.0, "PPV": 36.2, "PH": 22.6, "PRIX_BR": 36.2, "TAUX_REMBOURSEMENT": 0.7, "dosage_manquant": 0.0, "nb_presentations_dci": 14.0, "ppv_relatif_dci": 1.1003, "ecart_ppv_ph": 13.6}, {"DOSAGE1": 40.0, "PPV": 239.0, "PH": 0.0, "PRIX_BR": 239.0, "TAUX_REMBOURSEMENT": 0.7, "dosage_manquant": 1.0, "nb_presentations_dci": 4.0, "ppv_relatif_dci": 1.2010, "ecart_ppv_ph": 239.0}]}'

# appel invalide (variables manquantes)
curl -s -X POST http://127.0.0.1:8001/invocations -H 'Content-Type: application/json' \
  -d '{"dataframe_records": [{"DOSAGE1": 5.0, "PPV": 36.2}]}'
```

**Piège rencontré et corrigé — types non approuvés (skops)** : `mlflow.sklearn.log_model` sérialise par
défaut avec `skops` depuis MLflow 3.x ; `skops` refuse par défaut de recharger les objets internes de
`DecisionTreeClassifier` et `HistGradientBoostingClassifier` (`sklearn.tree._tree.Tree` et
`sklearn.ensemble._hist_gradient_boosting.predictor.TreePredictor`, jugés non sûrs). `pipeline.py` déclare donc
ces deux types dans `skops_trusted_types=[...]` lors du `log_model` — lire le message d'erreur jusqu'au bout
indique exactement quel paramètre ajouter et quel type déclarer.

**Piège rencontré et corrigé — `mlflow run` et l'expérience active** : lancé sans `--experiment-name`,
`mlflow run .` échoue avec *"active experiment ID does not match environment run ID"* : le run que `mlflow run`
crée appartient à l'expérience par défaut (id 0), alors que `pipeline.py` appelle ensuite
`mlflow.set_experiment('medicaments-pipeline')`. Il faut passer `--experiment-name medicaments-pipeline` à la
commande pour que les deux coïncident.

**Piège rencontré et corrigé — encodage du CSV** : le fichier source est encodé en **ISO-8859-1** (le `µ` de
l'unité `µG` n'est pas valide en UTF-8). `pd.read_csv(..., encoding='latin-1')` dans `lire_brut`.

**Piège rencontré et corrigé — un seul arbre ne suffit pas** : `DecisionTreeClassifier` seul plafonne vers
F1 ≈ 0,73 quelle que soit sa profondeur (testé de 6 à aucune limite) : il ne peut pas servir de « 2ᵉ version plus
simple qui passe le seuil ». La 2ᵉ version du registre reprend donc le même algorithme que le meilleur
(`HistGradientBoostingClassifier`) avec un réglage nettement plus léger (`hist_gb_simple` : 100 itérations,
profondeur 4, contre 300 itérations profondeur 6) — un « réglage plus simple » au sens de l'énoncé, qui passe le
seuil (F1 = 0,7627) sans être le meilleur.

**Piège rencontré et corrigé — division par zéro sur les prix nuls** : certains `PPV` valent 0 pour un groupe de
molécule entier (prix non défini / gratuit). La variable `ppv_relatif_dci` ajoute un epsilon (`+ 1e-6`) au
dénominateur pour éviter une division par zéro silencieuse (`inf`/`NaN` propagés dans le modèle).

## Résultats obtenus (macOS, Python 3.11.2, MLflow 3.16.1, scikit-learn 1.9.1, pandas 3.0.6)

Voir `COMPTE-RENDU.md`.
