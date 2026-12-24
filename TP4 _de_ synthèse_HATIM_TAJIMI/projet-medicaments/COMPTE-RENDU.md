# TP de synthèse — Projet « Médicaments » — Compte rendu

## Page de garde

- Nom : Hatim Tajimi
- Projet : prédiction générique / princeps — référentiel des médicaments CNOPS
- Système : macOS, Python 3.11.2
- Versions : MLflow 3.16.1 · scikit-learn 1.9.1 · pandas 3.0.6 · numpy 2.4.6

## Les données

- **Source** : data.gov.ma (Portail de l'Open Data au Maroc), jeu de données « Référentiel des médicaments »,
  producteur CNOPS. Ressource utilisée : export CSV de `ref-des-medicaments-cnops-2014.xlsx`
  (encodage ISO-8859-1, séparateur `;`).
- **Contenu** : 5 917 lignes, 12 colonnes, une ligne par présentation de médicament.

### Exploration (phase A)

```
Dimensions : (5917, 12)
Valeurs manquantes :  DOSAGE1 181, UNITE_DOSAGE1 171 (aucune ailleurs)
Cible : P 3031, G 2886
Taux de remboursement : 70% -> 3940, 0% -> 1977
Prix public (PPV) : médiane 65.40, max 38480.00
Molécules (DCI1) différentes : 1134
```

Tous les points de contrôle de l'énoncé sont vérifiés à l'identique.

### Préparation des variables (fonction unique `construire_variables`)

- **Prix** (`PPV`, `PH`, `PRIX_BR`) : texte `"2 882,00   "` → nombre, `" -   "` (prix nul) → `0.0`.
- **Taux de remboursement** : `"70%"` → `0.70`.
- **Dosage** (`DOSAGE1`) : valeurs non numériques et manquantes convertis en `NaN` puis imputés par la médiane ;
  une variable `dosage_manquant` (0/1) garde la trace de l'imputation.
- **Deux variables construites supplémentaires**, calculées par groupe sur `DCI1` (molécule) sans jamais
  utiliser la cible :
  - `nb_presentations_dci` : nombre de présentations qui partagent la même molécule (plus un générique a de
    concurrents, plus ce nombre est élevé) ;
  - `ppv_relatif_dci` : prix public rapporté au prix médian de sa molécule (un générique est, en moyenne, moins
    cher que le princeps de la même molécule) ;
  - `ecart_ppv_ph` : écart entre prix public et prix hôpital.

9 variables numériques au total (7 exigées), dont 4 construites (2 exigées).

## Phase B — Comparaison de 7 algorithmes (medicaments-exploration)

Un seul découpage (`test_size=0.25`, `random_state=42`), StandardScaler dans un `Pipeline` pour les algorithmes
sensibles à l'échelle (régression logistique, k-NN, SVM, réseau de neurones) afin d'éviter toute fuite du test
vers l'entraînement.

| Algorithme | Famille | F1 | Précision | Rappel | Durée |
|---|---|---|---|---|---|
| **hist_gradient_boosting** | boosting de gradient | **0,7920** | 0,7704 | 0,8150 | 0,77 s |
| arbre_decision | arbre seul | 0,7342 | 0,6799 | 0,7980 | 0,02 s |
| knn | plus proches voisins | 0,7257 | 0,6864 | 0,7698 | 0,02 s |
| reseau_neurones | réseau de neurones | 0,7240 | 0,6769 | 0,7782 | 3,06 s |
| svm | machine à vecteurs de support | 0,7012 | 0,7262 | 0,6780 | 0,72 s |
| logreg | modèle linéaire | 0,6652 | 0,7028 | 0,6314 | 0,11 s |
| bayes_naif | bayésien naïf | 0,6492 | 0,4807 | 1,0000 | 0,01 s |

**Choix justifié par les chiffres** : `HistGradientBoostingClassifier` est le seul algorithme qui franchit le
seuil de 0,75 (F1 = 0,7920), avec le meilleur F1, la meilleure précision *et* le meilleur rappel — pas un
compromis, un gain sur toute la ligne. Il est retenu comme algorithme de la phase C. Ces chiffres sont cohérents
avec la fourchette donnée par l'énoncé (logreg ≈ 0,66 ; meilleur boosting jusqu'à 0,81).

