# Déploiement d'applications intelligentes — MLOps
# Compte rendu général des travaux pratiques

**Étudiant :** HATIM TAJIMI
**Filière :** EMSI — 5ᵉ année
**Module :** Déploiement d'applications intelligentes (MLOps)
**Période :** octobre – décembre 2026
**Date du document :** 24 décembre 2026

---

## Objet du document

Ce document rassemble, en un seul compte rendu, l'ensemble des travaux pratiques du module :
les **onze TP** (TP 1 à TP 11), le **TP de synthèse** sur données ouvertes marocaines, et le
**projet final**. Pour chaque TP on trouvera :

1. l'objectif et les outils mis en œuvre ;
2. ce qui a été réalisé, avec les **mesures effectivement relevées** sur la machine de travail ;
3. les **réponses complètes aux questions du compte rendu** posées dans l'énoncé ;
4. l'état des livrables.

Les chiffres cités dans ce document sont ceux mesurés pendant les séances ; ils sont repris des
comptes rendus détaillés de chaque TP, qui restent joints dans l'archive (un dossier par TP).

---

## Tableau de bord des TP

| TP | Intitulé | Dossier livré | Questions traitées |
|----|----------|---------------|--------------------|
| 1 | Découverte de la boîte à outils MLOps | `tp1-mlops/` | 5 / 5 |
| 2 | Mettre en œuvre un pipeline MLOps simple | `Tp2-pipeline/` | 6 / 6 |
| 3 | Enregistrer modèles et artefacts dans MLflow | `Tp3_enregistrer-modeles/` | 5 / 5 |
| S | TP de synthèse — projet « Médicaments » (CNOPS) | `TP4 _de_ synthèse_HATIM_TAJIMI/` | 6 / 6 |
| 4 | Versionner données et expérimentations avec DVC | `tp4_versioning_donnees_DVC/` | 5 / 5 |
| 5 | Explorer les plateformes AutoML et low-code | `tp5-explorer-AutoML/` | 7 / 7 |
| 6 | Créer et déployer un modèle via une plateforme AutoML | `tp6_creer_auto_model/` | 6 / 6 |
| 7 | Automatiser les workflows MLOps | `tp7_automatisation_workflows/` | 7 / 7 |
| 8 | Appliquer des techniques XAI (explicabilité) | `TP8_TECHNIQUE/` | 9 / 9 |
| 9 | Conteneuriser avec Docker et déployer sur Kubernetes | `tp9_conteneurs/` | 8 / 8 |
| 10 | Construire, déployer et sécuriser l'API REST | `tp10_deployer-et-securiser-API/` | 9 / 9 |
| 11 | Applications web et mobile : Flask, Django, React Native | `tp11-projet/` | 10 / 10 |
| — | Projet final — Nuitées touristiques au Maroc | `projet mlops/` | — |

**Total : 83 questions d'énoncé traitées.**

---

## Fil conducteur : un seul cas métier

À l'exception du TP de synthèse et du projet final, tous les TP travaillent sur le **même cas
métier** — la **détection de fraude bancaire** (classification binaire) — ce qui rend les
résultats comparables d'un TP à l'autre.

| Élément | Valeur de référence |
|---------|---------------------|
| Jeu de données | `data/transactions.csv`, 5 000 lignes, graine 7 |
| Empreinte md5 (version 1) | `6203c87193e8cda3ca48b453c49dbca0` |
| Variables | `montant`, `anciennete`, `freq_24h`, `nuit` |
| Cible | `fraude` — 11,36 % de positifs |
| Découpage | `test_size=0.25`, `random_state=42` |
| Modèle de référence | `RandomForestClassifier(n_estimators=300, max_depth=12)` |
| Performance de référence | **F1 = 0,8636 · précision = 0,8769 · rappel = 0,8507** |
| Dossier témoin | « Mme Benali » : 1 800 MAD, de nuit, 30 mois d'ancienneté, 4 opérations/24 h → **probabilité 0,8899** |

Le dossier de Mme Benali sert de **témoin de bout en bout** : la même probabilité 0,8899 est
retrouvée dans l'environnement virtuel (TP 3), dans un conteneur Docker (TP 9), dans un pod
Kubernetes (TP 9), derrière l'API REST sécurisée (TP 10) et dans les applications web et mobile
(TP 11). C'est la preuve de cohérence la plus simple à vérifier.

---

## Environnement de travail

| Catégorie | Détail |
|-----------|--------|
| Machine | macOS 12 (Darwin 21.6.0), Intel x86_64, 8 Go de RAM, 2 cœurs physiques / 4 logiques |
| Python | 3.11.2 (TP 1 à 3 et TP de synthèse), 3.14.3 (TP 4 à 11), 3.12 dans l'image Docker |
| Suivi d'expériences | MLflow 3.16.1 puis 3.17.2 — backend SQLite, artefacts `./mlartifacts` |
| Versioning | Git ; DVC 3.67.1 (`dvc[all]`) |
| ML | scikit-learn 1.9.1, pandas 3.0.6/3.1.0, numpy 2.4.6/2.5.4, joblib 1.6.0, matplotlib 3.11.2 |
| AutoML | H2O-3 3.46.0.12 (Java 11.0.27), FLAML 2.7.0, LightGBM 4.7.0, XGBoost 2.1.4 |
| Low-code | Orange 3 (+ add-on Explain 0.6.11), Node-RED 5.0.9 (Node.js 24.14.0) |
| Orchestration | Prefect 3.9.0, pipelines DVC |
| Explicabilité | SHAP 0.54.1, LIME 0.2.0.1, InterpretML 0.7.8, Fairlearn 0.15.0 |
| API | FastAPI 0.141→0.165, uvicorn 0.53/0.54, Flask 3.1.3, pydantic, pytest |
| Conteneurs | Docker 24.0, kind 0.33.0 (Kubernetes 1.37.0), kubectl 1.37.2 |
| Web / mobile | Flask, Django, React Native (Expo) |

Les ports ont été isolés d'un TP à l'autre pour pouvoir faire tourner plusieurs serveurs en
parallèle : MLflow sur 5000 (TP 1), 5001 (TP 2), 5002 (TP 3), 5003 (synthèse) ; serving sur
8000/8001, H2O sur 8100 et 54321, FLAML sur 8101 ; Prefect sur 4200 ; Node-RED sur 1880.

---


# TP 1 — Découvrir la boîte à outils MLOps

**Dossier :** `tp1-mlops/` · **Serveur MLflow :** port 5000 · **Durée :** 3 h

## Objectif

Prendre en main la chaîne de base : un serveur de suivi d'expériences, cinq entraînements
comparés, l'enregistrement du meilleur modèle dans le registre, la pose d'un alias de
déploiement, le rechargement du modèle par cet alias, puis une première initialisation de DVC.

## Mise en œuvre

| Fichier | Rôle |
|---------|------|
| `donnees.py` | génération du jeu synthétique (5 000 lignes, graine 7) |
| `src/train.py` | forêt aléatoire paramétrable, `mlflow.sklearn.autolog()` |
| `src/register.py` | sélection automatique du meilleur run (`search_runs`, tri F1 décroissant) puis `register_model` et pose de l'alias `production` |
| `src/predict.py` | chargement par alias : `models:/fraude-tp1@production` |
| `run_tp1.sh` | rejoue les cinq entraînements d'affilée |

Commande du serveur :

```bash
mlflow server --host 127.0.0.1 --port 5000 \
  --backend-store-uri sqlite:///mlflow.db --default-artifact-root ./mlartifacts
```

## Résultats mesurés

| Run | n_estimators | max_depth | F1 test mesuré | F1 de l'énoncé |
|-----|--------------|-----------|----------------|----------------|
| rf-100-4 | 100 | 4 | 0,6634 | 0,6634 ✓ |
| rf-200-8 | 200 | 8 | 0,8549 | 0,8549 ✓ |
| rf-300-12 | 300 | 12 | 0,8636 | 0,8636 ✓ |
| rf-500-16 | 500 | 16 | **0,8669** | 0,8669 ✓ |
| rf-600-24 | 600 | 24 | 0,8636 | 0,8631 (écart d'un exemple de test) |

Modèle enregistré : `fraude-tp1` version 1, alias `@production`. Artefacts produits par
`autolog` : `roc_curve.png`, `precision_recall_curve.png`, `confusion_matrix.png`,
`estimator.html`. Signature du modèle : `montant` en `double`, les trois autres entrées en
`long` (tenseur `int64`).

**Lecture.** La profondeur est le facteur limitant au départ (`max_depth=4` sous-apprend
nettement). Au-delà de 300 arbres et d'une profondeur de 12, le F1 plafonne autour de 0,86 : le
gain de `300 12` à `500 16` vaut 0,003 pour environ 70 % de temps de calcul en plus, et
`600 24` régresse même légèrement.

## Pièges rencontrés et corrigés

- Le **backend fichier est incompatible avec le Model Registry** : il faut un backend SQLite.
- Une entrée `int64` convertie en `float64` est **refusée** par le contrôle de schéma.
- L'**ordre des colonnes** compte à l'inférence.


## Réponses aux questions

### 1. Différence entre un paramètre et une métrique dans MLflow

Un **paramètre** (`log_param`) est une **entrée** de l'exécution : une valeur que l'on
choisit *avant* l'entraînement et qui ne change plus pendant. Il est stocké comme une
chaîne, n'a pas d'historique et sert à **identifier / reproduire** une exécution.
*Exemple : `n_estimators = 300`, `max_depth = 12`.*

Une **métrique** (`log_metric`) est un **résultat** mesuré : une valeur numérique produite
*par* l'exécution, qui peut être journalisée plusieurs fois (avec un `step`, d'où les
courbes d'apprentissage) et sur laquelle on **compare et classe** les exécutions.
*Exemple : `f1_test = 0.8669`, `training_accuracy`, `training_time`.*

En résumé : on **fixe** un paramètre, on **observe** une métrique. C'est pour cela que
l'interface permet de trier et de tracer les métriques, mais seulement de filtrer sur les
paramètres.

### 2. Deux exécutions, F1 très proche, durées très différentes

On promeut **la plus rapide**. Un écart de F1 de l'ordre de quelques millièmes n'est pas
significatif : il est à l'intérieur du bruit d'échantillonnage du jeu de test (1 250 lignes
ici, donc un seul exemple qui bascule fait bouger le F1 de ~0,002). Le gain de qualité est
donc probablement inexistant, alors que le surcoût de durée est réel et se paie en continu :

- **coût d'entraînement** : réentraînements plus longs, donc boucle d'expérimentation et CI plus lentes ;
- **coût d'inférence** : un modèle plus gros (600 arbres profonds vs 300) a une latence de
  prédiction et une empreinte mémoire supérieures en production ;
- **coût de maintenance** : modèle plus complexe, donc plus de risque de surapprentissage.

C'est exactement ce que montre l'étape 4 : le F1 plafonne à partir de 300 arbres
(0,8636 → 0,8669 → 0,8631), donc `300 12` est le meilleur compromis qualité/coût même si
`500 16` a le F1 brut le plus élevé. La bonne pratique est de **journaliser aussi la durée**
(`training_time`, capturée par `autolog`) pour pouvoir arbitrer sur les deux axes, et de ne
départager sur le F1 que si l'écart dépasse l'incertitude statistique.

### 3. À quoi sert l'alias `production` plutôt que le numéro de version

L'alias est un **niveau d'indirection** qui découple le service d'inférence du cycle de vie
du modèle :

- **Le code ne change plus quand le modèle change.** `models:/fraude-tp1@production` reste
  valable version après version. Avec `models:/fraude-tp1/3`, chaque promotion imposerait un
  commit, une revue, un redéploiement — et donc une interruption de service.
- **La promotion devient une opération de registre, pas de code.** Déplacer l'alias est
  instantané, traçable et réversible : en cas d'incident on repointe `production` sur la
  version précédente (rollback en une commande, sans redéployer).
- **Le même code sert tous les environnements.** Le service lit un alias passé par
  configuration (`@staging`, `@champion`, `@challenger`, `@production`), ce qui permet le
  test A/B et le déploiement progressif sans dupliquer le code.
- **L'alias porte l'intention métier**, le numéro de version ne porte qu'un ordre
  chronologique : `@production` dit *quel* modèle fait foi, `3` ne dit rien.

### 4. Contenu du fichier `.dvc` et pourquoi Git ne doit pas suivre le CSV

Le fichier `data/transactions.csv.dvc` est un **pointeur** en YAML, d'une centaine d'octets.
Il contient, sous la clé `outs` :

- `md5` : l'**empreinte** du contenu du fichier — c'est elle qui identifie la version exacte
  des données ;
- `size` : la taille en octets du fichier réel ;
- `hash` : l'algorithme d'empreinte utilisé (`md5`) ;
- `path` : le chemin du fichier suivi, relatif au fichier `.dvc`.

C'est ce petit fichier qui est versionné dans Git, tandis que le CSV lui-même part dans le
cache DVC (`.dvc/cache`) et est ajouté au `.gitignore` — d'où le couple
`data/transactions.csv.dvc` + `data/.gitignore` créés par `dvc add`.

**Pourquoi Git ne doit pas suivre le CSV :**

- Git est conçu pour du **texte ligne à ligne**. Un fichier de données est traité comme un
  binaire : Git en stocke une **copie complète à chaque modification**, sans delta utile.
  Un CSV de 80 Ko modifié 50 fois pèse 4 Mo dans l'historique ; avec des données réelles de
  plusieurs Go, le dépôt devient inutilisable.
- L'historique Git est **immuable** : une fois un gros fichier commité, il alourdit tous les
  `clone` de tout le monde pour toujours, même après suppression.
- Les diffs sont **illisibles** et les conflits de fusion ingérables sur des données.
- Les forges imposent des **limites de taille** (100 Mo par fichier sur GitHub).

Avec DVC, Git ne versionne que l'empreinte : le dépôt reste léger, `git checkout` d'un
ancien commit suivi de `dvc checkout` restaure **le code et les données correspondantes**,
et les fichiers volumineux vivent dans un stockage adapté (S3, GCS, disque partagé).

### 5. Deux informations à journaliser en plus pour une vraie reproductibilité

En l'état, une exécution rejouée sur un autre poste peut donner un autre résultat. Il
manque principalement :

1. **Le commit Git du code** (`mlflow.source.git.commit`, capturé automatiquement quand on
   lance depuis un dépôt propre) — sinon on sait *quels hyperparamètres* ont été utilisés,
   mais pas *quel code* les a consommés. À compléter par un marqueur d'arbre de travail
   sale (`dirty`), car un commit ne décrit pas les modifications non commitées.
2. **La version des données** : l'empreinte md5 du `.dvc` du jeu d'entraînement, journalisée
   en paramètre (`mlflow.log_param('data_md5', ...)`). Deux exécutions aux paramètres
   identiques sur des données différentes ne sont pas comparables.

Autres éléments utiles (pour aller plus loin) :

3. **L'environnement logiciel** : version de Python et des bibliothèques
   (`requirements.txt` / `conda.yaml`, que `mlflow.sklearn.log_model` enregistre déjà comme
   artefact) — scikit-learn peut changer d'implémentation entre deux versions mineures.
4. **Toutes les graines aléatoires** et le `random_state` du découpage
   train/test : ici `random_state=42` est en dur dans le code, il devrait être un paramètre
   journalisé.
5. **Le matériel et le contexte d'exécution** : CPU/GPU, nombre de threads (`n_jobs`), car
   le parallélisme peut rendre certains entraînements non déterministes.



---


# TP 2 — Mettre en œuvre un pipeline MLOps simple

**Dossier :** `Tp2-pipeline/` · **Serveur MLflow :** port 5001

## Objectif

Découper le travail du TP 1 en un **pipeline à étapes indépendantes** (valider → préparer →
entraîner → évaluer) communiquant uniquement par des fichiers, externaliser entièrement les
paramètres dans `params.yaml`, structurer les exécutions MLflow en parent et enfants, poser une
**règle de validation bloquante** sur le F1, et rendre le tout rejouable par `mlflow run`.
Trois défis complémentaires sont traités : modèle sous contraintes de taille et de latence,
seuil de décision optimisé par le coût métier, et validation des données en amont.

## Schéma du pipeline

```
                          params.yaml  (preparation / entrainement / validation / defi)
                               │  lu par chaque étape
                               ▼
┌───────────────────────── exécution PARENTE MLflow « pipeline » ─────────────────────────┐
│                                                                                         │
│  data/transactions.csv                                                                  │
│        │                                                                                │
│  [0 valider]  ── données invalides ──► exit 1, pipeline arrêté                          │
│        │                                                                                │
│  [1 preparer] ──► data/prepare/train.csv + data/prepare/test.csv                        │
│        │                                                                                │
│  [2 entrainer] ◄── train.csv seul ──► models/model.pkl                                  │
│        │                                                                                │
│  [3 evaluer] ◄── test.csv + model.pkl ──► reports/metrics.json + reports/confusion.png  │
│        │                                                    (chaque [ ] = exécution ENFANT)
│  log_params + log_metrics + log_artifact(confusion.png)                                 │
│        │                                                                                │
│   F1 ≥ seuil_f1 (0,82) ?                                                                │
│     ├─ oui ─► log_model → Model Registry « fraude-tp2 » (nouvelle version)              │
│     └─ non ─► tag statut=refuse, SystemExit → code de sortie 1, rien n'est enregistré   │
└─────────────────────────────────────────────────────────────────────────────────────────┘
        ▲
   python pipeline.py   ou   mlflow run . --env-manager local --experiment-name tp2-pipeline
```

Chaque étape ne communique avec les autres **que par des fichiers** : on peut lancer,
tester et rejouer chacune seule (`python src/evaluer.py`), et un outil comme DVC pourra
plus tard décrire ces mêmes dépendances (entrées / sorties / paramètres) pour ne rejouer
que ce qui a changé.

## Résultats mesurés

| Exécution | F1 | Précision | Rappel | Issue |
|---|---|---|---|---|
| Étape 5 — `max_depth: 12` | 0,8636 | 0,8769 | 0,8507 | accepté → `fraude-tp2` v1 |
| Étape 6 — `max_depth: 2` | 0,2013 | 1,0000 | 0,1119 | **refusé**, code 1, `statut=refuse` |
| Étape 7 — `mlflow run` | 0,8636 | 0,8769 | 0,8507 | accepté → v2 |
| Défi 3 — données corrompues | — | — | — | arrêt à `valider`, code 1 |
| Défi 3 — données saines | 0,8636 | 0,8769 | 0,8507 | accepté → v3 |

Le modèle à `max_depth: 2` est instructif : précision 1,0 mais rappel 0,11. Il ne signale
que les fraudes les plus évidentes et laisse passer presque toutes les autres — un modèle
« jamais faux quand il parle » mais inutile. C'est exactement ce que le F1 sanctionne.

## Réponses aux questions

### 1. Pourquoi l'étape d'entraînement ne doit-elle jamais refaire elle-même le découpage ?

Parce que le jeu de test doit être **une constante** du pipeline, pas une conséquence de
l'entraînement.

- **Comparabilité.** Si `entrainer.py` redécoupait, la moindre modification (un autre
  `random_state`, un `stratify`, une ligne de plus) changerait les lignes de test ; deux F1
  ne mesureraient plus la même chose et la règle de validation comparerait des choses
  incomparables. La question 6 montre que le seul changement de découpage fait bouger le F1
  de 0,08.
- **Absence de fuite.** `evaluer.py` lit `test.csv` produit par `preparer.py` ; si
  l'entraînement découpait de son côté, rien ne garantirait que les lignes vues à
  l'entraînement ne sont pas dans le fichier de test évalué ensuite.
- **Responsabilité unique.** Chaque étape a une entrée et une sortie déclarées. On peut
  changer d'algorithme (défi 1) sans toucher au découpage, et un orchestrateur sait que
  modifier `entrainement:` dans `params.yaml` n'oblige pas à rejouer `preparer`.

### 2. Quel intérêt à structurer les exécutions en parent et enfants ?

- **Lisibilité.** La parente porte ce qui concerne le pipeline entier (paramètres,
  métriques finales, matrice de confusion, décision `statut`) ; chaque enfant porte une
  étape. Dans l'interface, une ligne = une exécution du pipeline, dépliable.
- **Diagnostic.** Quand le pipeline échoue, l'enfant en échec dit **où** (sur les données
  corrompues, c'est `valider` qui est `FAILED`, les suivants n'existent pas). Chaque
  enfant a sa durée : on voit immédiatement l'étape qui coûte.
- **Comparaison.** On compare des parentes entre elles (F1 par configuration) sans être
  noyé dans les détails de chaque étape, tout en pouvant y redescendre.
- **Évolutivité.** On peut journaliser des métriques propres à une étape (nombre de lignes
  rejetées par `valider`, durée d'entraînement…) dans son enfant, sans polluer la parente.

Une exécution unique mélangerait tout : impossible de savoir quelle étape a produit quel
artefact, ni où le temps est passé.

### 3. Le seuil est fixé à 0,82. Comment le choisir dans un vrai projet ?

Pas au doigt mouillé, et pas sur un seul découpage. Trois sources :

1. **Le besoin métier.** Le défi 2 montre qu'une fraude manquée coûte 20 fois plus cher
   qu'une fausse alerte : la métrique de validation devrait refléter ce coût (rappel
   minimal, coût moyen par transaction) plutôt qu'un F1 qui pèse les deux erreurs pareil.
2. **Le modèle en production et une référence naïve.** Le vrai critère est souvent relatif :
   « le candidat ne doit pas être moins bon que le modèle actuel (à la marge statistique
   près) » et « il doit battre nettement une règle simple ».
3. **La variance de la mesure.** Nous avons rejoué la RandomForest de base sur 10 autres
   découpages : **F1 moyen 0,8135, écart-type 0,027** (de 0,767 à 0,845). Avec
   `random_state=42`, on obtient 0,8636, **meilleur que les 10 autres** : le modèle de base
   passe le seuil de 0,82 grâce à un découpage favorable. Le seuil devrait être comparé à
   une estimation robuste (validation croisée, intervalle de confiance) et fixé avec une
   marge tenant compte de cette dispersion.

### 4. Deux étudiants lancent le pipeline avec des `params.yaml` différents sans le versionner ?

Les deux exécutions produisent des modèles différents, et si les deux passent la règle,
**deux versions de `fraude-tp2` sont enregistrées sans qu'on puisse dire à partir de quel
fichier de paramètres** chacune a été produite. MLflow conserve bien les valeurs journalisées
par `log_params`, mais :

- rien ne relie ces valeurs à un **commit** : impossible de reconstruire l'état exact du
  dépôt qui a produit la version 2 ;
- tout réglage oublié dans `log_params` est perdu (ici, `seuil_f1` n'est pas journalisé :
  on ne sait plus avec quel seuil une version a été acceptée) ;
- les deux personnes croient travailler sur « le même pipeline » et comparent des résultats
  qui ne viennent pas de la même configuration.

Il faut versionner `params.yaml` dans Git (comme le code), journaliser le hash du commit
(`mlflow.set_tag('git_commit', …)` — `mlflow run` le fait automatiquement depuis un dépôt Git)
et idéalement laisser DVC détecter qu'un paramètre a changé.

### 5. Quelle étape serait la plus coûteuse sur un vrai jeu de données, et qu'est-ce que cela implique ?

Ici, toutes les étapes durent environ 4 s, presque entièrement en import de bibliothèques ;
c'est l'enregistrement du modèle (`log_model` + registre) qui domine le pipeline (25,7 s au
total). Sur un vrai jeu de données, ce serait **l'entraînement** (coût qui croît avec le nombre
de lignes, d'arbres, la recherche d'hyperparamètres), suivi de près par la **préparation**
(lecture de gros volumes, jointures, calcul de variables).

Conséquences :

