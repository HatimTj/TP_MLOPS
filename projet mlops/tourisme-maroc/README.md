# Prévision des nuitées touristiques au Maroc (MLOps · EMSI 5AISDR1)

Prévoir les nuitées hôtelières de l'année N+1 par destination, à partir des nuitées et de la capacité
en lits publiées par le Ministère du Tourisme (MTAESS) sur data.gov.ma (2012-2020, licence ODbL).
Le choc de 2020 sert de cas réel de dérive.

## Partie 1 — Données (terminée)
| Élément | Détail |
|---|---|
| Source | 2 tableaux XLSX MTAESS : nuitées et lits par destination |
| Volume | 12 destinations × 9 ans = 108 lignes |
| Découpage | train : années prédites 2014-2018 (60 lignes) · test : 2019 (12) · suivi : 2020 (12) |
| Versionnement | `data/brut` suivi par DVC (remote Google Drive partagé) |
| Tests | `pytest` : 20 tests (absence de fuite, cible N+1, années manquantes, lecture des fichiers) |
| Exploration | `outils_visuels/exploration_tourisme.ows` (Orange) + captures |

## Démarrage (Windows PowerShell, depuis la racine)
```
python -m venv .venv ; .\.venv\Scripts\Activate.ps1 ; pip install -r requirements.txt
dvc remote modify partage url "G:\My Drive\dvcstore-tourisme" --local   # si le chemin diffère
dvc pull data/brut.dvc
python src/ingerer.py
python src/preparer.py
python -m pytest -q
```

## Rôle de chaque outil
| Outil | Rôle |
|---|---|
| Git | code, paramètres, fichiers `.dvc` et `dvc.lock` |
| DVC | versionnement des XLSX bruts + pipeline |
| Orange | exploration visuelle avant modélisation |
| MLflow | suivi des runs, registre, alias staging / production |
| FastAPI | sert le modèle @production + application web/mobile |
| Docker | services mlflow (5000) et api (8000) |
| KNIME | client métier : bulletin Excel des prévisions |
## Partie 2 — Modèles, pipeline, quality gate (terminée)
| Élément | Détail |
|---|---|
| Pipeline | `dvc.yaml` : ingerer → preparer → entrainer → evaluer → valider (`dvc repro`) |
| Suivi | MLflow : expérience `tourisme-pipeline` (runs officiels) + `tourisme-exploration` (comparaison des 4 algorithmes) |
| Quality gate | `src/valider.py` : MAPE ≤ `seuil_max` **ET** MAPE < MAPE persistance. Refus → `exit 1`, `dvc repro` échoue |
| Registre | `prevision-nuitees` — v1 forêt aléatoire (@production), v2 arbre de décision (@staging) |
| Promotion | `src/promouvoir.py` : `@staging → @production`, retour arrière par `--version N` |

### Résultats sur les vraies données (12 destinations, test 2019)
| Modèle | MAPE | WAPE |
|---|---|---|
| Persistance (référence) | 0.0432 | 0.0445 |
| ridge | 0.0543 | 0.0440 |
| hist_gradient_boosting | 0.0470 | 0.0342 |
| **foret_aleatoire (v1, @production)** | **0.0318** | **0.0209** |
| arbre_decision (v2, @staging) | 0.0298 | 0.0209 |

`seuil_max` recalibré de 0.12 à **0.04** : la persistance se trompant déjà de 4,32 %,
un seuil à 12 % n'aurait rien protégé.

### Limites assumées
- **Le modèle ne hiérarchise pas les destinations.** La corrélation entre croissance
  prévue et croissance réelle 2019 est de **0.03**. Les modèles captent la tendance
  moyenne du secteur (≈ +4 %/an), pas un signal propre à chaque destination. Le
  classement de la route `/classement` est donc **indicatif**, pas prédictif.
- La v2 (arbre de profondeur 2) a la meilleure MAPE mais prédit **la même croissance
  pour les 12 destinations** : classement impossible. D'où le retour arrière vers la v1.
- L'écart 0.0298 / 0.0318 sur 12 points de test **n'est pas significatif**.
- L'algorithme a été choisi sur l'année de test, faute de données pour un jeu de
  validation séparé. 2020 n'a jamais servi ni à entraîner ni à choisir.
- `mape_derive` 2020 ≈ 3.05 (305 %) : rupture COVID, journalisée mais **non bloquante**
  pour le gate ; elle alimente la surveillance `/suivi` de la partie 3.

### Pour la partie 3 (service)
```
dvc pull data/brut.dvc
dvc repro -f    # params.yaml : algorithme foret_aleatoire  -> version 1
dvc repro -f    # params.yaml : algorithme arbre_decision   -> version 2
python src/promouvoir.py --version 1   # v1 en @production
```
L'API charge `models:/prevision-nuitees@production`. Les données de service
(`historique.csv`, `configuration.json`, `suivi.csv`) sont journalisées avec le modèle
dans `donnees_service/`.

**requirements.txt** : `opentelemetry` est figé en 1.45.0. En 1.46.0 les arguments de
`_logs.get_logger()` sont devenus keyword-only, ce que `fastapi` 0.165.1 ne suit pas —
le serveur MLflow et l'API FastAPI renvoient alors 500 sur toutes les routes.