*Bonus — apport de la variable construite `nb_presentations_dci`* (relancé sur le même découpage) :

| | logreg | hist_gradient_boosting |
|---|---|---|
| avec `nb_presentations_dci` | 0,6652 | 0,7920 |
| sans `nb_presentations_dci` | 0,6334 | 0,7284 |

Sans cette variable, même le meilleur algorithme plafonne sous le seuil (0,7284 < 0,75), exactement comme
l'annonce l'énoncé (« les meilleurs algorithmes plafonnent vers 0,72 »).

## Phase C — Pipeline reproductible (medicaments-pipeline)

```
preparation : 4437 lignes train / 1480 lignes test
```

| Exécution | Algorithme | F1 | Résultat |
|---|---|---|---|
| 1 | `hist_gb` (300 it., profondeur 6, lr 0,08) | 0,7867 | **accepté** → registre v1 |
| 2 | `arbre_simple` (profondeur 2, volontaire) | 0,6949 | **refusé**, tag `statut=refuse`, code de sortie 1 |
| 3 | `hist_gb_simple` (100 it., profondeur 4, lr 0,1) | 0,7627 | **accepté** → registre v2 |

Le run parent `pipeline` se déplie dans l'interface et montre ses 3 enfants (`preparer`, `entrainer`,
`evaluer`) ; le run refusé porte le tag `statut=refuse` et ne crée aucune version au registre.

`mlflow run . --env-manager local --experiment-name medicaments-pipeline` (nécessaire pour que l'expérience
active corresponde au run créé par `mlflow run`, sinon erreur *"active experiment ID does not match"*) :

```
2026/10/08 ... === Run (ID '81876fd1...') succeeded ===
```

rejoue intégralement le pipeline (même F1 = 0,7867, nouvelle version créée) sans recréer d'environnement.

## Phase D — Signature, registre, alias, service

### Signature du modèle

Dossier `mlartifacts/.../artifacts/` : `MLmodel`, `conda.yaml`, `python_env.yaml`, `requirements.txt`,
`model.skops`, `input_example.json`, `serving_input_example.json`, `registered_model_meta`.

```
inputs  : 9 colonnes, toutes 'double' (DOSAGE1, PPV, PH, PRIX_BR, TAUX_REMBOURSEMENT,
          dosage_manquant, nb_presentations_dci, ppv_relatif_dci, ecart_ppv_ph)
outputs : 1 colonne 'long'
```

Conforme au point de contrôle : autant d'entrées que de variables, toutes `double`, sortie `long`.

### Registre (`reports/registre.txt`)

```
Versions au registre (F1 decroissant) :
  version 1 - F1 0.7867
  version 2 - F1 0.7627
staging -> version 2
production -> version 1
servi (production) : [1 0]
servi (apres promotion de la v2) : [1 0]
servi (apres retour arriere sur la v1) : [1 0]
```

La version 1 (meilleur réglage) reçoit l'alias `production` et une description ; la version 2 (réglage plus
léger, passe quand même le seuil) reçoit `staging`. La prédiction est faite pour deux médicaments réels du
fichier : **BENCLAMID** (générique, molécule GLIBENCLAMIDE) et **PRETERAX** (princeps, molécule
INDAPAMIDE/PERINDOPRIL) — les deux versions répondent correctement `[1, 0]`. Lors de la simulation
(promotion de la v2 puis retour arrière sur la v1), le code client (`src/registre.py`) n'a pas changé d'une
ligne : seule l'affectation de l'alias `production` a bougé.

