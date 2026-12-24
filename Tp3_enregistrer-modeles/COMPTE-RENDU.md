# TP 3 — Enregistrer modèles et artefacts dans MLflow — Compte rendu

## Résultats mesurés

### Étape 1 — Exécutions journalisées

| Exécution | n_estimators | max_depth | F1 | Artefacts |
|---|---|---|---|---|
| rf-200-8 | 200 | 8 | 0,8549 | confusion.png, importances.json, model/ |
| rf-300-12 | 300 | 12 | 0,8636 | confusion.png, importances.json, model/ |
| rf-500-16 | 500 | 16 | 0,8669 | confusion.png, importances.json, model/ |

Chaque exécution porte en tags `auteur`, `commit` (traçabilité du code) et
`jeu_de_donnees`, en plus des paramètres et métriques (f1, precision, recall, roc_auc).

### Étape 2 — Modèle packagé

Le dossier `model` produit par `log_model` contient :

```
MLmodel  conda.yaml  input_example.json  model.pkl  python_env.yaml  requirements.txt  serving_input_example.json
```

Le fichier `MLmodel` déclare les flavors (`python_function`, `sklearn`) et la signature
inférée automatiquement à partir de `input_example` :

```
'montant': double (required), 'anciennete': long (required),
'freq_24h': long (required), 'nuit': long (required)
```

### Étape 3 — Registre

| Version | F1 | Run |
|---|---|---|
| 1 | 0,8669 | rf-500-16 |
| 2 | 0,8636 | rf-300-12 |
| 3 | 0,8549 | rf-200-8 |

### Étape 4 — Alias

```
staging -> version 2
production -> version 1   (description : "validee par le metier le 12/03")
```

### Étape 5 — Retour arrière

```
servi : [1]     # production -> v2
servi : [1]     # production -> v1 (retour arriere)
```

Le code client (`src/retour_arriere.py`) n'a pas changé entre les deux appels : seule
l'affectation de l'alias `production` a bougé.

### Étape 6 — Service HTTP

```
$ curl -s -X POST http://127.0.0.1:8000/invocations -H "Content-Type: application/json" \
  -d '{"dataframe_records": [{"montant": 8500.0, "anciennete": 3, "freq_24h": 9, "nuit": 1}]}'
{"predictions": [1]}
```

### Étape 7 — Requête invalide

```
$ curl -s -X POST http://127.0.0.1:8000/invocations -H "Content-Type: application/json" \
  -d '{"dataframe_records": [{"montant": 8500.0, "anciennete": 3}]}'
{"error_code": "INVALID_PARAMETER_VALUE", "error_class": "SCHEMA_ENFORCEMENT_FAILED",
 "message": "... Model is missing inputs ['freq_24h', 'nuit']."}
```

La signature bloque la requête **avant** l'inférence, avec un message qui nomme
précisément les colonnes manquantes.

## Réponses aux questions

### 1. Trois éléments du dossier `model` en plus du fichier sérialisé, et leur utilité

- **`MLmodel`** : décrit les *flavors* disponibles (`python_function` générique,
  `sklearn` natif) et porte la **signature** (colonnes/types attendus en entrée et en
  sortie) ainsi qu'un exemple d'entrée. C'est ce fichier qui permet à n'importe quel
  outil MLflow (serveur HTTP, `pyfunc.load_model`, Databricks…) de savoir *comment*
  charger et appeler le modèle sans connaître scikit-learn.
- **`conda.yaml` / `python_env.yaml` / `requirements.txt`** : figent l'environnement
  d'exécution (version de Python, de scikit-learn, dépendances) dans lequel le modèle a
  été entraîné. Sans cela, recharger `model.pkl` six mois plus tard avec une autre version
  de scikit-learn peut échouer silencieusement ou donner des prédictions différentes.
- **`input_example.json` / `serving_input_example.json`** : un exemple réel d'entrée
  (ici 3 lignes de `Xte`), utile pour tester rapidement le service déployé et pour
  documenter le format attendu sans avoir à lire le code d'entraînement.

### 2. Différence entre une version et un alias ; pourquoi le service d'inférence utilise un alias ?

Une **version** est un numéro immuable attribué à un artefact modèle précis au moment de
son enregistrement (version 1, 2, 3…) : elle ne change jamais de sens. Un **alias**
(`staging`, `production`) est une étiquette **mobile** qu'on réaffecte librement d'une
version à une autre.

Le service d'inférence est configuré une fois pour toutes sur `models:/fraude@production`
et ne connaît jamais le numéro de version réel. Faire évoluer ce qui est servi — promouvoir
un candidat, revenir en arrière — se réduit alors à déplacer l'alias (`set_registered_model_alias`),
sans toucher à la configuration du service, sans redéploiement, sans reconstruire quoi
que ce soit. Si le service pointait directement sur un numéro de version, chaque changement
de modèle en production exigerait de modifier et redéployer la configuration du serveur.

### 3. Informations journalisées mobilisées pour expliquer une décision prise six mois plus tôt

- Les **paramètres** (`n_estimators`, `max_depth`) et les **métriques** (f1, precision,
  recall, roc_auc) de l'exécution qui a produit la version en question.
- Les **artefacts** : la matrice de confusion (`confusion.png`) pour visualiser le type
  d'erreurs commises, et `importances.json` pour justifier quelles variables ont pesé
  dans la décision du modèle.
- Les **tags** `commit` (code exact utilisé) et `jeu_de_donnees` (version des données),
  qui permettent de reconstruire l'état complet du dépôt et des données à cette date.
- La **description** de la version registrée (ex. « validée par le métier le 12/03 »),
  qui documente la décision humaine elle-même, pas seulement le résultat technique.

Sans ces éléments journalisés ensemble et liés à la version du modèle, retrouver le
« pourquoi » d'une décision ancienne obligerait à deviner ou à re-fouiller des historiques
Git et des notes éparses.

### 4. Pourquoi journaliser le commit Git et la version du jeu de données comme tags ?

Une métrique seule (« F1 = 0,8669 ») ne dit rien sur *comment* elle a été obtenue. Le
commit Git fixe le **code exact** (algorithme, prétraitement, hyperparamètres par défaut)
qui a produit ce résultat ; la version du jeu de données fixe les **données exactes**. Les
deux ensemble rendent l'exécution **reproductible** : on peut recréer l'environnement qui
a produit une version donnée, vérifier une anomalie, ou comparer deux exécutions en étant
certain qu'elles ne diffèrent que par ce qu'on a changé. Sans ce tag, deux exécutions au
même F1 pourraient provenir de code ou de données différents sans que rien ne le révèle.

### 5. Intérêt de la signature du modèle pour l'équipe qui développera l'API au TP 10

La signature transforme un modèle « boîte noire » en **contrat explicite** : elle dit sans
ambiguïté quelles colonnes, dans quel ordre, avec quels types, l'API doit fournir en
entrée, et quelle forme prendra la sortie. L'équipe du TP 10 peut donc écrire son client
HTTP sans lire le code d'entraînement ni deviner le format attendu, et le serveur
d'inférence **rejette automatiquement** (comme à l'étape 7) toute requête mal formée avec
un message explicite — au lieu de planter plus loin dans le pipeline avec une erreur
incompréhensible (ou pire, de renvoyer silencieusement une prédiction fausse sur des
colonnes mal alignées). La signature découple ainsi le développement de l'API de
l'implémentation interne du modèle.