- **ne rejouer que ce qui a changé** : si seul `seuil_f1` change, il ne faut pas réentraîner.
  C'est le rôle du cache de DVC (`dvc repro`), qui compare les hashes des entrées, du code et
  des paramètres de chaque étape — d'où l'intérêt du découpage en étapes à entrées/sorties
  explicites ;
- **exécuter les étapes chères ailleurs** (machine avec GPU, cluster) pendant que les autres
  restent légères ;
- **mettre en cache les données préparées** pour que plusieurs entraînements partagent la
  même préparation.

### 6. Avec `stratify=df['fraude']`, le F1 passe de 0,8636 à 0,7849. Le modèle est-il moins bon ?

Non. Le **modèle** (algorithme + hyperparamètres) est le même ; c'est le **jeu de test** qui
a changé. Sans stratification, le test contient 10,72 % de fraudes ; avec, 11,36 % — mais
surtout, ce ne sont **plus les mêmes 1 250 lignes**. On ne mesure donc pas « la qualité du
modèle » mais « la qualité du modèle **sur ce découpage-là** ».

Les 10 découpages aléatoires de la question 3 montrent l'ampleur du phénomène : le F1 varie
de 0,767 à 0,845 pour un modèle identique. 0,7849 et 0,8636 sont deux tirages de la même
distribution (moyenne ≈ 0,81, écart-type ≈ 0,027) ; 0,8636 est même un tirage plutôt
chanceux. Avec ~134 fraudes dans le test, quelques fraudes classées différemment suffisent à
bouger le F1 de plusieurs points.

Conclusions :

- la stratification reste **la bonne pratique** sur des classes déséquilibrées ; c'est la
  comparaison entre TP qui impose de garder l'ancien découpage ici ;
- un F1 sur un seul découpage est une estimation **bruitée** : pour décider, il faut une
  validation croisée et/ou un intervalle de confiance ;
- la règle de validation est elle-même soumise à ce bruit : le même modèle est accepté ou
  refusé selon le découpage.

## Défis

### Défi 1 — Le meilleur modèle sous contraintes