### Service HTTP (port 8001 — `reports/appels_http.txt`)

```
=== Appel valide (BENCLAMID generique + PRETERAX princeps) ===
$ curl -s -X POST http://127.0.0.1:8001/invocations -H "Content-Type: application/json" -d '{...}'
{"predictions": [1, 0]}

=== Appel invalide (variables manquantes) ===
$ curl -s -X POST http://127.0.0.1:8001/invocations -H "Content-Type: application/json" \
  -d '{"dataframe_records": [{"DOSAGE1": 5.0, "PPV": 36.2}]}'
{"error_code": "INVALID_PARAMETER_VALUE", "error_class": "SCHEMA_ENFORCEMENT_FAILED",
 "message": "... Model is missing inputs ['PH', 'PRIX_BR', 'TAUX_REMBOURSEMENT', 'dosage_manquant',
 'nb_presentations_dci', 'ppv_relatif_dci', 'ecart_ppv_ph']."}
```

La signature bloque la requête incomplète **avant** toute inférence, avec un message qui nomme précisément
les colonnes manquantes — le modèle n'est jamais appelé avec des données mal formées.

## Difficultés rencontrées

Voir la section « Pièges rencontrés et corrigés » de `README.md` : encodage ISO-8859-1 du CSV, types non
approuvés par `skops` pour les modèles à base d'arbres, expérience active de `mlflow run`, division par zéro sur
les groupes de prix nuls, et l'impossibilité d'atteindre le seuil avec un arbre de décision seul (d'où le choix
d'un réglage plus léger du même algorithme pour la 2ᵉ version du registre plutôt qu'un algorithme plus faible).

## Réponses aux questions

### 1. Pourquoi la régression logistique échoue-t-elle alors que les méthodes à base d'arbres réussissent ?

La régression logistique cherche une **frontière linéaire** dans l'espace des variables (une combinaison
pondérée des prix, du dosage, du taux…). Or le signal le plus informatif ici — `nb_presentations_dci` et
`ppv_relatif_dci` — n'a pas de relation linéaire simple avec la cible : un générique peut avoir 3 ou 30
concurrents, un prix relatif de 0,2 ou 0,9, sans qu'un seuil linéaire unique sépare bien les deux classes. Les
méthodes à base d'arbres (arbre seul, boosting) découpent l'espace par des **seuils successifs en cascade**
(« si `nb_presentations_dci` > 8 et `ppv_relatif_dci` < 0,7 alors … ») : elles capturent naturellement des règles
non linéaires et des interactions entre variables, ce que la régression logistique ne peut faire sans qu'on lui
fournisse explicitement ces interactions.

### 2. La meilleure variable construite est-elle disponible pour un médicament entièrement nouveau ?

Non, pas complètement. `nb_presentations_dci` compte, **au moment de la constitution du fichier**, combien de
présentations existent déjà pour la même molécule. Un médicament tout juste autorisé, premier de sa molécule,
aurait cette variable à 1 — qu'il s'agisse en réalité d'un princeps ou d'un générique arrivant juste après
l'expiration d'un brevet. La variable encode en réalité une information **collective et datée** (« combien de
concurrents la molécule a-t-elle accumulés depuis son lancement ? »), pas une propriété intrinsèque de la ligne.
**Implication pour la production** : le modèle sera fiable pour classer des présentations déjà bien installées
sur le marché, mais peu fiable juste après la sortie d'une nouvelle molécule ou d'un nouveau générique — il
faudrait alors soit attendre que `nb_presentations_dci` se stabilise, soit documenter cette limite auprès des
utilisateurs du modèle, soit recalculer la variable à intervalles réguliers à partir du référentiel à jour.

### 3. Risque des lignes presque identiques sur un découpage aléatoire

