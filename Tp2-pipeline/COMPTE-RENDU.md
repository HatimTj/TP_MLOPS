# TP 2 — Mettre en œuvre un pipeline MLOps simple — Compte rendu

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