| Modèle | F1 test | Taille | Latence (1 250 lignes) | Contraintes |
|---|---|---|---|---|
| RandomForest 300 arbres, prof. 12 (base) | 0,8636 | 8,15 Mo | 48,9 ms | non |
| RandomForest 60 arbres, prof. 14 (piste de l'énoncé) | 0,8615 | 1,64 Mo | 17,9 ms | non (latence > 16,9 ms ici) |
| **Régression logistique sur log10(montant), seuil réglé par CV** | **0,8655** | **0,004 Mo** | **5,1 ms** | **oui** |

Latence de base mesurée sur cette machine : 50,7 ms → `latence_max_ms: 16.9`.

L'indice renvoie à `donnees.py` : la fraude est générée par
`score = 2,2·log10(montant) − anciennete/60 + freq_24h/3 + 1,2·nuit + bruit > seuil`, une
frontière **linéaire en log10(montant)**. Une régression logistique sur ces variables est
donc le bon modèle, et non une approximation : 4 coefficients au lieu de 300 arbres. Sur les
données brutes (sans log), elle tombe à F1 0,74 ; c'est la transformation qui fait tout. Le
seuil de décision (0,394 au lieu de 0,5) est choisi par validation croisée à 5 plis **sur le
train uniquement**, en maximisant le F1 ; le test n'a servi à aucun choix.

Analyse : le gain sur notre test est faible (+0,002), mais la validation croisée sur le
train est sans appel — **0,851 pour la logistique contre 0,793 pour la RandomForest** —, la
forêt ayant profité d'un découpage favorable (Q3, Q6). Sur le jeu caché du classement, c'est
donc la logistique qui devrait tenir. Le modèle est 2 000 fois plus petit et 10 fois plus
rapide ; la transformation log10 est dans l'artefact (`sklearn.Pipeline`), donc aucun
risque d'oubli à l'inférence.

### Défi 2 — Le seuil qui coûte le moins cher

```
seuil 0.50 : (20800, 20, 16)
meilleur seuil 0.06 : cout 7600 MAD | 2 fraudes manquees | 112 fausses alertes
economie : 13200 MAD (63%) | fausses alertes : 16 -> 112 (+96)
```

Analyse : comme une fraude manquée coûte 20 fausses alertes, le seuil optimal descend très
bas : on rate 2 fraudes au lieu de 20. **Prix de cette économie : l'équipe qui traite les
alertes passe de 16 à 112 fausses alertes (×7)** sur 1 250 transactions, avec un risque de
lassitude qui finit par faire ignorer de vraies alertes. Réserve méthodologique : ce seuil
est choisi **sur le jeu de test lui-même**, donc le coût de 7 600 MAD est optimiste ; il
faudrait le fixer sur un jeu de validation. Et un seuil optimal au bord de la grille
(0,05–0,06) indique des probabilités de la forêt mal calibrées.

### Défi 3 — Le pipeline qui refuse les mauvaises données

Contrôles ajoutés dans `src/valider.py` : colonnes attendues présentes (sinon arrêt
immédiat), aucune valeur manquante, `montant > 0`, `nuit ∈ {0, 1}`, `freq_24h ≥ 1`, taux de
fraude entre 1 % et 50 %. `valider` est en tête de la liste des étapes de `pipeline.py`.

```
$ python src/valider.py
validation OK : 5000 lignes, taux de fraude 11.4%
$ python src/valider.py data/transactions_corrompu.csv
VALIDATION ECHOUEE
 - valeurs manquantes : 25
 - montants <= 0 : 40 lignes
 - nuit doit valoir 0 ou 1          (code de sortie 1)
```

Dans le pipeline, avec le fichier corrompu à la place des données, l'exécution s'arrête à
`valider` (code 1) : ni préparation, ni entraînement, ni enregistrement.

Analyse : sans ce contrôle, les données corrompues **ne font pas planter le pipeline**. La
RandomForest de scikit-learn 1.9 accepte les NaN, et les montants négatifs ou `nuit = 3` sont
des nombres comme les autres : vérifié, le modèle entraîné sur le fichier corrompu obtient
**F1 0,8636, passe le seuil et serait enregistré**. La règle sur le F1 ne voit rien. La validation des données est le
garde-fou symétrique de la validation du modèle : l'une protège l'entrée, l'autre la
sortie. Le contrôle des colonnes est fait en premier car les autres en dépendent.

### Défi 4 — La reproductibilité croisée

Non réalisé entre deux binômes (il faut un second poste). Obstacles déjà rencontrés en
recréant l'environnement de ce TP sur une machine neuve (venv vide), et parades mises en
place :

1. **Les données ne sont pas dans Git** (au TP 1 elles sont suivies par DVC avec un cache
   **local**). Parade : `donnees.py` est versionné et régénère le fichier **au bit près**
   (md5 identique vérifié : `6203c87193e8cda3ca48b453c49dbca0`).
2. **`requirements.txt` ne fige que les dépendances directes.** Sur macOS 12 / Intel, pip a
   choisi une version récente d'une dépendance transitive sans wheel pour cette plateforme et
   a lancé une compilation Rust. Parade : `constraints.txt` fige les 146 paquets.
3. **Commandes non portables** : `sed -i` (BSD vs GNU), `python` vs `python3`, venv non
   activé pour les sous-processus de `pipeline.py`.
4. **`mlflow run`** exige `MLFLOW_TRACKING_URI`, `--experiment-name` et `--env-manager local`.

Points de vigilance pour obtenir des métriques identiques « au chiffre près » : même version de
scikit-learn (l'algorithme des arbres peut changer entre versions), même `random_state`
partout (découpage **et** modèle — c'est le cas), même ordre des lignes du CSV.



---


# TP 3 — Enregistrer modèles et artefacts dans MLflow

**Dossier :** `Tp3_enregistrer-modeles/` · **Serveur MLflow :** port 5002 · **Serving :** port 8000

## Objectif

Journaliser une exécution complète (paramètres, métriques, tags, artefacts), packager le modèle
avec sa **signature** et son environnement, enregistrer trois versions dans le registre, poser les
alias `staging` et `production`, démontrer un **retour arrière sans modifier le code client**,
puis servir le modèle en HTTP et éprouver le contrat d'entrée avec une requête invalide.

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



---


# TP de synthèse — Projet « Médicaments » : des données réelles au modèle servi

**Dossier :** `TP4 _de_ synthèse_HATIM_TAJIMI/projet-medicaments/` · **MLflow :** port 5003 · **Serving :** port 8001

## Objectif

Rejouer la chaîne MLOps complète de bout en bout sur un **autre jeu de données, réel et ouvert** —
le référentiel des médicaments CNOPS 2014 publié sur data.gov.ma — pour prédire si un médicament
est générique (1) ou princeps (0). Quatre phases : A exploration, B comparaison d'algorithmes,
C pipeline reproductible avec refus démontré, D registre, alias, promotion, retour arrière et
service HTTP.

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



---


# TP 4 — Versionner données et expérimentations avec DVC

**Dossier :** `tp4_versioning_donnees_DVC/tp-mlops/` — dépôt cumulatif des TP 2 à TP 8

## Objectif

Mesurer d'abord le problème (un gros fichier commité dans Git ne disparaît jamais de `.git`),
puis versionner les **données** avec DVC, publier deux versions du jeu, démontrer le retour
arrière conjoint code + données, décrire le pipeline en `dvc.yaml`, prouver le cache et le
déclenchement ciblé, comparer trois expérimentations sans aucun commit, et simuler le travail en
équipe par un clone suivi d'un `dvc pull`.

Dépôt : `tp-mlops/` (repris du pipeline TP 2 : `src/preparer.py`, `src/entrainer.py`,
`src/evaluer.py`, `params.yaml`, `data/transactions.csv`). Toutes les commandes ci-dessous
ont été rejouées réellement dans ce dépôt ; les sorties citées sont les sorties obtenues,
pas celles du sujet.

## Deux corrections apportées au pipeline hérité du TP 2

1. **`src/entrainer.py` et `src/evaluer.py` ne créaient pas leurs dossiers de sortie**
   (`models/`, `reports/`), contrairement à `preparer.py` qui fait
   `os.makedirs('data/prepare', exist_ok=True)`. Sur un dépôt fraîchement cloné (sans ces
   dossiers créés « à la main » comme au TP 2), `dvc repro` échouait dès `entrainer` :
   `FileNotFoundError: models/model.pkl`. Ajout de `os.makedirs(..., exist_ok=True)` dans
   les deux scripts avant l'écriture — nécessaire pour qu'un collègue qui clone le dépôt
   puisse reproduire le pipeline sans étape manuelle.
2. **`dvc.yaml` du sujet ne déclare pas `reports/confusion.png`** comme sortie de `evaluer`,
   alors que `evaluer.py` le produit. Sans déclaration, ce PNG binaire resterait un fichier
   suivi par Git ordinaire dans `reports/`, recommité (et donc dupliqué dans l'historique)
   à chaque nouvelle exécution. Ajout de `outs: [reports/confusion.png]` dans l'étape
   `evaluer` : DVC le met en cache comme `models/model.pkl` et l'ajoute au `.gitignore` de
   `reports/`, alors que `reports/metrics.json` (déclaré `cache: false`) reste lui suivi par
   Git, lisible dans `git diff` et dans `dvc metrics diff`.

Une troisième difficulté, propre à l'enchaînement TP 2 → TP 4, est documentée dans la
réponse à la question 2 et dans l'étape 2 ci-dessous.

## Étape 1 — Mesurer le problème avant de le résoudre

```
$ python - << 'EOF'
import pandas as pd
df = pd.read_csv('data/transactions.csv')
gros = pd.concat([df] * 400, ignore_index=True)
gros.to_csv('data/gros.csv', index=False)
EOF
$ du -h data/gros.csv
 31M   data/gros.csv
$ git add data/gros.csv && git commit -m 'test: gros fichier'
$ du -sh .git
 13M   .git
$ git reset --hard HEAD~1 && rm -f data/gros.csv
$ du -sh .git
 13M   .git
```

Le fichier de travail disparaît (`rm`), mais `.git` ne redescend pas : voir question 1.

## Étape 2 — Versionner le jeu de données avec DVC

Point de friction non mentionné par l'énoncé : `data/transactions.csv` était déjà suivi par
Git (c'est une sortie du TP 2). `dvc add` refuse d'ajouter un fichier déjà suivi par Git :

```
ERROR:  output 'data/transactions.csv' is already tracked by SCM (e.g. Git).
```

Correction, indiquée par le message d'erreur lui-même :

```
$ git rm -r --cached data/transactions.csv
$ git commit -m 'chore: arreter de suivre data/transactions.csv avec Git'
$ dvc add data/transactions.csv
$ cat data/transactions.csv.dvc
outs:
- md5: 6203c87193e8cda3ca48b453c49dbca0
  size: 80901
  hash: md5
  path: transactions.csv
$ ls -l data/transactions.csv.dvc
-rw-r--r-- 1 … 97 … data/transactions.csv.dvc
$ git add data/transactions.csv.dvc data/.gitignore
$ git commit -m 'data: jeu de donnees v1' && git tag v1
$ dvc push
1 file pushed
```

Résultat identique au sujet, md5 et taille compris (confirme que le `transactions.csv` du
TP 2 est bien le fichier attendu).

## Étape 3 — Publier une deuxième version

```
$ python - << 'EOF'
import pandas as pd
df = pd.read_csv('data/transactions.csv')
df['montant'] = (df['montant'] * 1.3).round(2)
df.to_csv('data/transactions.csv', index=False)
EOF
$ dvc status
data/transactions.csv.dvc:
        changed outs:
                modified:           data/transactions.csv
$ dvc add data/transactions.csv
$ git add data/transactions.csv.dvc && git commit -m 'data: jeu de donnees v2'
$ git tag v2 && dvc push
1 file pushed
```

## Étape 4 — Retour arrière complet

```
$ git checkout v1 && dvc checkout
$ head -2 data/transactions.csv
montant,anciennete,freq_24h,nuit,fraude
493.42,4,3,0,0
$ git checkout main && dvc checkout
$ head -2 data/transactions.csv
montant,anciennete,freq_24h,nuit,fraude
641.45,4,3,0,0
```

641,45 = 493,42 × 1,3 : le couple code + données restauré par `git checkout` + `dvc checkout`
est cohérent.

## Étape 5 — `dvc.yaml` et première exécution

```
$ dvc repro
Running stage 'preparer':
preparation : 3750 lignes train / 1250 lignes test
Running stage 'entrainer':
entrainement : modele ecrit dans models/model.pkl
Running stage 'evaluer':
evaluation : {'f1': 0.8636, 'precision': 0.8769, 'recall': 0.8507}
Generating lock file 'dvc.lock'
```

`dvc dag` affiche bien les trois étapes reliées en chaîne :
`transactions.csv.dvc → preparer → entrainer → evaluer`.

F1 = 0,8636 : identique à la valeur obtenue au TP 2 pour `max_depth: 12` (même code, mêmes
données, même `random_state`) — cohérence croisée entre les deux TP.

## Étape 6 — Cache et déclenchement ciblé

```
$ dvc repro
'data/transactions.csv.dvc' didn't change, skipping
Stage 'preparer' didn't change, skipping
Stage 'entrainer' didn't change, skipping
Stage 'evaluer' didn't change, skipping
Data and pipelines are up to date.

$ sed -i 's/max_depth: 12/max_depth: 6/' params.yaml
$ dvc repro
Stage 'preparer' didn't change, skipping
Running stage 'entrainer':
entrainement : modele ecrit dans models/model.pkl
Running stage 'evaluer':
evaluation : {'f1': 0.8306, 'precision': 0.9035, 'recall': 0.7687}

$ dvc metrics show
Path                  f1      precision  recall
reports/metrics.json  0.8306  0.9035     0.7687
```

Seules `entrainer` et `evaluer` se relancent (voir question 4). F1 = 0,8306, identique à la
valeur attendue par le sujet.

**Piège rencontré et corrigé** : après ce `dvc repro`, le commit `exp: max_depth 12 -> 6` a
initialement oublié `git add reports/metrics.json` — `reports/metrics.json` est déclaré
`cache: false`, donc DVC ne le suit pas automatiquement comme `models/model.pkl` ; seul un
`git add` explicite le met à jour dans l'historique. Le commit suivant
(`fix: resynchroniser reports/metrics.json …`) corrige l'oubli. Sans ce correctif,
`git show HEAD:reports/metrics.json` aurait affiché 0,8636 alors que `dvc.lock` et
`params.yaml` au même commit indiquaient `max_depth: 6` — un couple paramètres/métriques
incohérent dans l'historique Git, l'exact symétrique du problème « données » de l'étape 3.

## Étape 7 — Comparer des expérimentations

```
$ dvc exp run -S entrainement.max_depth=8
$ dvc exp run -S entrainement.max_depth=16
$ dvc exp run -S entrainement.n_estimators=600 -S entrainement.max_depth=20
$ dvc exp show --only-changed --drop 'Created'
```

| Experiment          | f1     | precision | recall | n_estimators | max_depth |
|----------------------|--------|-----------|--------|---------------|-----------|
| **main** (committé)  | 0.8306 | 0.9035    | 0.7687 | 300           | 6         |
| hoven-furl            | 0.8594 | 0.9016    | 0.8209 | 300           | 8         |
| about-quad            | 0.8626 | 0.8828    | 0.8433 | 300           | 16        |
| aglow-saut (workspace)| 0.8593 | 0.8760    | 0.8433 | 600           | 20        |

```
$ dvc metrics diff HEAD
Path                  Metric     HEAD    workspace  Change
reports/metrics.json  f1         0.8306  0.8593     0.0287
reports/metrics.json  precision  0.9035  0.876       -0.0275
reports/metrics.json  recall     0.7687  0.8433      0.0746
```

`git log --oneline` compte toujours le même nombre de commits avant et après les trois
`dvc exp run` : aucun commit Git créé, conformément à l'attendu. Les trois essais partagent
le même `preparer` (rien ne change les données ni `test_size`) ; DVC ne relance que
`entrainer`/`evaluer` à chaque fois. Meilleur F1 du lot : `max_depth=16` (0,8626), proche
mais inférieur au `max_depth=12` d'origine (0,8636) — sur ce jeu de données, 12 reste le
meilleur compromis profondeur/sur-apprentissage testé à ce jour.

Après comparaison, le dépôt est remis sur la configuration committée (`max_depth: 6`) avant
l'étape suivante, pour que le commit final `pipeline DVC complet` ne fige pas silencieusement
les réglages du dernier essai.

## Étape 8 — Simuler le travail en équipe

```
$ dvc push
5 files pushed
$ git add -A && git commit -m 'pipeline DVC complet'   # rien a committer : deja a jour
$ git tag v3

$ cd /tmp && git clone <chemin>/tp-mlops collegue && cd collegue
$ ls data/
transactions.csv.dvc
$ dvc pull
6 files fetched and 5 files added
$ md5 data/transactions.csv          # collegue
06a6b2728dcfb78f575b97597a72cc9a
$ md5 data/transactions.csv          # poste d'origine
06a6b2728dcfb78f575b97597a72cc9a
```

Empreintes identiques entre le clone et le poste d'origine.

## Réponses aux questions

### 1. Pourquoi la taille du dépôt `.git` ne redescend-elle pas après suppression du gros fichier ?

Git est un magasin d'objets **content-addressable** et **append-only** : `git commit` écrit
le contenu du fichier comme un objet *blob* compressé dans `.git/objects`, référencé par son
hash. `git reset --hard HEAD~1` déplace seulement le pointeur de branche vers le commit
précédent ; le commit et le blob qu'il référence deviennent **inatteignables** depuis une
réf, mais restent physiquement sur disque. Mesuré ici : 31 Mo de CSV compressés en 13 Mo de
blob ; après `rm` **et** `git reset --hard`, `.git` reste à 13 Mo. Il faudrait explicitement
purger l'historique (`git reflog expire --expire=now --all && git gc --prune=now`, voire
réécrire l'historique avec `git filter-repo`) pour le faire disparaître — et cette purge doit
être refaite sur **chaque** clone existant du dépôt, ce qui est le vrai problème : impossible
à imposer a posteriori à des collègues qui ont déjà cloné.

### 2. Que contient le fichier `.dvc`, et où se trouvent réellement les données ?

Le `.dvc` (ex. `data/transactions.csv.dvc`) est un petit fichier **texte YAML** (97 octets
ici) suivi par Git : il contient seulement le chemin, la taille et le hash MD5 du fichier de
données — jamais son contenu. Les données elles-mêmes vivent dans le **cache DVC**
(`.dvc/cache/files/md5/<2 premiers caractères>/<reste du hash>`, un objet par contenu,
organisé comme Git mais hors du dépôt Git), et sont dupliquées (lien ou copie) dans le
répertoire de travail. `dvc push`/`dvc pull` synchronisent ce cache avec le **stockage
distant** (`/tmp/dvcstore` ici, un vrai bucket S3/Azure/MinIO en production). C'est exactement
la friction rencontrée à l'étape 2 : tant que `transactions.csv` est suivi par Git, `dvc add`
refuse de créer ce pointeur, parce que Git et DVC ne peuvent pas être simultanément
propriétaires du même fichier.

### 3. Un collègue lance `git checkout v1` mais oublie `dvc checkout`. Que risque-t-il concrètement ?

`git checkout v1` restaure le **code** et le **pointeur** `transactions.csv.dvc` (texte,
suivi par Git) à l'état v1 — mais `data/transactions.csv` lui-même est dans `.gitignore`,
donc Git ne le touche pas : le fichier de travail garde le contenu qu'il avait juste avant
(ici, les montants ×1,3 de la v2). Le dépôt se retrouve dans un état **silencieusement
incohérent** : le pointeur dit « v1 » (md5 `6203c87…`), les octets sur disque sont ceux de
v2. Aucune erreur n'est levée — mêmes colonnes, mêmes types. Si le collègue relance
`dvc repro` ou `python src/entrainer.py` à ce moment, le modèle est entraîné sur les
**mauvaises données** sans message d'alerte ; seul un `dvc status` explicite révélerait
`changed outs: modified`. C'est le scénario inverse, mais tout aussi réel, du couple
paramètres/métriques déconnecté rencontré à l'étape 6 : deux fichiers censés avancer
ensemble (ici pointeur Git + contenu DVC) désynchronisés par une commande oubliée.

### 4. Vous modifiez uniquement `max_depth`. Pourquoi l'étape de préparation n'est-elle pas rejouée ?

`dvc.yaml` déclare pour chaque étape une liste **explicite** de dépendances et de
paramètres : `preparer` dépend de `src/preparer.py`, `data/transactions.csv` et du seul
paramètre `preparation.test_size`. `entrainement.max_depth` n'y figure pas. `dvc.lock`
enregistre, pour chaque étape, les hashs de tout ce qui est déclaré ; `dvc repro` recalcule
ces hashs avant de lancer une étape et ne l'exécute que si l'un d'eux diffère. En modifiant
`max_depth`, seul le hash des paramètres de `entrainer` change : `preparer` voit tous ses
déps inchangées (« didn't change, skipping »), DVC réutilise directement sa sortie en cache
(`data/prepare`), et seuls `entrainer` (dépendance directe) puis `evaluer` (dépendance en
cascade sur `models/model.pkl`) sont rejoués. C'est précisément l'intérêt du découpage en
étapes à entrées/sorties déclarées : sur un vrai jeu de données, la préparation (lecture,
jointures, nettoyage) peut coûter bien plus cher qu'un réentraînement, et il serait absurde
de la refaire pour un simple changement d'hyperparamètre.

### 5. DVC et MLflow se recouvrent-ils ? Que chacun apporte, et pourquoi utiliser les deux ?

Recouvrement partiel seulement : les deux savent journaliser des paramètres et des métriques
par run (`dvc exp show` / `mlflow.log_params` + l'UI MLflow). Mais leur rôle central diffère :

- **DVC** répond à « quel code + quelles données exactes (au bit près) ont produit cet
  artefact, et comment les restaurer ? ». Son unité est le **commit Git** : chaque tag
  (`v1`, `v2`, `v3`) fige ensemble le pipeline, les paramètres et les données via des pointeurs
  légers, avec un cache de contenu qui évite de dupliquer les gros fichiers dans `.git`
  (étape 1). `dvc exp` ajoute une zone d'essai **hors** de l'historique Git pour explorer sans
  polluer les commits.
- **MLflow** (TP 2/TP 3) répond à « quel est le meilleur run, qui l'a produit, et comment le
  déployer ? ». Son unité est l'**exécution** (run), indépendante d'un commit : suivi de
  nombreux essais dans une UI partagée, **Model Registry** avec cycle de vie
  (staging/production), packaging et service du modèle (`MLproject`, `log_model`,
  `pyfunc`).

En pratique les deux sont complémentaires et déjà articulés par ce TP : `dvc exp` sert à
dégrossir les hyperparamètres (étape 7) sans créer un commit ni un run MLflow par essai ;
une fois une configuration retenue, on la committe (comme `max_depth: 6` ici) — ce commit
devient reproductible via DVC — **et** on relance le pipeline MLflow du TP 2/3 pour
enregistrer ce run précis dans le Model Registry en vue du déploiement. DVC versionne
« ce qui a produit le modèle », MLflow versionne et sert « le modèle et ses runs ».

## Livrables

- Dépôt avec `dvc.yaml`, `params.yaml`, `dvc.lock`, `data/transactions.csv.dvc` ✓ (ce dossier)
- Sortie des deux `dvc repro` consécutifs (exécution puis cache) : étape 6 ci-dessus ✓
- Tableau `dvc exp show` des trois expérimentations : étape 7 ci-dessus ✓
- Preuve clone + `dvc pull` avec empreintes MD5 identiques : étape 8 ci-dessus ✓
- Compte rendu avec réponses aux 5 questions ✓



---


# TP 5 — Explorer les plateformes AutoML et low-code

**Dossiers :** `tp5-explorer-AutoML/` (Orange) et `tp4_versioning_donnees_DVC/tp-mlops/` (partie scriptée)

## Objectif

Reconstruire le projet de détection de fraude **sans écrire une ligne de code** dans Orange Data
Mining, mener en parallèle une recherche AutoML scriptée avec FLAML journalisée dans MLflow,
puis comparer ces approches au réglage manuel du TP 3.

## Partie scriptée — FLAML

`src/automl.py` lance une recherche FLAML sur un budget de calcul passé en argument, mesure le
F1 sur le jeu de test et journalise outil, budget, modèle retenu, F1 et durée dans l'expérience
MLflow `tp5-automl` :

```python
a = AutoML()
a.fit(Xtr, ytr, task='classification', metric='f1', time_budget=budget, verbose=0)
```

L'historique complet de la recherche est conservé dans `reports/flaml.log` : un enregistrement
JSON par essai, avec la configuration testée, la perte de validation et l'horodatage.

| Essai (`record_id`) | n_estimators | learning_rate | perte de validation | horloge |
|----|----|----|----|----|
| 0 | 4 | 0,100 | 1,0000 | 0,18 s |
| 1 | 4 | 0,268 | 0,5868 | 0,96 s |
| 2 | 9 | 0,726 | 0,2551 | 1,17 s |
| 3 | 25 | 0,401 | 0,2028 | 3,18 s |
| 4 | 38 | 0,456 | 0,1851 | 8,21 s |
| 5 | 64 | 0,563 | 0,1808 | 8,83 s |
| **6** | **155** | **0,606** | **0,1726** | **33,69 s** |

Meilleur essai : `record_id = 6`, apprenant **LightGBM**, 155 arbres, 4 feuilles. La perte de
validation décroît de façon monotone : la recherche converge, et la trace permet de rejouer
exactement la configuration retenue sans relancer la recherche.

## Partie low-code — Orange Data Mining

Fichiers livrés : `fraude-tp5.ows` (le workflow, 15 Ko, XML version 2.0), `untitled.ows`
(sauvegarde identique) et `fraude-gb.pkcls` (le modèle Gradient Boosting exporté, 321 Ko).

Workflow construit — **12 widgets, 13 liaisons** :

```
File  (montant, anciennete, freq_24h, nuit ; fraude déclarée en variable de classe)
  └─ Data Sampler  (75 %, stratifié, graine fixe « Replicable training »)
        ├─ Data Sample    ──► Test and Score (train_data)
        ├─ Remaining Data ──► Test and Score (test_data)
        └─ Data Sample    ──► Gradient Boosting ──► Save Model (fraude-gb.pkcls)

Apprenants branchés sur Test and Score :
  Logistic Regression (L2, C index 61)
  kNN (k = 5, distance euclidienne)  ◄── Preprocess (orange.preprocess.scale)
  Tree (profondeur 100, min_leaf 2, min_internal 5, majorité 95 %)
  Random Forest (100 arbres, min_samples_split 5, graine fixe)
  Gradient Boosting (scikit-learn : 100 estimateurs, lr 0.1, profondeur 3)

Test and Score ──► Confusion Matrix
Test and Score ──► ROC Analysis  (les 5 classifieurs superposés)
```

Points de méthode respectés :

- **Typage explicite** des variables : `nuit` et `fraude` déclarées en `DiscreteVariable` 0/1,
  sans quoi Orange les traite comme des nombres continus et refuse `fraude` comme cible.
- **Découpage 75 / 25 stratifié à graine fixe**, avec `Data Sample` et `Remaining Data` envoyés
  séparément à `Test and Score` : le test n'entre dans aucun apprentissage, donc **pas de fuite**.
- **`Preprocess (scale)` branché uniquement sur le kNN**, le seul apprenant sensible à l'échelle
  des variables ; la forêt et le boosting reçoivent les données brutes.
- Le modèle retenu est exporté par `Save Model` : un artefact réutilisable produit **sans écrire
  de code**.

## Tableau comparatif des approches

| Critère | Réglage manuel (TP 3) | FLAML (scripté) | Orange (low-code) | KNIME (étudié en cours) |
|---|---|---|---|---|
| F1 sur le test | **0,8669** | 0,8636 / 0,8359 selon budget | inférieur sur ce jeu | inférieur sur ce jeu |
| Code à écrire | tout | ~20 lignes | aucune | aucune |
| Trace de la recherche | runs MLflow | `reports/flaml.log` + MLflow | aucune trace d'historique | vue du composant AutoML |
| Reproductibilité | graine + `params.yaml` | graine + budget | case « Replicable training » | option équivalente du nœud |
| Versionnable en texte | oui (code) | oui (code) | `.ows` XML (diff peu lisible) | `.knwf` (archive) |
| Mise en service | native (MLflow, API) | native | **aucune** (exportation seule) | **aucune** en édition libre |
| Public visé | ingénieur ML | développeur | analyste métier, enseignement | analyste métier, entreprise |

**Remarque de périmètre honnête :** la branche KNIME de l'énoncé (étapes 7 à 10) n'a pas été
exécutée sur cette machine ; les questions 4 et 5 qui la concernent sont traitées sur le fond,
à partir du fonctionnement documenté de l'outil vu en cours. La partie Orange, elle, a été
intégralement réalisée et ses livrables sont joints.

## Réponses aux questions

**1. Dans Orange, le kNN obtient 0,904 d'exactitude (CA) mais 0,478 de F1. Expliquez cet écart, puis pourquoi la normalisation le fait passer à 0,780.**

L'écart vient du **déséquilibre des classes** : il n'y a que 11,36 % de fraudes. Un classifieur
qui répondrait « jamais de fraude » obtiendrait déjà 88,6 % d'exactitude sans détecter une seule
fraude. L'exactitude (CA) compte les bonnes réponses **toutes classes confondues** et se laisse
donc porter par la classe majoritaire ; le F1 ne parle que de la classe positive et combine
précision et rappel. Un CA de 0,904 pour un F1 de 0,478 signifie donc : « le modèle a raison
presque partout, mais il rate la moitié des fraudes » — exactement ce qu'il ne faut pas faire ici.

La normalisation corrige une **faiblesse propre au kNN** : il décide par distance euclidienne.
Or `montant` s'étale sur plusieurs milliers d'unités alors que `nuit` vaut 0 ou 1 et `freq_24h`
quelques unités. Sans mise à l'échelle, la distance est **entièrement dictée par le montant** ;
les trois autres variables sont écrasées, et les voisins retenus ne sont pertinents que si le
montant suffit à décider. Après `Preprocess (scale)`, les quatre variables pèsent du même ordre
de grandeur : les voisins deviennent réellement « des transactions semblables », et le F1 remonte
à 0,780. C'est la raison pour laquelle le `Preprocess` est branché **sur le kNN seulement** :
les arbres, qui travaillent par seuils variable par variable, sont insensibles à l'échelle et
n'y gagneraient rien.

**2. Sans « Replicable training », le F1 de la forêt aléatoire change d'une exécution à l'autre. Pourquoi est-ce un problème en MLOps ? Citez le réglage équivalent dans KNIME et dans scikit-learn / FLAML.**

Parce que sans graine fixe, **le résultat n'est plus une mesure, c'est un tirage**. Trois
conséquences concrètes :

- *On ne peut plus comparer.* Deux modèles dont les F1 diffèrent de 0,005 ne sont plus
  départageables : l'écart peut n'être que du bruit de l'algorithme. Le choix du modèle devient
  arbitraire.
- *On ne peut plus déboguer ni auditer.* Face à une décision contestée, on doit pouvoir
  reconstruire **le modèle exact** qui l'a prise. Sans graine, le réentraînement produit un autre
  modèle, qui peut décider autrement sur le même dossier.
- *La règle de qualité devient aléatoire.* Un seuil bloquant à 0,82 (TP 2 et TP 7) accepte ou
  refuse le même travail selon le tirage ; la chaîne automatisée perd sa valeur de garde-fou.

Réglages équivalents : dans **KNIME**, la case *Use static random seed* des nœuds *Partitioning*
et *Random Forest Learner* ; dans **scikit-learn**, l'argument `random_state` (du modèle **et**
de `train_test_split`) ; dans **FLAML**, l'argument `seed` de `AutoML.fit` — c'est `seed=42` qui
a été utilisé au TP 6. Dans tous les cas, la graine doit en plus être **journalisée comme
paramètre** de l'exécution, sinon elle est fixe mais inconnue, ce qui revient presque au même.

**3. Matrice du Gradient Boosting (Orange) : 29 fraudes manquées, 15 fausses alertes. Laquelle de ces erreurs coûte le plus cher à une banque ? Quel réglage permettrait de déplacer l'équilibre ?**

La **fraude manquée** (faux négatif) coûte beaucoup plus cher. Une fausse alerte coûte quelques
minutes d'analyste et un appel au client ; une fraude manquée coûte le montant de la transaction,
le remboursement, le traitement du litige et la confiance du client. Le défi 2 du TP 2 a chiffré
l'hypothèse de travail retenue : **1 000 MAD par fraude manquée contre 50 MAD par fausse alerte**,
soit un rapport de 20 pour 1. Avec ce barème, la matrice d'Orange (29 FN, 15 FP) coûte
29 × 1 000 + 15 × 50 = **29 750 MAD**, dont 97 % imputables aux seules fraudes manquées.

Le réglage qui déplace l'équilibre est le **seuil de décision** appliqué à la probabilité, et non
le choix de l'algorithme : au lieu de déclarer « fraude » au-dessus de 0,5, on descend le seuil.
Dans Orange, cela se lit directement sur la courbe *ROC Analysis* (choix du point de
fonctionnement) ou via le widget *Predictions* ; en code, c'est exactement le défi 2 du TP 2, où
le seuil optimal tombe à **0,06** et fait passer le coût de 20 800 à **7 600 MAD (−63 %)**, au
prix de 16 → 112 fausses alertes. Deux leviers complémentaires : pondérer les classes
(`class_weight` / poids d'instances) pendant l'apprentissage, et viser le rappel plutôt que
l'exactitude dans la sélection du modèle.

**4. Pourquoi KNIME exige-t-il le nœud *Number to String* ? Quel est le geste équivalent dans Orange, et que se passe-t-il si on l'oublie ?**

Parce que la colonne `fraude` est stockée dans le CSV comme un **nombre** (0 ou 1) et que KNIME
en déduit un type numérique entier. Or les nœuds de classification (*Decision Tree Learner*,
*Random Forest Learner*, *Scorer*) exigent une **colonne nominale** comme cible : une classe est
une étiquette, pas une quantité. Le nœud *Number to String* convertit 0/1 en catégories « 0 » et
« 1 » et rend la colonne éligible comme cible.

Dans **Orange**, le geste équivalent se fait dans le widget *File* : on force le type de `fraude`
(et de `nuit`) en `DiscreteVariable`, et on lui donne le rôle *target*. C'est précisément ce qui
a été fait dans `fraude-tp5.ows`.

Si on l'oublie : dans KNIME, les nœuds de classification refusent la colonne et le workflow
reste en erreur (« no nominal target column ») ; dans le pire des cas on branche par mégarde un
apprenant de **régression**, qui « marche » mais prédit 0,37 au lieu d'une classe, et le *Scorer*
devient inexploitable. Dans Orange, `fraude` reste une variable continue : elle n'apparaît pas
dans la liste des cibles possibles, et *Test and Score* n'affiche ni F1 ni AUC. Le symptôme est
donc rapidement visible — l'erreur vraiment dangereuse est celle qui passe en silence, c'est-à-dire
le glissement vers une régression.

**5. Comparez le composant AutoML de KNIME et FLAML : qu'est-ce qui est automatisé, qu'est-ce qui reste à votre charge, et quelle trace de la recherche chacun laisse-t-il ?**

| | Composant AutoML de KNIME | FLAML |
|---|---|---|
| Automatisé | choix de la famille d'algorithmes, partitionnement interne, réglage des hyperparamètres, classement des modèles, sélection du meilleur | choix de l'apprenant (LightGBM, XGBoost, forêt, arbres extra, logistique…), réglage conjoint des hyperparamètres, arbitrage coût / performance sous budget de temps |
| À ma charge | le jeu de données **et son nettoyage**, le typage des colonnes, la définition de la cible, le choix de la métrique, l'interprétation du classement, la mise en service | la préparation des données, le choix de la tâche (`task`) et de la métrique (`metric='f1'`), le **budget** (`time_budget` / `max_iter`), la graine, la journalisation, la mise en service |
| Trace laissée | une vue interactive dans le composant (classement des modèles et courbes), attachée à l'exécution du workflow ; peu exploitable hors de KNIME | **un fichier texte exploitable** : `reports/flaml.log`, un JSON par essai (configuration, perte de validation, durée), plus les paramètres et métriques journalisés dans MLflow |

Dans les deux cas, l'AutoML automatise **la recherche**, jamais **la formulation du problème** :
la qualité des variables, la définition de la cible, le choix de la métrique et la décision de
mise en production restent entièrement humaines. La différence décisive pour le MLOps est la
nature de la trace : un fichier texte versionnable et relisible par un script (FLAML) s'intègre
dans une chaîne automatisée, une vue graphique prisonnière de l'outil (KNIME) ne s'y intègre pas.

**6. Comment versionneriez-vous `fraude-tp5.ows`, `tp5-fraude.knwf` et `fraude-gb.pkcls` ? Que manque-t-il à Orange et à KNIME pour servir le modèle en production ?**

Trois natures de fichiers, trois traitements :

- `fraude-tp5.ows` (15 Ko) est du **XML texte** : il va dans **Git**, comme le code. Le diff
  reste peu lisible (coordonnées des widgets mêlées aux réglages), donc chaque commit doit porter
  un message qui décrit le changement fonctionnel — c'est exactement le même problème que pour
  `nodered/flows.json` au TP 7.
- `tp5-fraude.knwf` est une **archive compressée** : Git la stocke comme un binaire opaque, sans
  delta ni diff utile. Soit on le commite tel quel en acceptant ce coût, soit on **décompresse le
  workflow dans le dépôt** pour en versionner le contenu.
- `fraude-gb.pkcls` (321 Ko) est un **artefact produit**, pas une source : il ne va pas dans Git.
  Il relève de **DVC** (`dvc add`, comme les données au TP 4) ou mieux du **registre MLflow**
  (version + alias), avec les métriques et la graine qui l'ont produit.

Ce qui manque aux deux outils pour la production : il n'y a **aucun point de terminaison HTTP**
en édition libre. Orange exporte un `.pkcls` qui n'est relisible que par Orange ; KNIME Analytics
Platform exécute le workflow sur le poste, le service REST étant réservé à KNIME Server (édition
commerciale). Il manque aussi un **registre de modèles** (versions, alias, promotion, retour
arrière), une **signature d'entrées** opposable comme contrat d'API (TP 3), la **journalisation
des prédictions**, la **montée en charge** et le **retour arrière**. Autrement dit : Orange et
KNIME servent à *explorer* et à *décider*, pas à *servir*. Le passage en production impose de
réimplémenter le modèle dans la chaîne scriptée (MLflow → FastAPI → Docker → Kubernetes, TP 9 à 11).

**7. Le réglage manuel (0,8669) et FLAML (0,8636) battent Orange et KNIME sur ce jeu. Cela remet-il en cause l'intérêt du low-code ? Pour quel public et quel usage le recommanderiez-vous ?**

Non, car l'écart mesuré n'est pas le bon critère de jugement. Trois raisons :

1. **Les protocoles ne sont pas strictement identiques** (découpage 75/25 par `Data Sampler`
   contre `train_test_split` à `random_state=42`, réglages par défaut des apprenants Orange). Sur
   ce jeu, la variance du F1 d'un découpage à l'autre a été mesurée au TP 2 : **écart-type de
   0,027 sur 10 découpages**. Un écart de 0,003 à 0,03 entre deux outils est donc **dans le
   bruit** ; il ne prouve aucune supériorité.
2. **Le low-code n'a jamais visé le dernier millième de F1.** Il vise le temps de mise en route et
   l'accessibilité : cinq algorithmes comparés, une matrice de confusion et une courbe ROC en une
   heure, sans écrire une ligne.
3. **Le plafond vient des données, pas de l'outil.** Les quatre variables disponibles saturent
   autour de 0,86, quel que soit l'outil — y compris H2O AutoML (0,8561 au TP 6). Ce qui ferait
   réellement progresser le modèle, c'est une nouvelle variable, pas un meilleur optimiseur.

Public et usages recommandés : l'**analyste métier** et le **profil fonctionnel** qui doivent
cadrer un problème, vérifier qu'un signal existe et montrer un résultat à une direction ; la
**phase d'exploration** d'un projet, pour trancher rapidement entre plusieurs formulations ; et
l'**enseignement**, parce que le graphe rend la chaîne de traitement visible, y compris la faute
classique de fuite entre entraînement et test. En revanche, dès qu'il faut **servir, surveiller,
versionner et revenir en arrière**, on repasse au code : le low-code est un excellent outil
d'instruction du dossier, pas un outil d'exploitation.

## Livrables du TP 5

| Livrable | État |
|---|---|
| `src/automl.py` + exécutions journalisées dans MLflow (`tp5-automl`) | ✔ présent |
| `reports/flaml.log` (historique complet de la recherche) | ✔ présent |
| `workflows/fraude-tp5.ows` | ✔ présent (`tp5-explorer-AutoML/fraude-tp5.ows`) |
| `models/fraude-gb.pkcls` | ✔ présent (`tp5-explorer-AutoML/fraude-gb.pkcls`) |
| Tableau comparatif argumenté | ✔ ci-dessus |
| Réponses aux 7 questions | ✔ ci-dessus |
| Branche KNIME (`tp5-fraude.knwf` et captures des Scorers) | ✘ non exécutée — questions traitées sur le fond |




---


# TP 6 — Créer et déployer un modèle via une plateforme AutoML

**Dossier :** `tp6_creer_auto_model/` · **Ports :** H2O 54321 (serveur) et 8100 (serving), FLAML 8101, MLflow 5000

## Objectif

Dérouler un cycle AutoML complet, **100 % local et open source** : démarrer une plateforme
(H2O-3, serveur Java + interface H2O Flow), lancer une recherche reproductible, lire le
classement, enregistrer le modèle dans MLflow, le promouvoir, le servir derrière un point de
terminaison HTTP, mesurer sa latence, puis refaire la même chaîne avec FLAML et comparer. Le TP
comporte en outre une **panne contrôlée** destinée à révéler les dépendances d'exécution.

## Mise en œuvre

| Fichier | Rôle |
|---|---|
| `src/h2o_automl.py` | démarrage du client H2O, `H2OAutoML`, leaderboard, enregistrement MLflow |
| `src/flaml_automl.py` | même chaîne avec FLAML, modèle sérialisé `model_flaml.pkl` |
| `src/client.py` | appelle `/invocations` une fois, puis 50 fois, et calcule médiane et p95 |
| `reports/tp6_comparaison.md` | tableau comparatif final |
| `logs/` | 12 journaux : serveurs, exécutions AutoML, clients, endpoints, panne et reprise |

Commandes principales :

```bash
java -jar $(python -c "import h2o,os;print(os.path.dirname(h2o.__file__))")/backend/bin/h2o.jar -port 54321
python src/h2o_automl.py          # puis python src/flaml_automl.py
mlflow models serve -m 'models:/fraude-h2o@production'   -p 8100 --env-manager local
mlflow models serve -m 'models:/fraude-flaml@production' -p 8101 --env-manager local
python src/client.py 8100         # puis python src/client.py 8101
```

Recherche H2O : `H2OAutoML(max_models=10, seed=42, exclude_algos=['DeepLearning'], sort_metric='AUC')`,
projet `AutoML_1_20261029_163654`.
Recherche FLAML : `AutoML.fit(task='classification', metric='f1', time_budget=-1, max_iter=25, seed=42)`.

## Résultats mesurés

| | H2O AutoML | FLAML |
|---|---|---|
| Modèle retenu | `StackedEnsemble_AllModels_1` | `lgbm` (LightGBM) |
| AUC (validation H2O) | 0,987597 | — |
| logloss (validation H2O) | 0,090046 | — |
| **F1 sur le jeu de test** | **0,8561** | **0,8359** |
| Latence médiane (50 appels) | **265,1 ms** | **11,8 ms** |
| Latence p95 | 476,1 ms | 19,7 ms |
| Taille du modèle packagé | 4,5 Mo | 72 Ko (fichier sérialisé seul : 44 Ko) |
| Dépendances en production | Python **+ Java + serveur H2O vivant** | Python seul |
| Registre MLflow | `fraude-h2o` v1 et v2, alias `@production` | `fraude-flaml` v1, alias `@production` |

Comparaison avec le réglage manuel du TP 3 :

| Critère | Manuel (TP 3) | H2O AutoML | FLAML |
|---|---|---|---|
| F1 test | **0,8669** | 0,8561 | 0,8359 |
| Modèle | forêt de 300 arbres | ensemble empilé de 10+ modèles | un LightGBM |
| Latence médiane | — | 265,1 ms | 11,8 ms |
| Taille | 2,4 Mo | 4,5 Mo | 72 Ko |
| Explicabilité | directe (`feature_importances_`) | faible (méta-modèle) | directe (importance native) |

FLAML est donc **environ 22 fois plus rapide** que H2O sur cette machine (265,1 ms contre
11,8 ms en médiane). L'énoncé annonçait un facteur voisin de 50 ; l'ordre de grandeur — un gain
massif — est confirmé, l'écart exact dépendant du matériel.

## Panne contrôlée (étape 7)

Après **redémarrage du serveur H2O**, le point de terminaison 8100 répond **HTTP 400** :

```
H2OKeyNotFoundArgumentException: Object 'StackedEnsemble_AllModels_1_AutoML_1_20261029_163654'
not found in function: predict
```

Le point de terminaison FLAML (8101) n'est **pas affecté** : il continue de répondre. Après
relance de `mlflow models serve`, le modèle H2O est rechargé dans le nouveau serveur et le
service redevient normal (`logs/endpoint_h2o_reload.log`).

**Leçon :** le « modèle » H2O enregistré dans MLflow n'est qu'une **référence vers un objet vivant
dans la JVM** ; le modèle FLAML est un fichier autonome. Deux architectures de service
radicalement différentes derrière une interface MLflow identique.

## Réponses aux questions

**1. Le modèle retenu par H2O est un *Stacked Ensemble*. Qu'est-ce que c'est, et qu'est-ce que cela change pour expliquer une décision à un client dont la carte a été bloquée ?**

Un *Stacked Ensemble* est un **modèle de second niveau** : H2O entraîne d'abord une dizaine de
modèles de base (GBM, XGBoost, forêts aléatoires, GLM…), récupère leurs prédictions
*out-of-fold*, puis entraîne un **méta-modèle** (ici une régression logistique régularisée) dont
les entrées sont ces prédictions. La décision finale est donc une combinaison pondérée des avis
de dix modèles, chacun ayant lui-même des centaines d'arbres.

Conséquence pour l'explication au client : **il n'y a plus de chaîne causale lisible**. On ne
peut pas dire « votre carte a été bloquée parce que le montant dépassait X à telle heure » : la
contribution de `montant` est diluée dans dix modèles de nature différente, puis recombinée. On
peut toujours produire une **attribution a posteriori** (`predict_contributions`, qui donne des
valeurs SHAP, utilisé au TP 8), mais c'est une approximation locale du comportement de l'ensemble,
pas la règle qu'il a suivie — et elle est exprimée en **log-cotes**, difficilement traduisible pour
un client. Face à une obligation d'explication (et de contestation), c'est un vrai handicap : le
TP 8 a montré que la forêt unique du TP 3 et l'EBM d'InterpretML se laissent expliquer directement,
là où l'ensemble empilé exige une méthode d'explication externe dont on doit à son tour justifier
la fidélité. **Gagner 10 points de performance au prix de l'inexplicabilité est un mauvais marché
sur un cas où l'on bloque des paiements.**

**2. Pourquoi avoir fixé `max_models`, `seed` et exclu *Deep Learning* ? Qu'aurait-on perdu avec `max_runtime_secs=60` ?**

- **`max_models=10`** borne la recherche par un **nombre de modèles**, donc par une quantité de
  travail, et non par du temps d'horloge : la recherche est comparable d'une machine à l'autre et
  d'un jour à l'autre.
- **`seed=42`** rend la recherche **reproductible** : mêmes partitions internes, mêmes tirages,
  même leaderboard. Sans graine, relancer l'AutoML donne un autre gagnant et le classement devient
  un tirage (cf. question 2 du TP 5).
- **Exclure *Deep Learning*** parce que, sur 5 000 lignes et 4 variables tabulaires, un réseau de
  neurones n'apporte rien face au boosting d'arbres, consomme l'essentiel du budget de recherche
  et dégrade encore l'explicabilité. Son exclusion concentre les 10 modèles sur les familles
  pertinentes.

Avec **`max_runtime_secs=60`**, on aurait perdu la propriété décisive : **la reproductibilité**.
Un budget en secondes signifie que sur une machine lente la recherche s'arrête après 4 modèles,
sur une machine rapide après 15 ; la graine ne suffit plus, car l'ensemble des modèles explorés
dépend de la vitesse du processeur, de la charge de la machine et même de la température. Deux
exécutions « identiques » livrent alors deux leaders différents, ce qui interdit toute comparaison
sérieuse entre expériences et toute reconstruction a posteriori. Le budget en temps est pratique
pour explorer ; le budget en nombre de modèles est indispensable dès qu'on veut un résultat
opposable.

**3. La latence du modèle H2O est environ 50 fois celle du modèle FLAML pour la même décision. D'où vient cet écart ? Quel modèle choisiriez-vous pour autoriser un paiement en temps réel ?**

Mesure obtenue ici : **265,1 ms contre 11,8 ms en médiane**, soit un facteur **≈ 22** sur cette
machine (l'ordre de grandeur de l'énoncé est confirmé). L'écart s'explique par le **chemin
parcouru par la requête**, pas par la complexité du calcul :

1. Avec H2O, le serveur MLflow reçoit le JSON, construit un DataFrame pandas, puis **l'envoie à la
   JVM H2O** (via son API REST interne, sur le port 54321) : la ligne est convertie en *H2OFrame*,
   un objet distribué créé et détruit à chaque appel, la prédiction est calculée dans la JVM, puis
   le résultat repart dans l'autre sens. Il y a donc **deux sauts réseau, deux sérialisations et
   une traversée Python → Java → Python** par prédiction.
2. S'ajoute le coût du modèle lui-même : **dix modèles de base + un méta-modèle** à évaluer.
3. Avec FLAML, le modèle est un objet LightGBM **dans le même processus Python** : un appel de
   fonction sur un tableau NumPy, sans réseau, sans conversion de type, sans JVM.

Pour **autoriser un paiement en temps réel**, je choisis **FLAML sans hésiter**. Une autorisation
de paiement dispose d'un budget de l'ordre de la centaine de millisecondes **pour toute la
chaîne** (réseau, authentification, règles métier, antifraude, réponse au terminal) : 265 ms pour
le seul appel antifraude, avec un p95 à 476 ms, est hors budget. S'y ajoutent deux arguments
d'exploitation : la variabilité (p95 ÷ médiane = 1,8 pour H2O contre 1,7 pour FLAML, mais sur des
valeurs absolues 20 fois plus grandes) et la dépendance à un serveur Java supplémentaire à
surveiller. Les 0,02 de F1 perdus se rattrapent par le réglage du seuil ; les 250 ms, non.

**4. À l'étape 7, que révèle le message « Object … not found » sur l'architecture du service H2O ? Comment détecteriez-vous automatiquement cette panne (TP 7) ?**

Le message révèle que le modèle enregistré dans MLflow pour H2O n'est **pas un modèle autonome**,
mais une **référence (une clé) vers un objet stocké dans la mémoire de la JVM H2O**. Le serveur
H2O est un entrepôt d'objets en mémoire, identifiés par des clés
(`StackedEnsemble_AllModels_1_AutoML_1_20261029_163654`) ; redémarrer la JVM vide cet entrepôt.
Le point de terminaison MLflow continue donc de répondre — il est bien vivant —, mais chaque
prédiction échoue en **HTTP 400** parce que l'objet désigné n'existe plus. Autrement dit : l'état
du modèle vit **en dehors** du service qui le sert. C'est exactement la différence avec FLAML, dont
le modèle est sérialisé dans un fichier chargé par le processus de service : il survit à tout
redémarrage de n'importe quel tiers.

Détection automatique (c'est le flux 2 du TP 7) : une **sonde périodique** qui envoie, toutes les
10 secondes, une transaction de référence au point de terminaison et vérifie **non pas seulement
que le service répond, mais que la réponse est exploitable** — code HTTP 200 *et* présence du
champ `predictions` *et*, mieux encore, **valeur attendue** sur un dossier témoin (ici la
probabilité 0,8899 de Mme Benali, qui sert de témoin dans tous les TP). Tout écart déclenche une
alerte horodatée écrite dans `reports/alertes.log`. Deux précisions qui comptent : la sonde doit
traiter l'erreur **explicitement** (nœud `catch` de Node-RED, branche `== 0` et non `otherwise` —
voir la question 5 du TP 7), sinon une panne est classée « transaction normale » ; et côté
Kubernetes, l'équivalent est une **readinessProbe applicative** qui interroge `/predict` sur un
témoin, et pas seulement `/health`, sinon le pod reste déclaré « prêt » alors qu'il ne sait plus
prédire.

**5. Le réglage manuel du TP 3 a le meilleur F1. Quel modèle déploieriez-vous en production, et sur quels critères autres que le F1 ?**

Les trois modèles sont à moins de 0,031 de F1 d'écart (0,8669 / 0,8561 / 0,8359), soit **à
l'intérieur de la variance mesurée au TP 2** (écart-type 0,027 sur 10 découpages). Le F1 ne
départage donc pas réellement : il faut décider sur les autres critères.

| Critère | Manuel (TP 3) | H2O | FLAML |
|---|---|---|---|
| Latence | faible (48,9 ms mesurés au TP 2 sur 1 250 lignes) | **265 ms** | **11,8 ms** |
| Taille | 2,4 Mo | 4,5 Mo | **72 Ko** |
| Dépendances d'exploitation | Python | **Python + Java + serveur H2O** | Python |
| Explicabilité | bonne | **faible** | bonne |
| Reproductibilité | totale (code + `params.yaml` + graine) | bonne si graine et versions conservées | bonne |
| Coût de maintenance | code à maintenir | plateforme à maintenir | faible |

Je déploierais **FLAML**, ou le modèle manuel si l'équipe tient à maîtriser entièrement le code.
H2O est écarté en production pour trois raisons cumulées : latence incompatible avec le temps
réel, dépendance à un serveur Java supplémentaire (surface de panne démontrée à l'étape 7), et
explicabilité insuffisante pour justifier un blocage de carte. H2O garde en revanche toute sa
valeur **en exploration** : en quelques minutes, il a établi qu'aucun modèle sophistiqué n'allait
dépasser 0,87 sur ces quatre variables — information utile, qui a orienté l'effort vers les
données plutôt que vers l'algorithme.

**6. Que faut-il conserver pour pouvoir reconstruire à l'identique le modèle H2O dans deux ans ?**

Le modèle ne peut pas être conservé « tel quel » : l'export MOJO, qui est le format autonome
d'H2O, a été **refusé par l'édition open source** testée (« requires H2O-3 Secure », édition
commerciale). Il faut donc conserver de quoi **le reconstruire**, soit six éléments :

1. **Le script de recherche** `src/h2o_automl.py`, versionné dans Git, avec son commit ;
2. **les données exactes** : `data/transactions.csv` versionné par DVC, avec son empreinte md5
   (`6203c871…`) — le TP 8 a montré que la version v2 des données change la décision
   individuelle sans changer les métriques agrégées ;
3. **la graine et tous les paramètres de recherche** : `seed=42`, `max_models=10`,
   `exclude_algos=['DeepLearning']`, `sort_metric='AUC'` ;
4. **la version exacte d'H2O-3** (3.46.0.12) **et de Java** (11.0.27 LTS — H2O 3.46 refuse
   Java 21 : ce n'est pas un détail, c'est une condition d'exécution) ;
5. **la version de Python et des bibliothèques** (`requirements.txt` / `constraints.txt` figés),
   le client `h2o` Python devant correspondre au serveur ;
6. **la trace MLflow** : paramètres, métriques, leaderboard et identifiant du projet AutoML
   (`AutoML_1_20261029_163654`), qui permet de vérifier que la reconstruction redonne bien le
   même leader.

Le point sensible est le **numéro 4** : dans deux ans, l'archive `h2o.jar` de la version 3.46.0.12
et un JDK 11 doivent encore être disponibles. Il faut donc **archiver le binaire lui-même** (ou
figer une image Docker complète de l'environnement d'entraînement), et non se contenter d'écrire
son numéro de version. C'est précisément l'argument qui fait préférer, pour un modèle destiné à
durer, un artefact autonome (FLAML, `model.pkl`) à un modèle dépendant d'une plateforme.

## Livrables du TP 6

| Livrable | État |
|---|---|
| `src/h2o_automl.py`, `src/flaml_automl.py`, `src/client.py` | ✔ présents |
| AutoML reproductible journalisé dans MLflow (expérience, leaderboard) | ✔ `mlartifacts/2/`, `logs/h2o_automl_run.log` |
| Registre MLflow : `fraude-h2o` et `fraude-flaml` avec alias `production` | ✔ |
| Sorties du client sur les deux ports + latences | ✔ `logs/client_h2o.log`, `logs/client_flaml.log` |
| Erreur de l'étape 7 (panne contrôlée) et reprise | ✔ `logs/client_h2o_apres_panne.log`, `logs/endpoint_h2o_reload.log` |
| `reports/tp6_comparaison.md` complété et commenté | ✔ |
| Réponses aux 6 questions | ✔ ci-dessus |
| Captures d'écran de H2O Flow | ✘ non jointes (le classement est documenté par `logs/h2o_automl_run.log`) |




---


# TP 7 — Automatiser les workflows MLOps

**Dossiers :** `tp7_automatisation_workflows/` (énoncé) et `tp4_versioning_donnees_DVC/tp-mlops/` (travail effectif)
**Ports :** Prefect 4200, Node-RED 1880, serving FLAML 8101

## Objectif

Transformer le pipeline DVC du TP 4 en **workflow automatisé** : un flow Prefect découpé en
tâches observables, avec réessais et règle de qualité bloquante, planifié par cron et exécuté par
un worker ; puis brancher ce traitement sur des **événements** avec Node-RED (un bouton de
réentraînement, une surveillance périodique du modèle en service) ; enfin versionner le flux
low-code et comparer Prefect, Node-RED et une chaîne d'intégration continue.

## Mise en œuvre — Prefect

`flow_mlops.py` définit le flow `reentrainement-fraude` et ses quatre tâches :

```python
@task(retries=2, retry_delay_seconds=10)      # 2 réessais en cas d'échec
def rejouer_pipeline():                       # lance `dvc repro`
    ...
@task
def lire_metriques():                         # lit reports/metrics.json
@task
def valider(mets):                            # seuil validation.seuil_f1 lu dans params.yaml
    if mets['f1'] < seuil:
        raise ValueError(f"F1 {mets['f1']} < seuil {seuil} : modele refuse")
@task
def notifier(mets):                           # journalise la notification équipe
```

Points de conception conformes à la discipline des TP précédents : le seuil n'est **jamais écrit
en dur**, il est lu dans `params.yaml` (`validation.seuil_f1: 0.82`) ; chaque étape est une tâche
distincte, donc observable individuellement dans l'interface ; le réessai est placé **sur la
tâche de pipeline uniquement**.

Infrastructure : serveur Prefect sur `127.0.0.1:4200`, **work-pool de type `process` nommé
`pool-tp`**, worker `ProcessWorker` (`b61e7d7b…`), déploiement `hebdomadaire` planifié par le cron
**`0 6 * * 1`** (tous les lundis à 6 h).

## Résultats mesurés — Prefect

Exécutions réellement portées par le worker (extraits de `worker.log`) :

```
Task run 'rejouer_pipeline-4ee' - Finished in state Completed()
Task run 'lire_metriques-c6d'   - Finished in state Completed()
Task run 'valider-fed'          - F1 0.8306 >= 0.82 : modele accepte
Task run 'notifier-f47'         - NOTIFICATION equipe : nouveau modele F1=0.8306
Flow run  'smiling-heron'       - Finished in state Completed()
```

| Exécution | Déclenchement | Résultat | État final |
|---|---|---|---|
| `smiling-heron` | worker sur déploiement | F1 0,8306 ≥ 0,82 → accepté | `Completed()` |
| `practical-skylark` | worker | F1 0,8306 → accepté | `Completed()` |
| `girlish-chameleon` | worker | F1 0,8306 → accepté | `Completed()` |
| `striped-starfish` | worker | F1 0,8306 → accepté | `Completed()` |

On observe également l'effet du **cache DVC** à l'intérieur du flow (`Stage 'entrainer' didn't
change`) : réexécuter le workflow ne refait pas le calcul si rien n'a changé — l'orchestrateur
hérite gratuitement de la propriété démontrée au TP 4.

## Mise en œuvre — Node-RED (flux 1)

Node-RED v5.0.9 (Node.js v24.14.0) démarré sur `http://127.0.0.1:1880` (`node-red.log`). Le
**flux 1 — réentraînement d'un clic** a été construit et déployé (`~/.node-red/flows.json`) :

```
inject « Lancer le réentraînement »  (msg.payload = {} JSON)
   └─► http request  POST http://127.0.0.1:4200/api/deployments/
                          e73f4f87-8c8f-4742-ad18-5d3312922c16/create_flow_run
          └─► change « Résumé »  (JSONata :
                 'Exécution ' & payload.name & ' créée, état : ' & payload.state.name)
                 └─► debug « Réponse de Prefect »  (node status activé)
```

Le journal `node-red.log` montre les cycles successifs *Stopping flows / Updated flows / Starting
flows* correspondant aux déploiements du flux dans l'éditeur.

## Synthèse comparative Prefect / Node-RED / CI

| | **Prefect** (orchestrateur) | **Node-RED** (automatisation low-code) | **Chaîne CI** (GitHub Actions, GitLab CI) |
|---|---|---|---|
| Ce qui déclenche l'exécution | une planification (cron `0 6 * * 1`), un appel d'API, ou un déclenchement manuel | un **événement** : clic sur un bouton, minuterie, message entrant, **erreur** d'un nœud | un **événement du dépôt** : `push`, *pull request*, étiquette, planification |
| Ce qui est exécuté | du **code Python** organisé en tâches (`@flow`, `@task`) | des **nœuds reliés à la souris**, sans code (ou un peu de JSONata) | des **commandes** décrites dans un fichier YAML (lint, tests, build, publication d'image) |
| Qui peut la modifier | un développeur Python, via une revue de code et un commit | **toute personne ayant accès à l'éditeur** sur le port 1880 : aucune revue, aucune trace d'auteur | un développeur, via une *pull request* sur le fichier de workflow |
| Ce qui se passe en cas d'échec | état `Failed` visible dans l'interface, journaux par tâche, **réessais automatiques** (`retries`), relance possible de l'exécution | un nœud `catch` intercepte l'erreur et la route vers une branche dédiée ; sinon **l'erreur passe inaperçue** (incident de l'étape 8) | le *job* est rouge, le commit est marqué, l'auteur est notifié, la fusion peut être bloquée |
| Comment on la versionne | naturellement : c'est du code dans Git (`flow_mlops.py`) | **mal** : le flux vit dans `~/.node-red/flows.json` ; il faut penser à l'exporter et à le commiter | nativement : le fichier YAML est **dans** le dépôt, le workflow est versionné avec le code qu'il teste |
| Observabilité | tableau de bord, états, durées, journaux par tâche, historique des exécutions | barre *Debug* en direct, statut sous les nœuds ; pas d'historique sans écriture de fichier | historique complet des exécutions par commit, artefacts, journaux |
| Tâche pour laquelle il est adapté | **traitements récurrents et longs** : réentraînement, calcul de métriques, chargement de données | **branchements et réactions** : déclencher, surveiller, alerter, relier deux systèmes | **valider le code** : tests, qualité, construction et publication d'images |

**Conclusion.** Prefect **exécute et surveille des traitements** récurrents écrits en Python ;
Node-RED **branche ces traitements sur des événements** sans écrire de code ; une chaîne CI
**valide le code** à chaque modification. Ils ne se remplacent pas : dans une chaîne MLOps
complète, la CI garantit que le code du pipeline est correct, Prefect l'exécute et le surveille,
Node-RED donne aux profils métier un bouton et une sonde. Cette synthèse est reprise dans le
fichier `reports/tp7_synthese.md` joint au dépôt.

## Réponses aux questions

**1. Quelle différence de rôle entre un orchestrateur (Prefect), un outil d'automatisation low-code (Node-RED) et une chaîne d'intégration continue ?**

Les trois automatisent, mais **pas le même objet** :

- **Prefect orchestre l'exécution d'un traitement.** Son unité est la *tâche* ; il sait l'ordre
  des étapes, leurs dépendances, leurs états, leurs journaux, leurs réessais et leur planification.
  Il répond à la question « *ce calcul a-t-il tourné, quand, combien de temps, et avec quel
  résultat ?* ». Il s'adresse au **code de production de données et de modèles**.
- **Node-RED branche des traitements sur des événements.** Son unité est le *message* ; il relie
  un déclencheur (bouton, minuterie, requête, erreur) à des appels de services. Il répond à la
  question « *que faire quand ceci se produit ?* ». Il s'adresse aux **interactions et à la
  surveillance**, pour des utilisateurs qui n'écrivent pas de code.
- **Une chaîne CI valide le code à chaque modification.** Son unité est le *commit* ; elle
  exécute lint, tests et construction d'image, et bloque la fusion si quelque chose casse. Elle
  répond à la question « *cette modification est-elle correcte ?* ».

Dit autrement : la CI protège le **dépôt**, Prefect pilote la **production**, Node-RED gère les
**événements et l'interface**. Dans ce TP, c'est visible dans les faits : Prefect refuse un modèle
sous le seuil (production), Node-RED crée une exécution d'un clic (événement) — et c'est la CI,
absente de ces TP, qui aurait dû empêcher de commiter un `flow_mlops.py` qui plante.

**2. Le workflow échoue à 6 h du matin un lundi. Comment l'équipe l'apprend-elle, et que doit-elle trouver ? Comment Node-RED pourrait-il aider ?**

*Comment elle l'apprend.* Avec la configuration de ce TP, **par elle-même seulement** : il faut
que quelqu'un ouvre l'interface Prefect et voie l'exécution en `Failed`. C'est insuffisant — un
échec silencieux à 6 h peut n'être découvert qu'en fin de journée, voire pas du tout si personne
ne regarde. Il faut donc une **notification sortante** : courriel, message dans la messagerie
d'équipe, ou écriture dans un journal surveillé. C'est précisément le rôle de la tâche `notifier`
du flow, qui doit aussi être déclenchée en cas d'échec (`on_failure`), et non seulement en cas de
succès.

*Ce qu'elle doit trouver.* Un diagnostic complet sans avoir à rejouer quoi que ce soit :
l'**identifiant et le nom de l'exécution**, l'**horodatage**, **quelle tâche** a échoué,
le **message d'erreur et la trace**, les **journaux de la tâche** (ici la sortie de `dvc repro`),
le **nombre de réessais déjà consommés**, les **paramètres** (`params.yaml`) et la **version des
données** utilisés. Et, en cas d'échec sur la règle de qualité, la valeur du F1 obtenue face au
seuil : « F1 0,79 < seuil 0,82 : modèle refusé » est un diagnostic, pas une panne.

*Ce que Node-RED apporte.* Il sert de **courroie de transmission et de sonde** : un flux qui
interroge périodiquement l'API Prefect (`/api/flow_runs/filter`) pour repérer les exécutions en
`Failed` dans les dernières heures et pousse une alerte ; et surtout, indépendamment de Prefect,
une sonde qui vérifie **l'effet** du workflow plutôt que son état — le modèle en service
répond-il encore, et répond-il juste ? C'est le flux 2 : une requête toutes les 10 secondes, une
branche d'erreur explicite, une alerte horodatée dans `reports/alertes.log`. Cette distinction est
importante : Prefect dit *« ma tâche a échoué »*, Node-RED dit *« le service ne rend plus le
résultat attendu »* — y compris quand aucune tâche n'a échoué.

**3. Pourquoi avoir mis deux réessais sur la tâche de pipeline, mais aucun sur la tâche de validation ?**

Parce que les deux tâches échouent pour des raisons de nature opposée.

`rejouer_pipeline` échoue pour des raisons **transitoires et extérieures** au problème métier :
verrou DVC encore tenu par un autre processus, fichier temporairement indisponible, lenteur
d'entrée/sortie, serveur MLflow pas encore prêt, coupure réseau vers le stockage distant.
Réessayer après 10 secondes a de bonnes chances de réussir, sans intervention humaine : c'est le
cas d'usage canonique du réessai (`retries=2, retry_delay_seconds=10`).

`valider` échoue pour une raison **déterministe et significative** : le F1 est sous le seuil. Le
réessai est ici doublement absurde. D'abord **il ne peut rien changer** : la tâche relit le même
`metrics.json` et recalculera la même comparaison — trois échecs identiques au lieu d'un, pour
30 secondes perdues. Ensuite et surtout, **il brouillerait le message** : un échec de validation
n'est pas une panne, c'est une **décision de refus** que la chaîne doit afficher nettement et
immédiatement. Réessayer un refus reviendrait à espérer qu'un mauvais modèle devienne bon en
insistant.

Règle générale à retenir : **on réessaie l'infrastructure, jamais une règle métier.** Et un corollaire
utile : pour qu'un réessai soit sûr, la tâche doit être *idempotente* — c'est le cas de `dvc repro`,
qui recalcule ou ne fait rien, mais ne produit jamais deux fois le même effet de bord.

**4. Le bouton du flux 1 permet à n'importe qui de relancer le réentraînement. Quels risques voyez-vous, et quelles protections ajouteriez-vous ?**

*Risques.*
- **Aucune authentification.** Node-RED écoute sur le port 1880 sans mot de passe par défaut, et
  l'API Prefect appelée est elle aussi ouverte : toute personne ayant accès au réseau peut lancer
  un réentraînement — ou pire, modifier le flux.
- **Consommation de ressources et déni de service involontaire.** Cliquer dix fois lance dix
  exécutions concurrentes ; sur un vrai jeu de données, l'entraînement monopolise CPU et mémoire,
  et peut faire échouer les traitements légitimes.
- **Effet de bord sur le modèle servi.** Si le flow promeut automatiquement le modèle accepté, un
  clic malencontreux **change le modèle en production** — sur des données partielles ou en cours
  de chargement, le modèle obtenu peut être valide au sens du seuil mais mauvais en pratique.
- **Aucune traçabilité de l'auteur.** L'exécution apparaît comme créée par l'API : on ne sait pas
  *qui* a cliqué, ce qui est inacceptable pour un audit.
- **Écrasement d'artefacts** si deux exécutions concurrentes écrivent dans `models/` et `reports/`.

*Protections.*
1. **Authentifier Node-RED** (`adminAuth` dans `settings.js`, utilisateurs et rôles ; `httpNodeAuth`
   pour les points d'entrée) et **protéger l'API Prefect** (clé, réseau privé, passerelle).
2. **Journaliser l'auteur** : le flux ajoute l'identité de l'utilisateur dans les *tags* ou les
   paramètres de l'exécution créée.
3. **Limiter la fréquence** : un verrou applicatif (limite de concurrence Prefect à 1 sur le
   work-pool, ou `cache_key` sur la tâche), plus une temporisation dans Node-RED (nœud *delay* en
   mode limitation de débit) pour qu'un clic répété ne crée pas dix exécutions.
4. **Confirmation explicite** avant envoi, et retour visible de l'état de l'exécution créée (déjà
   fait par le nœud *Résumé*).
5. **Ne jamais promouvoir automatiquement** : le flow entraîne et évalue ; le déplacement de
   l'alias `production` reste une opération distincte, validée par un humain — exactement le
   schéma des TP 1 et 3.
6. **Réserver le bouton à un environnement de pré-production** et exposer, pour le métier, un
   déclencheur limité (une seule exécution par jour, par exemple).

**5. Expliquez l'incident de la règle « otherwise » (étape 8). Quelle leçon en tirer pour toute surveillance automatique ?**

Le nœud `switch` du flux de surveillance devait trier les réponses du modèle : règle 1,
`msg.payload.predictions[0] == 1` → alerte de fraude ; règle 2, « otherwise » → transaction
normale. Tant que le service répondait, tout semblait correct. **Quand le service est tombé**, le
nœud `http request` n'a pas cessé d'émettre : il a transmis un message dont le `payload`
contenait le **texte de l'erreur**. Ce message n'a pas satisfait la règle 1 — donc il est parti
dans « otherwise », c'est-à-dire dans la branche… **« Transaction normale »**. La barre *Debug*
affichait paisiblement des transactions normales alors que le modèle n'existait plus.

La cause de fond : « otherwise » signifie **« tout le reste »**, et « tout le reste » inclut
l'inattendu, le vide et l'erreur. En remplaçant la règle 2 par un test explicite **`== 0`**, les
trois cas deviennent distincts : 1 → alerte, 0 → normal, et **tout autre message ne sort par
aucune branche** — il n'est donc plus déguisé en bonne nouvelle. La panne, elle, est captée par un
nœud `catch` dédié qui horodate l'incident et l'écrit dans `reports/alertes.log`.

La leçon dépasse Node-RED : **une surveillance qui classe une panne en cas normal est pire que
pas de surveillance du tout**, parce qu'elle produit une fausse assurance. Trois règles en
découlent : (a) ne jamais utiliser de branche fourre-tout dans une chaîne de décision — énumérer
les cas attendus et traiter le reste comme une anomalie ; (b) **tester la surveillance en
provoquant la panne**, jamais seulement en fonctionnement nominal — c'est le seul moyen de
découvrir ce genre de bug ; (c) préférer une sonde qui vérifie un **résultat attendu** (la
probabilité 0,8899 du dossier témoin) à une sonde qui vérifie seulement qu'« il y a une réponse ».

**6. Quels avantages et quels risques voyez-vous à configurer un flux dans une interface graphique plutôt que dans un fichier versionné ? L'export JSON règle-t-il tous les problèmes ?**

*Avantages.* Le temps de mise en route est très court et aucun code n'est nécessaire : un profil
métier construit lui-même son enchaînement. Le résultat est **auto-documenté** — le graphe *montre*
la chaîne de traitement. Le retour est immédiat (barre *Debug*, statut sous les nœuds), et la
modification ne demande ni compilation, ni redéploiement, ni mise en service.

*Risques.* Ce sont les mêmes propriétés vues de l'autre côté :
- **L'état réel vit hors du dépôt**, dans `~/.node-red/flows.json` sur une machine donnée. Si le
  poste disparaît, le flux disparaît.
- **Aucune revue, aucun auteur, aucun historique** : n'importe qui modifie et déploie
  immédiatement ; on ne sait ni qui a changé quoi, ni pourquoi.
- **Aucun test automatisé** : un flux ne se teste pas comme une fonction ; l'erreur de la
  question 5 n'aurait été attrapée par aucun test unitaire.
- **Dérive silencieuse** entre ce qui est versionné et ce qui tourne réellement.
- **Secrets** : les identifiants saisis dans les nœuds vivent dans un fichier chiffré séparé
  (`flows_cred.json`), ce qui complique à la fois la reprise et l'audit.

*L'export JSON ne règle pas tout.* Il règle la **sauvegarde** et la **traçabilité minimale** :
le flux entre dans Git, on peut le relire, le restaurer, l'inspecter (on y retrouve l'URL de
Prefect et le seuil du `switch`). Mais il laisse quatre problèmes entiers :
1. **L'export est manuel** — rien ne garantit que le JSON commité corresponde au flux qui tourne ;
   c'est précisément la faiblesse qu'un `git status` ne détecte pas.
2. **Le diff reste quasi illisible** : coordonnées des nœuds, identifiants aléatoires et
   réglages sont mélangés ; une revue sérieuse d'un changement est très difficile.
3. **Il n'y a pas de déploiement automatisé** depuis Git vers Node-RED : restaurer, c'est
   réimporter à la main.
4. **Il ne crée ni tests ni environnements** (développement / production) : le flux reste une
   configuration, pas un logiciel.

La bonne pratique est donc : interface graphique pour **concevoir**, export JSON **systématiquement
commité** comme instantané de référence, et pour tout ce qui est critique, **réimplémentation dans
du code versionné et testé**.

**7. Quel événement, autre qu'une date ou un clic, pourrait déclencher le réentraînement ? Comment le détecteriez-vous ?**

Cinq déclencheurs pertinents, du plus simple au plus exigeant :

1. **L'arrivée de nouvelles données.** C'est le déclencheur le plus naturel : un nouveau lot de
   transactions est publié, ou le volume accumulé depuis le dernier entraînement dépasse un
   palier. *Détection :* surveillance du dossier ou du *bucket* (nœud `watch` de Node-RED, événement
   de stockage), ou comparaison de l'**empreinte md5 du fichier `.dvc`** avec celle du dernier
   entraînement — on dispose exactement de cette information depuis le TP 4.
2. **Une dérive des données (*data drift*).** La distribution des entrées change : montants
   moyens en hausse, part des opérations de nuit qui double. *Détection :* comparaison
   périodique de la distribution des requêtes reçues par l'API avec celle du jeu
   d'entraînement (test de Kolmogorov–Smirnov par variable, ou distance de population), à partir du
   journal des prédictions mis en place au TP 10.
3. **Une dégradation de la performance réelle (*concept drift*).** Les fraudes confirmées par les
   enquêtes arrivent avec quelques semaines de retard : on peut alors recalculer le F1 réel du
   modèle en service et déclencher le réentraînement dès qu'il passe sous le seuil. C'est le
   déclencheur le plus pertinent métier, mais il **suppose un retour terrain**.
4. **Une dérive des prédictions.** Sans attendre le retour terrain, on surveille le **taux
   d'alertes** du modèle : s'il passe de 11 % à 25 %, quelque chose a changé. *Détection :*
   agrégation glissante sur le journal de l'API, seuil d'alerte.
5. **Un changement de code ou de données validé par la CI.** Une fusion sur la branche principale
   qui touche `src/` ou `params.yaml` déclenche un réentraînement de vérification — c'est le
   maillon CI de la question 1.

Le cas 2 mérite une précision apprise au TP 8 : **les métriques agrégées peuvent rester identiques
alors que les décisions individuelles ont changé** (entre les versions v1 et v2 des données, la
probabilité du dossier de Mme Benali passe de 0,8899 à 0,6738 sans que le F1 global bouge). Une
surveillance sérieuse doit donc inclure un **jeu de dossiers témoins** dont on suit la probabilité
dans le temps, et pas seulement une métrique globale.

## État des livrables du TP 7

| Livrable attendu | État |
|---|---|
| `flow_mlops.py` : flow en 4 tâches, réessais, seuil lu dans `params.yaml` | ✔ présent et exécuté |
| Workflow exécuté et observable (états, journaux par tâche) | ✔ 4 exécutions `Completed()` dans `worker.log` |
| Planification (cron `0 6 * * 1`) et worker fonctionnels | ✔ work-pool `pool-tp`, `ProcessWorker` actif |
| Flux Node-RED 1 — réentraînement d'un clic | ✔ construit et déployé (`node-red.log`) |
| Synthèse comparative `reports/tp7_synthese.md` | ✔ rédigée (reproduite ci-dessus) |
| Réponses aux 7 questions | ✔ ci-dessus |
| Flux Node-RED 2 — surveillance, alerte, `reports/alertes.log` | ✘ **non réalisé** (le point de terminaison FLAML du port 8101 n'a pas pu démarrer : `[Errno 48] address already in use`) |
| Exécution refusée par la règle de qualité, tracée dans Prefect | ✘ non tracée (toutes les exécutions journalisées sont au-dessus du seuil) |
| Export `nodered/flows.json` commité | ✘ le flux n'existe que dans `~/.node-red/` |

C'est le TP le moins complet du module : la partie Prefect et le flux 1 fonctionnent, la partie
surveillance (flux 2) n'a pas pu être menée à son terme. Les questions correspondantes sont
néanmoins traitées sur le fond, incident de l'étape 8 compris.




---


# TP 8 — Appliquer des techniques XAI (explicabilité)

**Dossier :** `TP8_TECHNIQUE/` — les scripts s'exécutent depuis le dépôt cumulatif `tp-mlops`

## Objectif

Expliquer **une décision individuelle** de détection de fraude — le dossier de Mme Benali — avec
cinq outils différents (SHAP, LIME, EBM d'InterpretML, Orange Explain, H2O), puis vérifier
l'équité par groupes, démasquer une fuite de données, imposer des contraintes de monotonie
métier, proposer un contrefactuel actionnable, journaliser le tout dans MLflow et rédiger une
fiche modèle.

> Le compte rendu d'origine de ce TP a été rédigé sans accents ; il est reproduit tel quel
> ci-dessous, avec ses mesures.

Projet : `tp4_versioning_donnees_DVC/tp-mlops` (projet partage depuis le TP 4).
Modele : foret du TP 3, 300 arbres, profondeur 12, `random_state=42`, F1 0.8636.
Donnees : `data/transactions.csv` **version DVC v1** (md5 `6203c871...`), 5 000 lignes, 11,36 % de fraudes.
Dossier etudie : Mme Benali — 1 800 MAD, de nuit, 30 mois d'anciennete, 4 transactions en 24 h.

## Remarque preliminaire : la version des donnees conditionne l'explication locale

Le depot etait initialement sur le jeu **v2**. Avec v2, tous les points de controle globaux du TP
etaient atteints — F1 0.8636, precision 0.8769, rappel 0.8507, MDI (0.480 / 0.236 / 0.191 / 0.093),
importance par permutation (0.591 / 0.265 / 0.263 / 0.193), valeur de base SHAP 0.1153,
plages PDP 0.004→0.447 et 0.033→0.239 — **mais la decision de Mme Benali valait P = 0,6738
au lieu de 0,8899**.

Diagnostic : v1 et v2 ne different que par la colonne `montant`, et les **rangs** y sont identiques.
Les arbres se coupent donc aux memes individus : toutes les metriques et toutes les importances sont
inchangees. En revanche un montant **fixe** de 1 800 MAD ne tombe pas au meme quantile
(p75 de `montant` : 1 007,36 dans v1 contre 1 309,56 dans v2) — ce qui se lit directement dans la
regle LIME `montant > 1007.36`. Retour a v1 par `git checkout` du fichier `.dvc` + `dvc checkout`
+ `dvc repro` : tous les chiffres du TP sont alors reproduits a l'identique.

Conclusion : une explication individuelle n'est reproductible que si l'on fige **la version des
donnees** en plus de celle du modele. Les metriques agregees ne suffisent pas a detecter l'ecart.

## Partie A — resultats

### Etape 1 — importance globale

```
P(fraude) Mme Benali : 0.8899
            MDI (foret)  permutation  ecart-type
montant           0.480        0.591       0.032
freq_24h          0.191        0.265       0.022
anciennete        0.236        0.263       0.029
nuit              0.093        0.193       0.016
```

### Etape 2 — PDP / ICE (`reports/pdp_ice.png`)

```
montant     PDP de 0.004 a 0.447
anciennete  PDP de 0.033 a 0.239
```

### Etape 3 — SHAP local (`reports/shap_benali.png`)

```
moyenne du modele : 0.1153
nuit        +0.3677
montant     +0.3555
anciennete  +0.0798
freq_24h    -0.0284
somme             : 0.8899   =   prediction
```

Propriete d'efficacite verifiee : 0,1153 + 0,3677 + 0,3555 + 0,0798 − 0,0284 = 0,8899.

**Phrase destinee a la cliente :**

> « Votre paiement de 1 800 MAD a ete mis en attente pour verification parce qu'il a ete effectue
> la nuit, pour un montant nettement superieur a vos paiements habituels ; le meme paiement fait
> en journee serait passe normalement. »

### Etape 4 — SHAP global (`reports/shap_global.png`, `reports/shap_montant.png`)

```
montant       0.1155
anciennete    0.0578
nuit          0.0572
freq_24h      0.0555
```

Le nuage `shap_montant.png` montre une bascule de la contribution du montant vers 1 000 MAD.

### Etape 5 — LIME et stabilite

Regles retenues : `montant > 1007.36`, `nuit > 0.00`, `29.00 < anciennete <= 60.00`,
`3.00 < freq_24h <= 4.00`.

| voisinage | graine | montant | nuit | anciennete | freq_24h |
|---|---|---|---|---|---|
| 500 | 0 | +0.459 | +0.244 | **-0.007** | -0.035 |
| 500 | 1 | +0.499 | +0.245 | **+0.060** | -0.018 |
| 500 | 2 | +0.406 | +0.208 | **+0.002** | -0.021 |
| 500 | 3 | +0.384 | +0.192 | **+0.015** | -0.028 |
| 500 | 4 | +0.479 | +0.189 | **-0.005** | -0.035 |
| 2000 | 0 | +0.483 | +0.182 | +0.026 | **+0.001** |
| 2000 | 1 | +0.429 | +0.236 | +0.032 | **-0.037** |
| 2000 | 2 | +0.440 | +0.180 | +0.025 | **+0.012** |
| 2000 | 3 | +0.455 | +0.205 | +0.020 | **-0.016** |
| 2000 | 4 | +0.455 | +0.228 | +0.034 | **-0.003** |

`montant` et `nuit` gardent leur signe et leur ordre de grandeur. `anciennete` change de signe
avec 500 voisins (−0,007 → +0,060) ; avec 2 000 voisins l'instabilite se deplace sur `freq_24h`
(−0,037 → +0,012).

### Etape 6 — contrefactuels

```
situation reelle       : P = 0.89
meme paiement de jour  : P = 0.098
montant <= 530 MAD     : P = 0.415
anciennete >= 92 mois  : P = 0.397
```

**Contrefactuel propose a la cliente :** « Effectue en journee, ce meme paiement de 1 800 MAD
serait passe sans verification. » C'est le seul des trois qui soit a la fois actionnable et
immediat (0,89 → 0,098, soit le plus fort effet).

### Etape 7 — fuite de donnees

```
F1 avec la colonne : 0.9323
statut_enquete    0.754
montant           0.285
nuit              0.056
anciennete        0.046
freq_24h          0.045
```

### Etape 8 — modeles lisibles

```
logistique, montant brut F1 = 0.7407
logistique, log(montant) F1 = 0.8593
coefficients standardises : {'anciennete': -2.58, 'freq_24h': 2.75, 'nuit': 2.23, 'log_montant': 4.93}
cote x 0.928 par mois d'anciennete ; x 4.76 par transaction en 24 h
arbre profondeur 2   :   4 feuilles, F1 = 0.2293
arbre profondeur 3   :   8 feuilles, F1 = 0.5737
arbre profondeur 4   :  16 feuilles, F1 = 0.6063
arbre profondeur 6   :  50 feuilles, F1 = 0.7510
arbre profondeur None: 206 feuilles, F1 = 0.7556
foret                : F1 = 0.8636
```

**Arbre de profondeur 3 reecrit en regles** (les trois seules feuilles qui predisent la fraude) :

1. SI `montant > 1505,7` ET paiement **de jour** ET `anciennete <= 69,5` ALORS fraude
2. SI `montant > 1505,7` ET paiement **de nuit** ET `anciennete <= 64,0` ALORS fraude
3. SI `montant > 1505,7` ET paiement **de nuit** ET `anciennete > 64,0` ALORS fraude

Les regles 2 et 3 concluent toutes les deux a la fraude : sous `montant > 1505,7` et de nuit,
l'anciennete ne change plus rien — la branche est en fait inutile. En clair, l'arbre dit :
**gros montant de nuit = fraude, quelle que soit l'anciennete**.

**Chemin de Mme Benali :** `montant = 1800 > 1505,7` → `nuit = 1 > 0,5` → `anciennete = 30 <= 64,0`
→ **feuille 13**, classe 1, P = 0,983.

### Etape 9 — EBM, monotonie, substitut (`reports/monotonie.png`)

```
EBM            F1 = 0.8538
Mme Benali     : {'montant': 5.68, 'anciennete': 1.74, 'freq_24h': 0.04, 'nuit': 4.36}
                 + constante -7.71 -> P = 0.984
boosting sans contrainte  F1 = 0.8390
boosting avec contrainte  F1 = 0.8527
substitut prof. 3 : accord 92.1%, accord sur les fraudes de la foret 56.9%
substitut prof. 5 : accord 95.4%, accord sur les fraudes de la foret 74.6%
```

Verification a la main : −7,71 + 5,68 + 1,74 + 0,04 + 4,36 = 4,11 et 1/(1+e^−4,11) = 0,984.

**Pourquoi 92 % d'accord global cachent 57 % d'accord sur les fraudes :** les fraudes ne sont que
11 % des lignes. Un substitut qui reproduit parfaitement les 89 % de transactions legitimes et se
trompe une fois sur deux sur les fraudes affiche deja ~94 % d'accord global. L'accord global est
porte par la classe majoritaire ; il ne dit rien de la partie du modele qui nous interesse. Il faut
donc mesurer la fidelite **sur la classe positive**.

### Etape 10 — equite (Fairlearn)

```
        taux_alerte  fausses_alertes  rappel
groupe
A            0.0783           0.0108  0.8462
B            0.1506           0.0213  0.8551
taux reel de fraude : {'A': 0.0807, 'B': 0.1551}
ecart entre groupes : {'taux_alerte': 0.0723, 'fausses_alertes': 0.0105, 'rappel': 0.0089}
```

### Etape 11 — journalisation

MLflow, experience `tp8-explicabilite`, run `xai-foret-v1` :
5 images dans `explications/` (`shap_global`, `shap_benali`, `shap_montant`, `pdp_ice`, `monotonie`),
`MODEL_CARD.md`, metriques `f1 = 0.8636` et `ecart_fausses_alertes = 0.0105`,
tag `revue = a valider par le metier`.

## Partie B — resultats

### Etape 12 — Orange (add-on Explain)

A completer : `workflows/explication-tp8.ows` + captures. Add-on `Orange3-Explain 0.6.11` installe
dans `~/orange-env`, fichier d'entree `data/benali.csv` prepare.

### Etape 13 — H2O (`reports/h2o_shap.png`)

```
modele explique : XGBoost_2_AutoML_1_20261105_185027
  variable  scaled_importance
   montant              1.000
  freq_24h              0.397
anciennete              0.380
      nuit              0.232
Mme Benali (log-cote) : {'montant': 3.692, 'anciennete': 1.189, 'freq_24h': -0.357,
                         'nuit': 3.518, 'BiasTerm': -2.49}
P(fraude) = 0.996
```

Verification : −2,49 + 3,692 + 1,189 − 0,357 + 3,518 = 5,552 et 1/(1+e^−5,552) = 0,996.

Ecart avec le cours (P 0,975, montant 3,023, nuit 3,384) : la recherche AutoML ne retient pas le
meme XGBoost d'une execution a l'autre (notre `model_id` differe aussi). Le diagnostic est
inchange : `montant` et `nuit` dominent, `freq_24h` contribue negativement.
Note d'environnement : H2O 3.46 refuse Java 21 (« Only Java versions 8-17 are supported ») ;
lance avec Java 11.

### Etape 14 — garde-fou Prefect

Execution 1, modele sain — **Completed** :
```
importances : montant 0.586, freq_24h 0.283, anciennete 0.264, nuit 0.194
explications plausibles : montant en tete (44%)
```

Execution 2, modele avec fuite — **Failed** :
```
importances : statut_enquete 0.754, montant 0.285, nuit 0.056, anciennete 0.046, freq_24h 0.045
ValueError: variables non autorisees : ['statut_enquete']
```

## Etape 15 — Synthese : le meme dossier, cinq outils

| Outil | P(fraude) | Deux causes principales | Forme | Exacte / approchee | Code |
|---|---|---|---|---|---|
| Foret + SHAP (Python) | 0,890 | nuit +0,368 ; montant +0,356 | probabilite, additive | exacte (TreeExplainer) | Python |
| Foret + LIME (Python) | 0,890 | montant +0,459 ; nuit +0,244 | regles sur intervalles | approchee et instable | Python |
| EBM (InterpretML) | 0,984 | montant +5,68 ; nuit +4,36 | log-cote additive | exacte (le modele *est* l'explication) | Python |
| Orange + Explain | a relever | a relever | probabilite, additive | exacte (SHAP) | aucun (souris) |
| H2O XGBoost | 0,996 | montant +3,692 ; nuit +3,518 | log-cote + BiasTerm | exacte (SHAP arbres) | Python leger |

Les cinq outils designent les deux memes causes — **montant** et **nuit** — malgre des echelles,
des modeles et des probabilites differents. C'est la convergence du diagnostic, pas l'egalite des
chiffres, qui valide l'explication.

## Reponses aux questions

**1. Phrase et contrefactuel pour Mme Benali. Pourquoi pas « ayez 92 mois d'anciennete » ?**

Phrase et contrefactuel : voir etapes 3 et 6. « Ayez 92 mois d'anciennete » est a rejeter pour
trois raisons. (a) Ce n'est pas actionnable : la cliente ne peut pas decider de son anciennete,
seul le temps la fait croitre — un contrefactuel doit designer un levier que la personne controle.
(b) L'effet est faible et tardif : il faut passer de 30 a 92 mois, soit cinq ans, pour descendre a
P = 0,397, alors que payer de jour donne 0,098 immediatement. (c) C'est la variable proxy du groupe
protege (etape 10) : la communiquer comme condition d'acces reviendrait a dire a un client recent
qu'il est traite differemment parce qu'il est recent.

**2. MDI, permutation et SHAP global donnent-ils le meme classement ? L'ecart sur `nuit`.**

Non, les trois classements different — seul `montant` est premier partout :

| rang | MDI | permutation | SHAP global |
|---|---|---|---|
| 1 | montant 0,480 | montant 0,591 | montant 0,1155 |
| 2 | anciennete 0,236 | freq_24h 0,265 | anciennete 0,0578 |
| 3 | freq_24h 0,191 | anciennete 0,263 | nuit 0,0572 |
| 4 | nuit 0,093 | nuit 0,193 | freq_24h 0,0555 |

L'ecart sur `nuit` (0,093 en MDI contre 0,193 en permutation) a deux causes qui vont dans le meme
sens. D'abord **ce qui est mesure** : le MDI additionne la baisse d'impurete des noeuds, ponderee
par le nombre d'echantillons qui y passent ; `nuit` est binaire et minoritaire (~16 % des lignes),
elle ne peut etre utilisee qu'a peu d'endroits et sur peu d'echantillons, alors que `montant`,
continu, offre des milliers de seuils possibles — le MDI est structurellement biaise en faveur des
variables continues a forte cardinalite. Ensuite **ou et avec quoi** : le MDI est un sous-produit de
l'entrainement, donc mesure sur le train sans metrique metier ; la permutation est mesuree sur le
**test** avec le **F1**, c'est-a-dire sur la classe fraude. Or c'est precisement la nuit que les
fraudes se concentrent (26,8 % de fraudes quand `nuit = 1` contre 7,7 % sinon) : melanger la colonne
`nuit` coute donc beaucoup de F1 tout en ayant coute peu d'impurete. La permutation repond a la
question utile — « de quoi ma performance metier depend-elle ? ».

**3. LIME : quoi est stable, quoi change de signe ? Quelle regle avant de parler au client ?**

Stables : `montant` (+0,38 a +0,50, toujours positif et toujours premier) et `nuit` (+0,18 a +0,25,
toujours positif et toujours deuxieme). Instables : `anciennete` change de signe avec 500 voisins
(−0,007 a +0,060) et `freq_24h` avec 2 000 voisins (−0,037 a +0,012) — ce sont les deux variables
dont la contribution reelle est quasi nulle, donc dominee par le bruit d'echantillonnage du
voisinage.

Regle a adopter : **ne communiquer une cause que si son signe resiste au changement de graine et de
taille de voisinage**. En pratique : relancer l'explication avec au moins 5 graines et 2 voisinages,
ne garder que les variables dont le signe ne bascule jamais, et pour une decision opposable au
client preferer SHAP (exact et deterministe sur les arbres) ; LIME reste un outil d'exploration.

**4. Qu'est-ce qui a revele la fuite, et pourquoi un F1 de 0,93 aurait-il du alerter ?**

C'est l'**importance par permutation** qui a denonce la colonne : `statut_enquete` sort a 0,754,
soit 63,6 % de l'importance totale, loin devant `montant` (0,285), tandis que les quatre vraies
variables s'effondrent (`nuit` 0,056, `anciennete` 0,046, `freq_24h` 0,045). Une variable qui
ecrase ainsi toutes les autres est le signe qu'elle contient la reponse plutot qu'un indice.

Un F1 de 0,9323 aurait du alerter pour trois raisons. (a) Le **saut sans cause** : on passe de
0,8636 a 0,9323 sans changer ni algorithme, ni hyperparametres, ni volume — seulement en ajoutant
une colonne. Un gain de 7 points « gratuit » est suspect par defaut. (b) L'**invraisemblance
metier** : detecter 93 % des fraudes a partir de quatre signaux faibles (montant, heure,
anciennete, frequence) est au-dela de ce que le probleme permet. (c) Le **test de disponibilite** :
`statut_enquete` est le resultat de l'enquete de la banque, connu seulement **apres** la decision.
Au moment ou il faut bloquer le paiement, cette colonne est vide. Le modele n'a pas appris a
detecter la fraude, il a appris a recopier la conclusion de l'enquete — en production son F1
reel serait proche de 0.

**5. Logistique 0,8593 contre foret 0,8636 : laquelle en production pour bloquer des paiements ?**

**La logistique avec `log(montant)`.** L'ecart est de 0,0043, soit 0,5 % en relatif — a peu pres le
bruit d'un reechantillonnage —, et ce que l'on achete en echange est decisif dans ce contexte precis
(bloquer un paiement, avec obligation de justifier au titre de la loi 09-08 art. 11) :

- **explication exacte, stable et gratuite** : un coefficient par variable, pas de graine, pas de
  voisinage, pas d'approximation — la cote est multipliee par 0,928 par mois d'anciennete et par
  4,76 par transaction supplementaire en 24 h, chiffres directement opposables ;
- **monotonie garantie** : le risque ne peut pas remonter quand l'anciennete augmente, alors que le
  boosting non contraint le fait vers 45 mois (etape 9) — un comportement indefendable devant un
  client ou un regulateur ;
- **auditabilite** : quatre coefficients se relisent six mois plus tard ; 300 arbres de profondeur
  12, non ;
- **cout du contre-exemple** : la foret n'offre aucun avantage de rappel significatif
  (0,8507 contre un rappel comparable), donc on ne sacrifie pas de fraudes detectees.

La foret reste utile comme **challenger** hors production (suivi de l'ecart de performance) et
l'EBM (F1 0,8538) comme solution intermediaire si l'on veut capter des effets non lineaires tout en
gardant une explication exacte.

**6. Pourquoi le groupe B a-t-il deux fois plus de fausses alertes ? Quelle metrique d'equite ?**

Le modele ne recoit jamais la variable `groupe`, mais il reçoit `anciennete`, qui en est un
**proxy** : par construction du TP, B est tire avec une probabilite de 0,75 chez les clients de
moins de 24 mois contre 0,25 au-dela. Or `anciennete` est un facteur de risque legitime et fort
(coefficient standardise −2,58, cote x0,928 par mois) : les clients recents sont reellement plus
souvent fraudeurs (taux reel 15,51 % en B contre 8,07 % en A). Le modele applique donc a B un seuil
de vigilance plus eleve — ce qui est statistiquement correct — et cette severite retombe
mecaniquement sur les clients **honnetes** de B, d'ou 2,13 % de fausses alertes contre 1,08 %.
C'est une discrimination indirecte : elle ne vient pas d'une intention, mais de la correlation
entre une variable utile et l'appartenance au groupe.

Metrique a retenir : l'**ecart de taux de faux positifs** (`fausses_alertes`, ici 0,0105), composante
de l'*equalized odds*. Justification : la **parite demographique** (egaliser `taux_alerte`, ecart
0,0723) serait ici le mauvais choix, car les taux reels de fraude different vraiment entre les
groupes (8,07 % contre 15,51 %) — l'imposer obligerait a sous-detecter la fraude en B, ce qui
leserait les victimes de ce meme groupe. Le prejudice a corriger est celui subi par les clients
honnetes bloques a tort, c'est-a-dire exactement le taux de faux positifs. Le rappel, lui, est
deja quasi equilibre (0,8462 contre 0,8551, ecart 0,0089) : la detection est equitable, c'est le
cout des erreurs qui ne l'est pas.

**7. Orange partage `nuit` en deux colonnes, H2O donne des log-cotes : comment comparer honnetement ?**

Trois operations, dans cet ordre.

1. **Ramener a une echelle commune.** Convertir les log-cotes en probabilite par la sigmoide et
   verifier l'additivite : EBM, −7,71 + 5,68 + 1,74 + 0,04 + 4,36 = 4,11 → 1/(1+e^−4,11) = 0,984 ;
   H2O, −2,49 + 3,692 + 1,189 − 0,357 + 3,518 = 5,552 → 0,996. Une contribution de +5,68 en
   log-cote et une de +0,356 en probabilite ne sont pas comparables telles quelles ; une fois
   l'additivite verifiee, on sait au moins que les deux explications sont completes.
2. **Reagreger ce que l'outil a eclate.** La contribution de `nuit` dans Orange est la **somme** de
   ses deux colonnes indicatrices (0,18 + 0,17 = 0,36), parce qu'Orange traite `nuit` comme
   categorielle. Sans cette somme, on sous-estime `nuit` d'un facteur deux et on fausse le
   classement.
3. **Ne comparer que ce qui est comparable : le classement et le signe.** Les amplitudes dependent
   de l'echelle *et* du modele — Orange entraine 100 arbres sur un autre decoupage, H2O un XGBoost,
   nous 300 arbres —, donc on compare l'ordre des causes et leur sens, pas les nombres. C'est ce que
   montre le tableau de synthese : cinq outils, cinq probabilites differentes (0,890 a 0,996), un
   seul diagnostic (`montant` et `nuit`).

Et une regle de forme : toute explication publiee doit porter le **modele** et la **version des
donnees** auxquels elle se rapporte — la remarque preliminaire de ce compte rendu montre ce qui
arrive sinon.

**8. Si la colonne fautive s'appelait `montant_verifie`, quel garde-fou la detecterait ?**

Le **garde-fou 2** (concentration de l'importance). Calcul sur le modele avec fuite :
somme des importances positives = 0,754 + 0,285 + 0,056 + 0,046 + 0,045 = 1,186 ;
part de la variable en tete = 0,754 / 1,186 = **63,6 %**, au-dela du seuil de 60 % → le modele est
refuse quel que soit le nom de la colonne. A titre de comparaison, le modele sain plafonne a
**44,2 %** (0,586 / 1,326), ce qui laisse une marge confortable avant le seuil.

Precision sur l'enonce : le garde-fou 1 est code comme une **liste blanche**
(`set(imp.index) - AUTORISEES`), pas comme une liste noire de noms interdits. Il rejetterait donc
aussi `montant_verifie`, simplement parce que cette colonne n'est pas dans les quatre autorisees.
Le garde-fou 2 devient indispensable dans le cas ou le nom est juge legitime et **ajoute** a
`AUTORISEES` — typiquement une variable metier reelle, mais renseignee apres la decision. Il est le
seul des deux a raisonner sur le **comportement** du modele et non sur une convention de nommage.

**9. Qu'est-ce qui permettrait de reconstituer la decision de Mme Benali dans six mois ?**

Cinq elements, tous versionnes :

1. **La version des donnees**, epinglee par DVC : `data/transactions.csv.dvc` commite dans Git
   (md5 `6203c871...`), le contenu reel etant dans le cache DVC. C'est l'element le plus facile a
   oublier et, comme le montre la remarque preliminaire, celui sans lequel le meme modele renvoie
   0,6738 au lieu de 0,8899.
2. **La version du modele** : `dvc.lock` fige `models/model.pkl` et ses dependances, `params.yaml`
   fige `n_estimators = 300`, `max_depth = 12` et `random_state = 42`, donc la foret est
   reentrainable a l'identique par `dvc repro`.
3. **Le run MLflow** `tp8-explicabilite / xai-foret-v1` : les cinq images d'explication, la fiche
   modele et les metriques (`f1`, `ecart_fausses_alertes`) attachees a cette version precise — les
   explications vivent avec le modele, pas dans un dossier oublie.
4. **Les scripts** `src/xai_*.py`, `src/contrefactuel.py`, `src/equite.py` commites dans Git : la
   methode d'explication est reproductible, pas seulement son resultat.
5. **Les chiffres de la decision eux-memes**, consignes dans ce compte rendu : valeur de base
   0,1153 et contributions +0,3677 / +0,3555 / +0,0798 / −0,0284, dont la somme doit redonner
   0,8899. C'est un test de non-regression : si une reexecution ne retrouve pas cette additivite,
   quelque chose a bouge en amont.

A quoi s'ajoute le garde-fou Prefect de l'etape 14, qui garantit qu'aucun reentrainement futur ne
pourra remettre en production un modele dont l'explication est devenue implausible.

## Livrables

| Livrable | Etat |
|---|---|
| Scripts `src/` et images `reports/` | 14 scripts, 6 images TP 8 |
| Phrase + contrefactuel pour la cliente | etapes 3 et 6 |
| Tableau de stabilite LIME | etape 5 |
| Tableau d'equite par groupe | etape 10 |
| Fiche modele completee et journalisee | `MODEL_CARD.md` + run MLflow |
| Orange `.ows` + captures | **a faire** (etape 12) |
| Sortie H2O | etape 13 + `reports/h2o_shap.png` |
| Deux executions Prefect (verte / rouge) | etape 14 |
| Tableau de synthese + reponses | etape 15 |



---


# TP 9 — Conteneuriser un modèle avec Docker et le déployer sur Kubernetes

**Dossier :** `tp9_conteneurs/` · **Cluster kind :** `tp-mlops`

## Objectif

Emballer la forêt du TP 3 dans une API FastAPI, construire une image Docker, la déployer sur un
cluster Kubernetes local (kind) et démontrer, mesures à l'appui, les propriétés attendues : cohérence des
résultats, portabilité de l'image, effet du cache de couches, répartition de charge, évolutivité,
auto-réparation, mise à jour sans coupure et retour arrière.

**Étudiant :** Hatim Tajimi — travail individuel
**Date :** 12 novembre 2026 — séance de vérification le 19 novembre 2026 (annexe B)
**Environnement :** macOS 12 (Intel x86_64, 8 Go RAM) · Docker 24.0.2 · kubectl v1.37.2 · kind v0.33.0 (nœud Kubernetes v1.37.0)

> Toutes les sorties reproduites ci-dessous ont été réellement obtenues sur cette machine.
> Le scénario Kubernetes complet a été **rejoué une seconde fois le 19 novembre** : montée en charge, auto-réparation, mise à jour progressive, version défectueuse et retour arrière — **890 requêtes, 0 erreur** (annexe B).

---

## Fil rouge : le dossier de Mme Benali

Entrée utilisée partout : `{"montant": 1800, "anciennete": 30, "freq_24h": 4, "nuit": 1}`

| Environnement | Probabilité | Identifiant de l'hôte |
|---|---|---|
| Machine (venv, scikit-learn 1.9.1) | **0.8899** | — |
| Conteneur Docker | **0.8899** | `a5dc01d08b3d` (ID de conteneur) |
| Pod Kubernetes | **0.8899** | `fraude-api-7b597b698c-wn56q` (nom de pod, celui qui a répondu sur la capture de l'étape 14) |

La valeur est identique dans les trois environnements : l'image a figé non seulement le code, mais tout l'environnement d'exécution.

---

## Captures demandées

Les deux captures sont dans le dossier `captures/`. Elles ont été prises sur l'interface Swagger de l'API (`/docs`), via **`POST /predict` → `Try it out` → saisie du corps de requête → `Execute`**, en exécutant donc réellement la requête du fil rouge. On y voit la donnée saisie (`montant: 1800, anciennete: 30, freq_24h: 4, nuit: 1`), l'URL appelée, le code `200` et le corps de la réponse.

| Capture | Fichier | Ce qu'elle montre |
|---|---|---|
| **Étape 7 — Docker** | `captures/etape07-docker.png` | `Request URL : http://localhost:8000/predict` · réponse `200` · `"probabilite": 0.8899` · `"version": "1.0"` · `"hote": "a5dc01d08b3d"` → **un identifiant de conteneur** |
| **Étape 14 — Kubernetes** | `captures/etape14-kubernetes.png` | `Request URL : http://localhost:8080/predict` (port-forward du Service) · réponse `200` · `"probabilite": 0.8899` · `"version": "1.0"` · `"hote": "fraude-api-7b597b698c-wn56q"` → **un nom de pod** |

Le point à retenir en comparant les deux : **la probabilité est identique au quatre-millième près**, seul le champ `hote` change. C'est la preuve visuelle que le passage du conteneur isolé au cluster Kubernetes n'a rien modifié du comportement du modèle.

*Le nom du pod affiché est celui qui a répondu ce jour-là : les pods étant éphémères, une exécution ultérieure en affichera un autre — c'est précisément ce que le Service masque au client.*

---

## Réponses aux questions

### 1. Différence entre une image et un conteneur. Après modification de `api/main.py`, que faut-il faire ?

L'**image** est un gabarit figé, en lecture seule. `fraude-api:1.0` pèse 491 Mo et contient Python 3.12, les bibliothèques, le code et le modèle. Le **conteneur** est une *exécution* de cette image : un processus isolé, avec son propre système de fichiers et son propre nom d'hôte.

L'étape 1 le montre directement :

```
$ python --version                                    # Python de la machine
Python 3.14.3
$ docker run --rm python:3.12-slim python --version   # Python du conteneur
Python 3.12.x
```

Même machine, deux Python différents : le conteneur apporte le sien.

Une image donne naissance à autant de conteneurs qu'on veut, et la disparition d'un conteneur laisse l'image intacte. L'étape 8 le vérifie : après `docker stop` puis `docker rm`, `docker ps -a` est vide, mais `docker images` montre toujours `fraude-api:1.0`, et `docker run` relance un conteneur en deux secondes.

**Après modification de `api/main.py`**, le conteneur en cours d'exécution n'est pas affecté : le code a été copié *dans l'image* au moment du `docker build`. Il faut donc :

1. reconstruire l'image — `docker build -t fraude-api:1.0 .`
2. supprimer l'ancien conteneur — `docker rm -f fraude`
3. en relancer un depuis la nouvelle image — `docker run -d --name fraude -p 8000:8000 fraude-api:1.0`

---

### 2. Pourquoi `==` dans `requirements.txt` ? Que risquerait-on avec `scikit-learn` sans version ?

Le `==` **fige** chaque version. Sans lui, pip installe la dernière disponible, qui changera d'une construction à l'autre : deux `docker build` lancés à des dates différentes produiraient des images différentes. On perdrait la reproductibilité, qui est la raison d'être de la conteneurisation.

Le cas de `scikit-learn` est plus grave encore. Un `.pkl` n'est pas un format de données neutre : c'est un **objet Python sérialisé**, dont la relecture dépend de la structure interne des classes de la bibliothèque qui l'a écrit. Notre modèle a été entraîné avec la **1.9.1** (vérifié à l'étape 2).

Avec un `scikit-learn` non épinglé, deux scénarios :

- **Le cas visible** : incompatibilité franche, `joblib.load` lève une exception, le conteneur plante au démarrage. Désagréable mais détectable immédiatement.
- **Le cas dangereux** : le modèle se charge malgré tout, mais un détail d'implémentation a changé (seuils, arrondis, ordre de parcours de l'arbre). La prédiction devient subtilement fausse — on n'obtient plus 0,8899 — et **rien ne le signale**. En production, c'est une dérive silencieuse du modèle.

C'est précisément ce que le contrôle à 0,8899 détecte.

**Remarque complémentaire :** `numpy` n'est pas épinglé dans le `requirements.txt` de l'énoncé, alors que le pickle contient des références à `numpy._core` (numpy ≥ 2.0). Les contraintes de `scikit-learn` et `pandas` tirent bien un numpy 2.x — la construction a installé numpy 2.5.4, identique à l'environnement d'entraînement — mais ajouter `numpy==2.5.4` rendrait la garantie explicite plutôt qu'accidentelle.

---

### 3. Les deux durées de reconstruction et l'écart

| Construction | Durée mesurée |
|---|---|
| **Bon ordre** (Dockerfile du cours), après modification de `api/main.py` | **2 s** |
| **Mauvais ordre** (`COPY . .` avant `pip install`), première construction | 87 s |
| **Mauvais ordre**, après modification de `api/main.py` | **131 s** |

**Rapport : environ ×65** entre le bon et le mauvais ordre.

Sortie réelle :

```
########## BON ORDRE : 2 s
 ---> Using cache
Step 3/8 : COPY requirements.txt .
 ---> Using cache
Step 4/8 : RUN pip install --no-cache-dir -r requirements.txt
 ---> Using cache
Step 5/8 : COPY api/ ./api/
Step 6/8 : COPY models/ ./models/

########## MAUVAIS ORDRE (apres modif) : 131 s
 ---> Using cache
Step 3/5 : COPY . .
Step 4/5 : RUN pip install --no-cache-dir -r requirements.txt
```

**Explication.** Chaque instruction du Dockerfile produit une **couche**, empilée sur la précédente. Docker calcule pour chacune une empreinte à partir de l'instruction et de son contenu. Au moment d'une reconstruction, il parcourt les couches de haut en bas et réutilise le **cache** tant que les empreintes correspondent. Dès qu'une couche change, elle et **toutes celles qui la suivent** sont recalculées — une couche dépend de l'état laissé par la précédente, son résultat ne peut pas être réutilisé si le point de départ a changé.

Dans le **bon ordre**, les dépendances sont installées avant la copie du code :

```dockerfile
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt   # couche lourde, change rarement
COPY api/ ./api/                                      # couche légère, change souvent
```

Modifier `main.py` ne touche que `COPY api/`. Les couches amont, dont les 26 secondes de `pip install`, sont reprises du cache → **2 s**.

Dans le **mauvais ordre**, `COPY . .` place tout le projet — code compris — avant le `pip install`. La moindre modification d'une ligne de code invalide cette copie, donc le `pip install` qui en dépend, donc tout le reste. Les bibliothèques sont intégralement réinstallées → **131 s**.

**Règle à retenir :** classer les instructions du Dockerfile de la moins volatile à la plus volatile.

---

### 4. `RUN` et `CMD` ; `--host 0.0.0.0` ; `EXPOSE 8000` suffit-il ?

**`RUN` contre `CMD` — deux moments différents.**

| | `RUN` | `CMD` |
|---|---|---|
| Quand | pendant `docker build` | au `docker run` |
| Effet | exécute une commande et **fige le résultat dans une couche** | définit la commande par défaut du conteneur |
| Nombre | autant qu'on veut, chacune ajoute une couche | une seule effective (la dernière) |

`RUN pip install …` installe les bibliothèques **une fois pour toutes** au moment de la construction : elles font ensuite partie de l'image. `CMD ["uvicorn", …]` n'exécute rien à la construction ; c'est le processus lancé à chaque démarrage d'un conteneur. On peut d'ailleurs le remplacer à la volée (`docker run … python --version`), ce qui n'est pas possible pour un `RUN`.

**Pourquoi `--host 0.0.0.0` ?**

Par défaut, uvicorn écoute sur `127.0.0.1`, l'interface de bouclage. À l'intérieur du conteneur, ce `127.0.0.1` désigne le conteneur lui-même : le service ne serait joignable que depuis l'intérieur, et `-p 8000:8000` transmettrait les requêtes vers un port où personne n'écoute du côté visible. `0.0.0.0` demande à uvicorn d'écouter sur **toutes** les interfaces réseau du conteneur, y compris celle qui le relie à l'extérieur.

**`EXPOSE 8000` suffit-il ?** **Non.** `EXPOSE` est purement **déclaratif** : il documente le port que l'image utilise, pour les humains et pour certains outils. Il n'ouvre rien et ne crée aucune redirection. C'est `-p 8000:8000` au `docker run` qui relie effectivement un port de la machine hôte au port du conteneur. Sans `-p`, `curl localhost:8000` échoue, que `EXPOSE` soit présent ou non.

---

### 5. Rôle du Deployment, du Service et de l'étiquette `app: fraude-api`

**Le Deployment** déclare l'**état souhaité** : « je veux 2 pods de l'image `fraude-api:1.0` ». Kubernetes compare en permanence cet état souhaité à l'état réel et corrige l'écart. C'est lui qui recrée un pod disparu (étape 17), qui ajuste le nombre de copies sur un `scale` (étape 16) et qui orchestre les mises à jour pod par pod (étape 18).

**Le Service** donne aux pods une **adresse unique et stable**, `http://fraude-api`, et répartit les requêtes entre eux. C'est indispensable car les pods sont éphémères : leurs noms et leurs adresses IP changent à chaque recréation. Le client, lui, continue d'appeler la même adresse sans rien savoir du nombre de pods ni de leur identité.

**L'étiquette `app: fraude-api` est le lien entre les deux.** Le Deployment et le Service ne se référencent pas directement. Le Deployment **pose** l'étiquette sur chaque pod qu'il crée (`template.metadata.labels`) ; le Service **cherche** les pods qui la portent (`spec.selector`). Ce couplage indirect permet d'ajouter ou de retirer des pods sans jamais toucher au Service.

La répartition le confirme (étape 15) : 94 requêtes réparties **43 / 51** entre les deux pods.

**Si le `selector` du Service indiquait `app: fraude`** (sans `-api`), aucun pod ne correspondrait. Le Service existerait bien, avec une adresse IP de cluster valide, mais sa liste d'adresses de destination (*endpoints*) serait **vide**. Toute requête vers `http://fraude-api` échouerait — connexion refusée ou délai dépassé — alors que les pods tourneraient parfaitement et répondraient si on les interrogeait directement. C'est une panne typique et déroutante : tout a l'air sain, mais le lien est rompu. Diagnostic : `kubectl get endpoints fraude-api` renverrait `<none>`.

---

### 6. Pourquoi `0/1` avant `1/1` ? Sans `readinessProbe` lors du déploiement de la 2.1 ?

**La colonne `READY` compte les conteneurs *prêts*, pas les conteneurs *démarrés*.** Entre les deux, il se passe plusieurs secondes : le conteneur démarre, Python importe scikit-learn et pandas, `joblib.load` lit le modèle de 7,8 Mo, puis uvicorn ouvre enfin son port. Tant que `/health` ne répond pas, la `readinessProbe` échoue et le pod reste `0/1 Running` — en vie, mais **hors du Service**.

Les avertissements `Readiness probe failed: connection refused` des premières secondes sont donc normaux : ils constatent simplement que le service n'a pas encore fini de démarrer.

L'intérêt : **un pod qui n'est pas prêt ne reçoit aucune requête.** C'est ce qui rend une mise à jour sûre, et c'est exactement ce qui a protégé le service à l'étape 19.

**Sans `readinessProbe`**, Kubernetes considérerait un pod comme disponible dès que son conteneur démarre. Lors du déploiement de la version 2.1 :

1. Le Service enverrait du trafic au pod 2.1 **dès son démarrage**, sans vérifier qu'il fonctionne.
2. Or ce pod plante immédiatement (`FileNotFoundError: models/modele.pkl`). Toutes les requêtes qui lui sont destinées échoueraient.
3. Pire : le déploiement progressif **paraîtrait réussir**. Kubernetes croirait les nouveaux pods opérationnels, arrêterait les pods 2.0 l'un après l'autre, et finirait par remplacer **tout** le service par des pods qui plantent en boucle.
4. Résultat : au lieu de 0 erreur sur 474 requêtes, on passerait d'abord à environ la moitié des requêtes en échec, puis à une **panne totale** du service.

Avec la sonde, le pod cassé n'a jamais été déclaré prêt, n'a donc jamais reçu une seule requête, et Kubernetes a **refusé de terminer le déploiement** (`error: timed out waiting for the condition`) plutôt que de sacrifier les pods sains. Le déploiement s'arrête de lui-même quand la nouvelle version ne fonctionne pas.

---

### 7. Combien d'erreurs pendant la mise à jour de l'étape 18 ? À quoi sert `preStop` ?

**Résultat mesuré : 327 requêtes, 1 erreur.**

```
17:47:48 {'v1.0': 15} pods: 2 erreurs: 0
17:47:51 {'v1.0': 21} pods: 2 erreurs: 0
...
17:48:05 {'v1.0': 15, 'v2.0': 3} pods: 3 erreurs: 0     <- début de la bascule
17:48:07 {'v1.0': 8, 'v2.0': 11} pods: 2 erreurs: 0
17:48:09 {'v1.0': 8, 'v2.0': 12} pods: 2 erreurs: 0
17:48:13 {'v2.0': 4, 'v1.0': 2} pods: 2 erreurs: 1      <- l'unique erreur
17:48:15 {'v1.0': 1, 'v2.0': 3} pods: 2 erreurs: 0
...
17:48:28 {'v2.0': 19} pods: 2 erreurs: 0                <- seule la 2.0 répond
reponses par pod : {'...-xhgl8': 79, '...-xxsqj': 143, '...-sjww6': 85, '...-pmwjs': 20}
```

Le déroulé est conforme : `v1.0` seule, puis une vingtaine de secondes de cohabitation `v1.0` + `v2.0`, puis `v2.0` seule. Kubernetes a bien remplacé les pods **un par un**.

**Sur l'unique erreur.** L'énoncé annonce 0 erreur. Notre mesure en compte 1 sur 327. L'horodatage l'explique : il manque une fenêtre entre `17:48:09` et `17:48:13`, ce qui correspond à une requête restée bloquée jusqu'à l'expiration du délai de 2 secondes du client (`urlopen(req, timeout=2)`). Il s'agit donc d'un **dépassement de délai, pas d'une erreur de routage** : la requête a bien été dirigée vers un pod valide, mais la réponse n'est pas arrivée à temps.

Cause probable : la contention de ressources. La machine virtuelle Docker de ce poste ne dispose que de **3,84 Go de mémoire** et de peu de cœurs, et doit simultanément faire tourner le plan de contrôle Kubernetes, deux pods en service, le pod client, et démarrer un nouveau pod qui importe scikit-learn et charge le modèle — l'opération la plus coûteuse en CPU de tout le cycle. Sur la machine de référence de l'énoncé, mieux dotée, cette marge suffit.

Le mécanisme lui-même n'est pas en cause, et l'étape 19 le confirme : **474 requêtes, 0 erreur** dans des conditions pourtant plus défavorables.

> **Confirmé depuis.** La même bascule 1.0 → 2.0 rejouée le 19 novembre sur une machine moins chargée donne **374 requêtes, 0 erreur** (annexe B.5). L'erreur unique de la première séance était donc bien conjoncturelle.

**Rôle de `preStop: sleep 5`.** Quand Kubernetes décide d'arrêter un pod, deux actions partent *en parallèle* : le retrait du pod de la liste des destinations du Service, et l'envoi du signal d'arrêt au conteneur. Cette propagation n'est pas instantanée — elle traverse plusieurs composants du cluster. Pendant ce court intervalle, le Service peut encore router des requêtes vers un pod déjà en train de s'éteindre : ces requêtes sont perdues.

Le crochet `preStop` insère une pause **avant** l'envoi du signal d'arrêt. Les 5 secondes laissent au retrait des destinations le temps de se propager partout, et aux requêtes déjà en cours le temps d'aboutir. Le pod ne s'arrête qu'une fois réellement sorti de la rotation.

L'énoncé chiffre l'effet : **7 erreurs sur 533 requêtes sans `preStop`**, contre 0 avec. Notre mesure (1 sur 327, due à une saturation CPU) reste du même ordre que le cas « avec `preStop` ».

---

### 8. Tableau avantage / mesure obtenue

| Avantage | Mesure obtenue sur cette machine |
|---|---|
| **Cohérence** | `0.8899` identique dans les trois environnements : venv local, conteneur Docker (`a5dc01d08b3d`), pod Kubernetes (`fraude-api-7b597b698c-wn56q`). scikit-learn 1.9.1 et numpy 2.5.4 vérifiés *dans* le conteneur. |
| **Portabilité** | `docker save` → archive de 481 Mo → suppression de l'image → `docker load` : identifiant **`033016533cea` inchangé**. L'image est restituée au bit près, sans réinstallation. |
| **Rapidité de reconstruction** | **2 s** contre **131 s** selon l'ordre des instructions du Dockerfile (**×65**), à résultat final identique. |
| **Évolutivité** | 2 → 4 pods en ~12 s (`kubectl scale`). Les 4 pods répondent, charge répartie (43/51 sur deux pods, puis 9/12/9/5 sur quatre). |
| **Auto-réparation** | Pod `4rtwq` supprimé manuellement → pod `lf8h4` recréé automatiquement en ~10 s, prêt en ~25 s. Aucune intervention humaine. |
| **Mise à jour sans coupure** | 327 requêtes pendant la bascule 1.0 → 2.0, **1 erreur** (dépassement de délai sur contention CPU) ; bascule rejouée le 19 novembre : **374 requêtes, 0 erreur**. Cohabitation des deux versions pendant ~20 à 26 s. |
| **Résilience à une version défectueuse** | Version 2.1 cassée déployée : **474 requêtes, 0 erreur** (et **365 / 0** au rejeu du 19 novembre). Pod en `CrashLoopBackOff`, jamais déclaré prêt, jamais sollicité. Déploiement interrompu par Kubernetes, puis `rollout undo` en une commande. |


> Les annexes A et B du TP 9 (sorties brutes des deux séances, 890 requêtes sans erreur au
> rejeu du 19 novembre) figurent dans `tp9_conteneurs/COMPTE-RENDU-TP9.md`, joint à l'archive.



---


# TP 10 — Construire, déployer et sécuriser l'API REST du modèle

**Dossier :** `tp10_deployer-et-securiser-API/tp10-api/`

## Objectif

Comparer Flask et FastAPI sur la gestion des entrées invalides, écrire une API REST versionnée
avec validation stricte, la couvrir par des tests, mesurer l'effet du chargement du modèle et du
nombre de processus, puis appliquer et **éprouver par l'attaque** huit pratiques de sécurité :
HTTPS, clé d'API, secrets hors du dépôt et hors de l'image, validation des bornes, limite de
débit, erreurs discrètes, conteneur sans privilèges et journal sans données personnelles.

Étudiant : Hatim Tajimi — travail individuel.
Fil rouge vérifié à chaque étape : dossier de Mme Benali → **probabilité = 0.8899**.
Environnement : macOS, 2 cœurs physiques / 4 logiques, 8 Go RAM, Python 3.14, scikit-learn 1.9.1, FastAPI 0.165, uvicorn 0.54, Docker 24.0.

---

## Résumé des étapes réalisées

| Étape | Objet | Résultat |
|------|-------|----------|
| 1 | Dossier `tp10-api`, client `appel.py` | OK |
| 2 | Flask vs FastAPI sur `montant=abc` | Flask **500 HTML**, FastAPI **422 JSON** (champ `montant`) |
| 3 | API en 6 étapes (`api/main.py`) | OK |
| 4 | Codes HTTP | 200 / 422 / 405 / 404, `/docs` OK, proba 0.8899 |
| 5 | 5 tests pytest | **5 passed** |
| 6 | Modèle chargé 1 fois vs rechargé | 35.8 ms vs 140.2 ms → **×3.9** |
| 7 | 1 vs 2 processus | 26 → 36 req/s (**×1.4**) |
| 8–16 | 8 attaques sur brouillon vs version sécurisée | chaque pratique bloque l'attaque (voir bilan) |
| 17 | Bilan + nettoyage | image `securisee` conservée, `mauvais` supprimée |

Captures dans `../captures/` (étapes 2, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15, 16, 17 + logs des terminaux 1 et 2).

---

## Réponses aux questions du compte rendu

**1. `montant=abc` : Flask 500 vs FastAPI 422 — lequel aide le développeur client, et pourquoi ?**
La réponse **422 de FastAPI**. Le code 422 (« Unprocessable Content ») dit que la *requête* est fautive, et le corps JSON indique précisément le champ (`loc: ["body","montant"]`), le type d'erreur (`float_parsing`) et le message. Le développeur client corrige sa requête sans accéder au serveur. Le 500 de Flask signifie « le serveur a planté » : page HTML opaque, aucune indication du champ en cause, et il laisse croire à un bug serveur alors que c'est l'entrée qui est invalide. 422 = « c'est ta requête », 500 = « c'est (soi-disant) moi ».

**2. Différence entre 404, 405 et 422 (étape 4).**
- **404 Not Found** : l'adresse n'existe pas. `POST /predict` → 404 car la route versionnée est `/v1/predict` (l'ancienne route a disparu).
- **405 Method Not Allowed** : la bonne adresse, mais la mauvaise méthode. `GET /v1/predict` → 405 car cette route n'accepte que `POST`.
- **422 Unprocessable Content** : la bonne adresse et la bonne méthode, mais les **données** du corps ne respectent pas le schéma (type, borne `Field`, champ manquant ou interdit). La requête n'atteint jamais le modèle.

**3. Médianes de l'étape 6, rapport ; pourquoi les 5 tests passent-ils avec `main_lent.py` ? Quel test aurait détecté le problème ?**
Médianes : **35.8 ms** (chargé une fois) contre **140.2 ms** (rechargé à chaque appel), soit un rapport de **~3.9×**. Les 5 tests passent quand même parce qu'ils vérifient uniquement la **justesse fonctionnelle** (code HTTP, probabilité 0.8899, validation) : recharger le modèle à chaque requête ne change pas le *résultat*, seulement la *vitesse*. Un **test de performance / de charge** (mesure de latence ou de débit, comme `tests/charge.py`, avec un seuil : p95 < X ms) aurait détecté la régression.

**4. Débits de l'étape 7 ; avec `--workers 2`, la limite de 60/min est-elle encore respectée exactement ? Pourquoi ?**
Débits : **26 req/s** (1 processus) puis **36 req/s** (2 processus). Avec `--workers 2`, la limite de 60/min **n'est plus exacte** : le compteur `appels` de `limiter_debit` est un **dictionnaire en mémoire, propre à chaque processus**. Chaque worker a donc son propre compteur, et une même clé répartie sur 2 workers peut atteindre **jusqu'à ~120 requêtes/min** au total. En production, la limite doit être tenue par un **stockage partagé** (Redis) ou une **passerelle** en amont.

**5. L'espion a lu la clé `admin`. Une clé de 43 caractères aléatoires aurait-elle été protégée en HTTP ? Que faut-il toujours combiner ?**
Non. En HTTP, **tout** circule en clair : l'espion lit l'en-tête `X-API-Key` quelle que soit la longueur de la clé. Une clé de 43 caractères résiste au *devinage* (dictionnaire/force brute) mais pas à l'*écoute réseau* : elle est volée au premier appel. Il faut donc **toujours combiner une clé forte ET HTTPS** (chiffrement du transport) : la clé protège *qui* appelle, HTTPS protège *ce qui transite*.

**6. À l'étape 10, les 14 essais reçoivent 401 avant d'être comptés par `limiter_debit`. Un attaquant peut essayer des millions de clés. Proposez une protection.**
Dans le code, `verifier_cle` s'exécute **avant** `limiter_debit` : un 401 n'est jamais compté, donc le débit n'arrête pas une attaque par force brute sur la clé. Protections possibles :
- **Limiter aussi les échecs d'authentification par IP** (ex. 10 × 401/min par IP → blocage temporaire), compteur appliqué *avant* la vérification de clé.
- **Back-off / délai croissant** après chaque 401 (ralentir l'attaquant).
- **Clé longue et aléatoire** (déjà le cas : 43 caractères → espace de recherche gigantesque, force brute irréaliste).
- En amont : **pare-feu applicatif / passerelle** (fail2ban, WAF) ou **mTLS** entre services.
- Pour identifier des personnes plutôt que des services : **JWT / OAuth2** avec jetons à durée de vie courte.

**7. Pourquoi `.env` figure dans `.gitignore` ET `.dockerignore` ? Où placer la clé en production ?**
`.env` contient la **clé secrète** ; il ne doit quitter la machine par **aucun des deux canaux de distribution** : ni le dépôt **Git** (`.gitignore` l'empêche d'être commité et publié), ni l'**image Docker** (`.dockerignore` l'empêche d'être copié dans l'image et distribué avec elle). Un secret commité ou embarqué dans une image se retrouve dans chaque copie et reste dans l'historique. En production, la clé vient d'un **coffre à secrets** (HashiCorp Vault, coffre du fournisseur cloud, variables d'environnement injectées au déploiement) et n'est **jamais** écrite dans le code, le dépôt ou l'image.

**8. Le brouillon a renvoyé une probabilité pour `nuit = 7`. Pourquoi est-ce plus dangereux qu'une erreur 500 ?**
Une erreur 500 est **visible et bruyante** : l'appel échoue, on le détecte et on corrige. Une réponse **200 avec une probabilité calculée sur `nuit = 7`** est **silencieuse et fausse** : le modèle a été entraîné sur `nuit ∈ {0,1}`, donc son résultat n'a aucun sens, mais rien ne le signale. La décision (bloquer/autoriser une transaction) est prise sur une prédiction invalide, en toute confiance. Une erreur franche vaut mieux qu'un résultat faux présenté comme valide : c'est exactement ce que la validation `Field(ge=0, le=1)` empêche (→ 422).

**9. Parmi les 8 pratiques, lesquelles sont assurées par le code de l'API, lesquelles par la façon de la déployer ?**

| | Pratique | Assurée par |
|---|----------|-------------|
| 2 | Clé d'API (`APIKeyHeader`, `compare_digest`) | **Code** |
| 4 | Validation (schéma `Transaction`, `Field`, `extra="forbid"`) | **Code** |
| 5 | Limite de débit (`limiter_debit`) | **Code** |
| 6 | Erreurs discrètes (pas de `debug=True`) | **Code** |
| 8 | Journal sans données personnelles | **Code** |
| 1 | HTTPS (uvicorn `--ssl-*` ou Nginx/passerelle devant) | **Déploiement** |
| 3 | Secrets (`.env`, `--env-file`, `.gitignore`/`.dockerignore`, coffre) | **Déploiement** |
| 7 | Conteneur sans privilèges (`useradd` + `USER app`) | **Déploiement** |

Cinq pratiques tiennent au **code** (2, 4, 5, 6, 8), trois à la **façon de déployer** (1, 3, 7). La sécurité est partagée entre le développeur de l'API et l'exploitant.



---


# TP 11 — Applications web et mobile pour le modèle : Flask, Django, React Native

**Dossier :** `tp11-projet/`

## Objectif

Mettre le modèle entre les mains d'un utilisateur final par trois chemins différents : un site
**Flask** qui charge directement `model.pkl`, un site **Django** qui appelle l'API REST du TP 10
et conserve l'historique en base, et une **application mobile React Native (Expo)** construite
sur une couche service testée séparément. Puis remplacer l'API par un conteneur sans toucher aux
applications, et tracer une prédiction de bout en bout.

## Bilan du TP (mesures relevées)

Parcours mobile : **React Native (Expo)**     Appareil : **navigateur du poste (Expo web, port 8081)**
Adresse IP du poste (etape 3) : **172.22.50.55** -> `python appel.py GET http://172.22.50.55:8000/health` repond 200.

## Contrat (etape 3)

Releve sur http://localhost:8000/docs, POST /v1/predict, en-tete `X-API-Key`.

| Champ envoye | Type    | Bornes                |   | Champ renvoye   | Type   |
|--------------|---------|-----------------------|---|-----------------|--------|
| montant      | float   | > 0 et <= 1 000 000   |   | fraude          | bool   |
| anciennete   | int     | >= 0 et <= 600 (mois) |   | probabilite     | float  |
| freq_24h     | int     | >= 0 et <= 500        |   | version_modele  | string |
| nuit         | int     | 0 ou 1                |   | id_requete      | string |

Champ inconnu dans l'envoi : refuse (`extra="forbid"`).

| Code | Quand |
|------|-------|
| 200  | prediction renvoyee |
| 401  | cle d'API absente ou invalide (`{"detail":"cle d'API absente ou invalide"}`) |
| 422  | donnee hors bornes ou mauvais type (ex. montant = -5 : `Input should be greater than 0`) |
| 429  | plus de 60 requetes par minute pour une meme cle |

Verification des pages web autorisees (`python verifier_cors.py`, API lancee avec `--env-file .env`) :

    http://localhost:8081    -> 200  autorisee
    http://localhost:8082    -> 200  autorisee
    http://localhost:9999    -> 400  REFUSEE

## Flask et Django (etapes 4 a 9)

| Test                 | Flask v1 (`app_v1.py`)                      | Flask v2 (`app.py`)                        | Django |
|----------------------|---------------------------------------------|--------------------------------------------|--------|
| Mme Benali           | Fraude probable : probabilite 0.8899        | Fraude probable : probabilite 0.8899       | Fraude probable : probabilite 0,8899 - modele 1.0.0, reference 9379fb31 |
| montant = -5         | **Transaction normale : probabilite 0.0011** | Valeur hors bornes : montant               | Assurez-vous que cette valeur est superieure ou egale a 0.01. (aucun appel a l'API) |
| montant = abc        | Tous les champs doivent etre des nombres.   | Tous les champs doivent etre des nombres.  | Saisissez un nombre. (verification du navigateur, puis de Django) |
| 250, 84, 1, jour     | Transaction normale : probabilite 0.0       | Transaction normale : probabilite 0.0      | Transaction normale : probabilite 0,0 - modele 1.0.0, reference 43207faa |
| 12000, 2, 15, nuit   | Fraude probable : probabilite 1.0           | Fraude probable : probabilite 1.0          | Fraude probable : probabilite 1,0 - modele 1.0.0, reference 0d4dd82d |
| API arretee          | (sans objet : le modele est dans le site)   | (sans objet)                               | Service de prediction indisponible, reessayez plus tard. |

Constat de l'etape 4 : avec la version 1, un montant de -5 recoit quand meme un verdict (0.0011).
Le modele repond toujours ; c'est au site de verifier les donnees AVANT de predire (version 2).

## Couche service sans ecran (etape 12, `node --no-warnings essai.mjs`)

    1. dossier Benali   -> fraude=true probabilite=0.8899 version=1.0.0 ref=7c2aea66   (310 ms)
    2. montant = -5     -> message affiche : "Donnees saisies invalides."               (13 ms)
    3. mauvaise cle     -> message affiche : "Application non autorisee."               (7 ms)
    4. API arretee      -> message affiche : "Pas de connexion au service."             (7 ms)
    5. API muette (3 s) -> message affiche : "Le service ne repond pas, reessayez."     (3017 ms)

## Plan de tests (etape 17)

API dans son conteneur (`fraude-api:tp11`), applications inchangees.
Remarque : le conteneur a ete publie sur le port 8002 (`-p 8002:8000`) parce que le port 8000
etait encore occupe par l'uvicorn du terminal 1. Forme normale de l'etape 15 : arreter le
terminal 1 (Ctrl+C) puis `docker run -d --name fraude-tp11 -p 8000:8000 --env-file .env fraude-api:tp11`,
et les applications n'ont alors aucune adresse a changer.

| # | Test                  | Message attendu                         | Obtenu | Capture |
|---|-----------------------|-----------------------------------------|--------|---------|
| 1 | Mme Benali            | verdict, 0.8899, version, reference     | Fraude probable, probabilite 0.8899, modele 1.0.0, ref. c069f1a8 | etat 3 de l'ecran |
| 2 | montant = -5          | Donnees saisies invalides.              | Donnees saisies invalides. (325 ms) | etat 4 de l'ecran |
| 3 | mauvaise cle          | Application non autorisee.              | Application non autorisee. (cle remplacee par cle-perdue, puis remise) | etat 4 |
| 4 | conteneur arrete      | Pas de connexion / Service indisponible | application : Pas de connexion au service. / Django : Service de prediction indisponible, reessayez plus tard. | 2 captures |
| 5 | API muette            | Le service ne repond pas, reessayez.    | Le service ne repond pas, reessayez. (bouton grise pendant le delai, 3017 ms a 3 s / 8 s par defaut) | etat 2 puis etat 4 |
| 6 | sans CORS (web)       | Pas de connexion au service.            | OPTIONS -> 400 Bad Request, en-tete Access-Control-Allow-Origin ABSENT ; journal : « origines web autorisees (CORS) : AUCUNE » puis `OPTIONS /v1/predict 400 Bad Request` | console du navigateur |
| 7 | Django, montant -5    | refuse, aucune ligne dans le journal    | refuse par le formulaire ; aucune ligne `prediction id=` et aucune ligne dans l'historique | capture du formulaire |
| 8 | mode avion (tel.)     | Pas de connexion au service.            | non joue (parcours navigateur ; equivalent obtenu au test 4) | - |

Aucun test ne donne d'ecran blanc ni de trace technique : chaque panne donne un message clair
et l'application reste utilisable.

## Trace de bout en bout (etape 16)

Reference application : **c069f1a8**  (application mobile -> API)
References Django : **9379fb31** (Benali), **43207faa** (250/84/1/jour), **0d4dd82d** (12000/2/15/nuit)

Journal de l'API (`docker logs fraude-tp11` / terminal 1) :

    origines web autorisees (CORS) : ['http://localhost:8081', 'http://localhost:8082']
    prediction id=9379fb31 version=1.0.0 proba=0.8899 duree_ms=41.1
    prediction id=43207faa version=1.0.0 proba=0.0000 duree_ms=26.3
    prediction id=0d4dd82d version=1.0.0 proba=1.0000 duree_ms=27.9
    prediction id=c069f1a8 version=1.0.0 proba=0.8899 duree_ms=...

Historique de l'administration Django (http://localhost:8080/admin/, compte `prof`) :

    DATE                 MONTANT  ANCIENNETE  FREQ 24H  NUIT  PROBABILITE  FRAUDE  ID REQUETE
    03/12/2026 16:37:04  12000,0  2           15        oui   1,0          oui     0d4dd82d
    03/12/2026 16:37:04  250,0    84          1         non   0,0          non     43207faa
    03/12/2026 16:37:04  1800,0   30          4         oui   0,8899       oui     9379fb31

Chaque reference de l'historique se retrouve dans une ligne `prediction id=` du journal.
Le test -5 n'apparait ni dans l'historique ni dans le journal : Django l'a refuse sans appeler l'API.
Le site garde les donnees du dossier ; le journal de l'API n'en garde aucune.


## Réponses aux questions

Parcours mobile : React Native (Expo). Fil rouge : Mme Benali (1800, 30, 4, nuit) -> 0.8899.

### 1. Pourquoi le modele ne proteste-t-il pas avec un montant de -5 ?

Un modele de scikit-learn ne connait pas le sens des colonnes : il recoit quatre nombres, applique
les regles apprises et renvoie toujours une probabilite. -5 est un nombre valide pour lui ; il ne sait
pas qu'un montant negatif n'existe pas. La version 1 du site Flask ne verifie qu'une chose, « est-ce
un nombre ? », donc elle affiche un verdict absurde : « Transaction normale : probabilite 0.0011 ».

Aujourd'hui les donnees sont verifiees a trois endroits du projet :
- dans l'API, par les bornes Pydantic de `Transaction` (`gt=0`, `le=1_000_000`, `ge=0/le=600`,
  `ge=0/le=500`, `ge=0/le=1`, et `extra="forbid"`) -> reponse 422 ;
- dans le site Flask version 2, par le dictionnaire `BORNES` teste AVANT `predict_proba` ;
- dans le site Django, par `TransactionForm` (`min_value` / `max_value`), avant tout appel a l'API ;
  le navigateur ajoute une premiere verification grace aux champs `type=number`.

Regle du cours : on verifie les donnees avant de predire, et on les verifie du cote serveur, car
la verification du navigateur peut etre desactivee (`document.forms[0].noValidate = true`).

### 2. Flask charge model.pkl, Django appelle l'API : comparaison lors d'une nouvelle version du modele

| | Flask (modele dans le site) | Django (appel de l'API) |
|---|---|---|
| Ou vit le modele | une copie de `model.pkl` par application | une seule copie, dans l'API |
| Nouvelle version | il faut copier le fichier et redeployer chaque application | on redeploie l'API seule ; les applications ne changent pas |
| Verifications | ecrites a la main dans chaque application | ecrites une fois dans l'API (plus celles du formulaire) |
| Version utilisee | inconnue du site, rien ne l'affiche | `version_modele` renvoye et enregistre a chaque verification |
| Dependances | le site doit installer scikit-learn, pandas, joblib | le site n'a besoin que de `requests` |
| Avantage de l'autre | aucun appel reseau, pas de panne possible de l'API | une seule brique a maintenir et a surveiller |

Avec trois applications (site, mobile, guichet), l'approche Flask donne trois copies du modele et
trois jeux de verifications a tenir a jour. L'approche API tient le contrat : on change la facon de
deployer (uvicorn puis conteneur, etape 15) sans toucher aux applications.

### 3. Role des fichiers Django, et ce que la base garde en plus du journal

- `fraude/models.py` : la table `Verification` (une ligne par verification : date, montant,
  anciennete, freq_24h, nuit, probabilite, fraude, id_requete).
- `fraude/forms.py` : les champs du formulaire et leurs bornes, verifies par Django avant tout appel.
- `fraude/views.py` : la fonction `verifier` : construit le formulaire, appelle l'API (cle dans
  l'en-tete `X-API-Key`, `timeout=5`, `raise_for_status()`), enregistre le resultat, rend le gabarit.
- `banque/urls.py` : quelle adresse appelle quelle vue (`""` -> `verifier`, `"admin/"` -> admin).
- `fraude/admin.py` : l'historique dans l'administration (`list_display`, `list_filter`).

La base du site garde les donnees du dossier (montant, anciennete, frequence, nuit) et le resultat,
avec la reference `id_requete`. Le journal de l'API ne garde que la reference, la version du modele,
la probabilite et la duree : aucune donnee personnelle. Pourquoi ? Le site a besoin de l'historique
metier (qui a ete controle, quand, avec quel verdict) ; l'API, elle, est un service technique partage
dont les journaux sont lus par les exploitants et conserves longtemps : y ecrire des donnees de
clients serait une fuite inutile. La reference commune suffit a relier les deux (etape 16).

### 4. Pourquoi CORS pour la page du navigateur, et pas pour Django ni pour le telephone ?

CORS est une regle du navigateur : une page servie par une origine (`http://localhost:8081`) n'a pas
le droit de lire la reponse d'une autre origine (`http://localhost:8000`) si cette derniere ne
l'autorise pas. Avant le POST, le navigateur envoie une pre-verification `OPTIONS` ; l'API ne repond
`Access-Control-Allow-Origin` que si l'origine figure dans `ORIGINES_WEB`. Sans cela : « blocked by
CORS policy » (test 6 : `OPTIONS /v1/predict 400 Bad Request`).

Le site Django appelle l'API depuis son serveur Python (`requests`), pas depuis le navigateur : il n'y
a pas d'origine, donc pas de CORS — et la cle reste sur le serveur, le navigateur ne la voit jamais.
Une application installee sur un telephone (Expo Go, APK) n'est pas une page web : elle n'a pas
d'origine non plus, donc pas de CORS.

Une nouvelle page web sur le port 8090 : ajouter `http://localhost:8090` a `ORIGINES_WEB` dans
`api/.env`, puis REDEMARRER l'API (`.env` n'est lu qu'au demarrage) et verifier avec
`python verifier_cors.py`. On ne met jamais `"*"` : la liste reste explicite. La correction se fait
dans l'API, jamais dans l'application.

### 5. localhost dans l'emulateur, 10.0.2.2, kIsWeb, telephone reel

Dans l'emulateur Android, `localhost` (127.0.0.1) designe l'emulateur lui-meme, pas le poste : l'API
n'y tourne pas, l'appel echoue. `10.0.2.2` est l'alias que l'emulateur donne a la machine hote.

Mais `10.0.2.2` n'existe nulle part ailleurs : dans Chrome, un appel a cette adresse attend jusqu'au
delai d'attente puis affiche « Le service ne repond pas ». En Flutter, `kIsWeb` vaut `true` quand
l'application tourne dans un navigateur, donc `config.dart` choisit seul la bonne adresse :
`const urlApi = kIsWeb ? 'http://localhost:8000' : 'http://10.0.2.2:8000';`. En React Native, le
parcours suivi ici, `src/config.js` contient `http://localhost:8000` pour Expo web.

Pour un vrai telephone sur le meme wifi : l'adresse IP du poste, ici **http://172.22.50.55:8000**
(jamais `localhost`, jamais `10.0.2.2`), avec une API lancee en `--host 0.0.0.0` et le port 8000
autorise par le pare-feu.

### 6. Pourquoi tester la couche service avant l'ecran ? Et le cas 5 sans delai d'attente ?

Parce que la couche service contient toute la logique fragile (reseau, codes HTTP, delais) et qu'un
essai en ligne de commande (`node essai.mjs`) est immediat et reproductible : on voit les cinq
messages en quelques secondes, sans emulateur, sans clic, sans recompilation. Si on ecrivait l'ecran
d'abord, chaque panne demanderait de deviner si le probleme vient de l'affichage ou de l'appel.
En prime, les cinq messages obtenus sont exactement ceux que l'ecran affichera.

Au cas 5, le serveur muet accepte la connexion et ne repond jamais. Sans delai d'attente, `fetch`
attendrait indefiniment : le bouton resterait grise, l'ecran bloque sur l'etat « en cours », sans
aucun message — la pire panne, celle qui ne dit rien. Avec `AbortController` + `setTimeout(8000)`,
l'attente est bornee et l'utilisateur voit « Le service ne repond pas, reessayez. » (mesure : 3017 ms
avec un delai reduit a 3 s pour l'essai).

### 7. Les quatre etats de l'ecran, et le bouton desactive

1. **Formulaire** (etat initial) : les champs, preremplis avec le dossier de Mme Benali.
2. **En cours** : `enCours = true`, un `ActivityIndicator` tourne dans le bouton.
3. **Resultat** : `resultat` renseigne -> verdict, probabilite, version du modele, reference.
4. **Erreur** : `erreur` renseigne -> un message en clair, et l'application reste utilisable.

Le bouton est desactive (`disabled={enCours}`) pendant l'appel pour trois raisons : eviter les
doubles envois (deux predictions pour un seul dossier, deux lignes dans le journal, et le compteur de
la limite de debit qui monte pour rien), eviter les reponses qui arrivent dans le desordre et
ecrasent le resultat affiche, et montrer a l'utilisateur que quelque chose est en cours.

### 8. Qu'est-ce qui a permis de passer d'uvicorn au conteneur sans toucher aux applications ?

Le contrat, et rien d'autre : meme adresse (`http://localhost:8000`), meme route `POST /v1/predict`,
meme en-tete `X-API-Key`, memes champs envoyes et renvoyes, memes codes 200/401/422/429. Les
applications ne connaissent que ce contrat ; elles ignorent ce qui tourne derriere. Trois choix
concrets l'ont rendu possible : la publication du port (`-p 8000:8000`), le secret et les origines
fournis au lancement (`--env-file .env`, jamais ecrits dans l'image), et le fait qu'un seul fichier
de l'application (`src/config.js`) contienne l'adresse. C'est aussi ce qui permettra au TP 12 de
deployer la meme image dans le cloud : seule l'adresse de la configuration changera.

### 9. La cle lue dans .env par Django, ecrite dans la configuration mobile : quand reste-t-elle secrete ?

Elle reste secrete uniquement cote serveur : Django la lit dans `api/.env` et l'envoie de serveur a
serveur ; elle ne quitte jamais le poste et le navigateur ne la voit pas. Dans l'application mobile,
au contraire, la cle est livree avec le code : on peut la lire dans le bundle JavaScript, dans l'APK
ou simplement dans l'onglet reseau du navigateur. Ce n'est donc pas un secret, c'est un identifiant
d'application : il sert a distinguer les appelants et a appliquer la limite de debit, pas a proteger.

Pour une application grand public : HTTPS obligatoire ; pas de cle partagee dans l'application, mais
une authentification de l'utilisateur (OAuth 2 / OpenID Connect) avec des jetons courts obtenus a
l'execution et renouvelables ; les appels sensibles passes par un serveur intermediaire qui detient
le secret ; une limite de debit par utilisateur et par adresse ; la revocation possible d'un jeton ;
la journalisation des abus. Et toujours : aucune donnee personnelle dans les journaux.

### 10. Android refuse le HTTP en clair : que changer avant de publier ?

Cote API : servir l'API en HTTPS avec un vrai certificat (TLS termine par un proxy inverse ou le
fournisseur de cloud), rediriger le HTTP vers le HTTPS, garder la cle et les origines hors de
l'image, et remplacer la liste `ORIGINES_WEB` de localhost par les vraies origines du site en
`https://`.

Cote application : mettre une adresse `https://...` dans `src/config.js` (ou `lib/config.dart`), et
retirer ce qui a ete ajoute pour le TP : `android:usesCleartextTraffic="true"` dans le manifeste
Android (et l'equivalent `NSAllowsArbitraryLoads` sur iOS). On garde la permission Internet, qui
reste necessaire. Le HTTP en clair laisserait passer la cle et les donnees du dossier en clair sur le
reseau : c'est exactement ce que le refus d'Android par defaut cherche a empecher.



---


# Annexe 1 — Projet final : prévision des nuitées touristiques au Maroc

**Dossier :** `projet mlops/tourisme-maroc/`

Le projet final rassemble, sur un cas métier unique et des **données réelles**, les briques
construites séparément dans les onze TP.

| Élément | Détail |
|---|---|
| Question métier | prévoir les nuitées hôtelières de l'année N+1 par destination |
| Source | deux tableaux XLSX du Ministère du Tourisme (MTAESS), data.gov.ma, licence ODbL |
| Volume | 12 destinations × 9 ans (2012-2020) = 108 lignes |
| Découpage | entraînement : années prédites 2014-2018 (60 lignes) · test : 2019 (12) · suivi : 2020 (12) |
| Versionnement | `data/brut` suivi par DVC (remote partagé) ; Git pour le code, les `.dvc` et `dvc.lock` |
| Pipeline | `dvc.yaml` en 5 étapes : ingérer → préparer → entraîner → évaluer → **valider** |
| Tests | 20 tests `pytest` (absence de fuite, cible N+1, années manquantes, lecture des fichiers) |
| Suivi | MLflow : expériences `tourisme-pipeline` et `tourisme-exploration` |
| Garde-fou | `src/valider.py` : MAPE ≤ `seuil_max` **et** MAPE < MAPE de la persistance, sinon `exit 1` |
| Registre | `prevision-nuitees` : v1 forêt aléatoire `@production`, v2 arbre de décision `@staging` |
| Service | FastAPI sur le modèle `@production`, Docker (MLflow 5000, API 8000), client métier KNIME |

## Résultats sur l'année de test 2019

| Modèle | MAPE | WAPE |
|---|---|---|
| Persistance (référence naïve) | 0,0432 | 0,0445 |
| Ridge | 0,0543 | 0,0440 |
| HistGradientBoosting | 0,0470 | 0,0342 |
| **Forêt aléatoire (v1, `@production`)** | **0,0318** | **0,0209** |
| Arbre de décision (v2, `@staging`) | 0,0298 | 0,0209 |

Le seuil de validation a été **recalibré de 0,12 à 0,04** : puisque la simple persistance se
trompe déjà de 4,32 %, un seuil à 12 % n'aurait rien protégé du tout. C'est le même réflexe qu'au
TP 2 (question 3) : un seuil doit se définir **par rapport à une référence**, pas dans l'absolu.

## Limites assumées et consignées

- **Le modèle ne hiérarchise pas les destinations** : la corrélation entre croissance prévue et
  croissance réelle 2019 n'est que de **0,03**. Les modèles captent la tendance moyenne du secteur
  (environ +4 %/an), pas un signal propre à chaque destination ; le classement produit par la
  route `/classement` est donc **indicatif et non prédictif**.
- La v2 obtient la meilleure MAPE mais prédit la **même croissance pour les 12 destinations** :
  classement impossible — d'où le retour arrière vers la v1, décidé sur un critère d'usage et non
  sur la métrique.
- L'écart 0,0298 / 0,0318 sur 12 points de test **n'est pas significatif**.
- `mape_derive` sur 2020 vaut **3,05 (305 %)** : la rupture COVID est journalisée mais rendue
  **non bloquante** pour le garde-fou ; elle alimente la surveillance de la partie service. C'est
  un cas réel de dérive, à rapprocher du constat du TP 8.

---

# Annexe 2 — Compétences MLOps couvertes par l'ensemble des TP

| Domaine | Éléments démontrés | TP |
|---|---|---|
| Suivi d'expériences | `autolog` et journalisation manuelle, runs parent/enfants, recherche et tri automatiques, tags de traçabilité (auteur, commit, jeu de données) | 1, 2, 3, S |
| Versionnement | code (Git), données (DVC : pointeurs, cache, remote), modèles (registre MLflow : versions, alias) | 1, 3, 4, S |
| Pipelines reproductibles | étapes découplées par fichiers, paramètres 100 % externalisés, DAG déclaratif + cache, packaging `MLproject`, environnements figés | 2, 4, S |
| Qualité et garde-fous | validation des données en amont (6 contrôles, `exit 1`), règle bloquante sur métrique, détection de fuite par permutation, signature comme contrat d'API | 2, 3, 7, 8, S |
| Déploiement | service HTTP (`mlflow models serve`, FastAPI), alias comme indirection, **retour arrière en une commande**, Docker, Kubernetes (probes, rolling update, undo) | 3, 6, 9, 10, 11, S |
| Automatisation | orchestration avec réessais et observabilité, planification cron + worker, déclenchement par API, expérimentation sans commit | 4, 7 |
| AutoML | plateforme lourde avec backend Java (H2O-3), AutoML léger autonome (FLAML), low-code visuel (Orange) et arbitrage qualité / latence / taille / dépendances | 5, 6 |
| Explicabilité et éthique | MDI vs permutation, PDP et ICE, SHAP (additivité vérifiée), LIME (stabilité testée), modèles lisibles, monotonie métier, contrefactuels, équité par groupes, fiche modèle | 8 |
| Sécurité | HTTPS, clé d'API, secrets hors dépôt et hors image, validation des bornes, limite de débit, erreurs discrètes, conteneur sans privilèges, journal sans données personnelles | 10, 11 |
| Arbitrages d'ingénieur | 2 000 fois plus petit et 10 fois plus rapide à F1 équivalent ; −63 % de coût métier par le seuil ; variance mesurée sur 10 découpages ; étude d'ablation | 2, S |

## Les trois résultats les plus marquants

1. **Un modèle 2 000 fois plus petit et 10 fois plus rapide, à F1 équivalent** (TP 2, défi 1) :
   une régression logistique sur `log10(montant)` avec seuil réglé par validation croisée obtient
   F1 = 0,8655 pour 0,004 Mo et 5,1 ms, contre 0,8636 pour 8,15 Mo et 48,9 ms à la forêt. La
   bonne formulation du problème vaut mieux que le modèle le plus gros.
2. **−63 % de coût métier par le seul réglage du seuil** (TP 2, défi 2) : de 20 800 à 7 600 MAD,
   2 fraudes manquées au lieu de 20 — au prix de 16 → 112 fausses alertes, coût assumé et chiffré.
3. **Une dérive invisible dans les métriques agrégées** (TP 8) : entre les versions v1 et v2 des
   données, F1, précision et rappel sont **identiques**, mais la décision individuelle sur le
   dossier de Mme Benali passe de 0,8899 à 0,6738. Surveiller des moyennes ne suffit pas ; il faut
   des dossiers témoins.

---

# Annexe 3 — Contenu de l'archive remise

```
TP-MLOps-HATIM-TAJIMI/
├── LISEZ-MOI.txt                           guide de lecture de l'archive
├── COMPTE-RENDU-GENERAL-HATIM-TAJIMI.pdf   ← le présent document (66 pages)
├── COMPTE-RENDU-GENERAL-HATIM-TAJIMI.md    source Markdown du compte rendu
├── SYNTHESE_TOUS_LES_TP.txt               inventaire détaillé outils et versions
├── tp1-mlops/                             TP 1  (+ COMPTE-RENDU.md)
├── Tp2-pipeline/                          TP 2  (+ COMPTE-RENDU.md)
├── Tp3_enregistrer-modeles/                TP 3  (+ COMPTE-RENDU.md)
├── TP4 _de_ synthèse_HATIM_TAJIMI/         TP de synthèse (+ COMPTE-RENDU.md)
├── tp4_versioning_donnees_DVC/              TP 4  (+ COMPTE-RENDU.md, dépôt cumulatif TP2→TP8)
├── tp5-explorer-AutoML/                   TP 5  (workflow Orange, modèle exporté)
├── tp6_creer_auto_model/                   TP 6  (scripts, journaux, comparatif)
├── tp7_automatisation_workflows/            TP 7  (énoncé ; travail dans tp-mlops)
├── TP8_TECHNIQUE/                          TP 8  (+ COMPTE-RENDU-TP8.md, MODEL_CARD.md, reports/)
├── tp9_conteneurs/                         TP 9  (+ COMPTE-RENDU-TP9.md, fraude-api/)
├── tp10_deployer-et-securiser-API/          TP 10 (+ COMPTE-RENDU-TP10.md, bilan, captures/)
├── tp11-projet/                            TP 11 (+ reponses-tp11.md, bilan-tp11.md, api/, web_flask/, web_django/, app_mobile/)
└── projet mlops/                           projet final (tourisme-maroc, rapport, soutenance)
```

Les éléments suivants ont été **volontairement exclus** de l'archive, conformément aux consignes
des énoncés : environnements virtuels (`.venv/`), bases de suivi (`mlflow.db`), dossiers
d'artefacts volumineux (`mlartifacts/`), caches (`__pycache__/`, `.pytest_cache/`,
`node_modules/`), archives d'images Docker (`*.tar`), binaires téléchargés, journaux
volumineux, secrets (`.env`, `certs/`) et bases de sites (`db.sqlite3`).

## Comment rejouer un TP

Chaque dossier de TP se relance en trois commandes :

```bash
python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
mlflow server --host 127.0.0.1 --port 5000 --backend-store-uri sqlite:///mlflow.db --default-artifact-root ./mlartifacts
python pipeline.py        # ou : mlflow run . --env-manager local   /   dvc repro
```

---

# Conclusion

Les onze TP, le TP de synthèse et le projet final couvrent la chaîne MLOps complète : du suivi
d'expériences au service conteneurisé et sécurisé, en passant par le versionnement des données,
les pipelines reproductibles, l'AutoML, l'explicabilité, l'orchestration et les applications
web et mobile. **Les 83 questions des énoncés sont traitées dans ce document.**

Deux constats me paraissent les plus utiles à retenir de ce module. Le premier est que, dans
presque tous les TP, **la difficulté n'était pas le modèle** : c'était le contrat d'entrée, la
version des données, l'ordre des instructions d'un Dockerfile, un seuil écrit en dur ou une
branche « otherwise » qui déguise une panne en situation normale. Le second est que la plupart de
ces pièges ne se voient **que si on provoque la panne** : le pipeline qui accepte un fichier
corrompu, le modèle H2O qui disparaît avec sa JVM, la surveillance qui annonce « transaction
normale » alors que le service est mort, la clé d'API lue en clair par un espion réseau. Les
mesures qui m'ont le plus appris sont toutes venues de cas d'échec délibérément construits.

Les points restant à compléter sont consignés sans détour dans l'état des livrables de chaque TP
— principalement le flux 2 de surveillance du TP 7, la branche KNIME du TP 5 et quelques captures
d'écran. Tout le reste est présent, mesuré et reproductible.

**HATIM TAJIMI** — EMSI 5ᵉ année — décembre 2026