Le fichier contient des présentations quasi identiques (même nom, même molécule, même prix, code-barres
différent — ex. `ELOXATINE 5 MG/ML` apparaît deux fois dans l'extrait observé). Avec un découpage **aléatoire**
ligne par ligne, deux lignes presque jumelles peuvent se retrouver l'une en entraînement, l'autre en test : le
modèle « a déjà vu » une version quasi identique de la ligne de test pendant l'entraînement. Le F1 mesuré est
alors **optimiste** : il ne mesure pas la capacité du modèle à généraliser à une molécule ou une présentation
inédite, mais sa capacité à reconnaître un cas déjà mémorisé. **Comment le mesurer** : refaire l'évaluation avec
un découpage qui garde toutes les lignes d'une même molécule (`DCI1`) du même côté (`GroupShuffleSplit`,
proposé en défi bonus) et comparer le F1 obtenu à celui du découpage aléatoire — un écart important confirmerait
la fuite.

### 4. Que se serait-il passé si le pipeline refusé s'était terminé avec le code de sortie 0 ?

Dans une chaîne automatisée (CI/CD, orchestrateur de type cron ou Airflow), un code de sortie 0 signifie
conventionnellement « tout s'est bien passé ». Si le pipeline refusé rendait 0 malgré un modèle sous le seuil,
l'étape suivante de la chaîne (déploiement, notification de succès, promotion automatique en production)
s'exécuterait **comme si le modèle avait été accepté**, alors qu'aucune version n'a réellement été enregistrée.
Au mieux, l'étape suivante échouerait bêtement en ne trouvant pas de nouvelle version à déployer ; au pire, avec
une étape de déploiement qui retomberait sur un ancien alias par défaut, l'échec passerait totalement inaperçu —
aucune alerte ne serait levée alors que le modèle n'a pas été mis à jour comme prévu.

### 5. Lors du retour arrière, qu'est-ce qui a changé côté serveur et qu'est-ce qui n'a pas changé côté application ?

Côté serveur MLflow (registre), ce qui a changé est **uniquement l'affectation de l'alias** `production` : il
pointait vers la version 2 après la promotion, il pointe de nouveau vers la version 1 après le retour arrière —
une opération de métadonnées, instantanée, qui ne touche à aucun artefact. Côté application cliente
(`src/registre.py`, et de la même façon le service HTTP), **rien n'a changé** : le code appelle toujours
`models:/medicament-generique@production`, sans jamais connaître ni manipuler de numéro de version. C'est
exactement l'intérêt de l'alias — faire porter le changement sur une seule ligne de métadonnées côté registre,
sans redéploiement ni modification du code consommateur.

### 6. Pourquoi ce modèle se dégraderait-il sur le référentiel d'aujourd'hui ?

- **Dérive des prix et du marché** : les prix (`PPV`, `PH`, `PRIX_BR`) et les taux de remboursement de 2014 ne
  reflètent plus les prix et la politique de remboursement actuels (révisions tarifaires, nouvelles conventions
  CNOPS) ; un modèle qui a appris des seuils de prix datés de 2014 les appliquera à tort sur des montants 2026
  bien plus élevés en valeur nominale. **Détection** : suivre dans le temps la distribution des variables de prix
  en entrée (comparer moyenne/médiane du flux actuel à celles du jeu d'entraînement — une alerte de *data drift*).
- **Dérive de la variable `nb_presentations_dci`** : en douze ans, nombre de molécules ont vu arriver de
  nouveaux génériques (donc leur `nb_presentations_dci` a mécaniquement augmenté) et de nouvelles molécules
  totalement absentes du référentiel de 2014 sont apparues. Le modèle sous-estimera systématiquement ce nombre
  pour toute molécule récente. **Détection** : surveiller le taux de molécules « jamais vues en entraînement »
  dans le flux de données à prédire, et suivre la dégradation du F1 sur un échantillon étiqueté récent
  (ré-évaluation périodique, pas seulement au moment du déploiement).

## Annexe

Code complet dans ce dossier (`src/`, `pipeline.py`, `params.yaml`, `MLproject`).
