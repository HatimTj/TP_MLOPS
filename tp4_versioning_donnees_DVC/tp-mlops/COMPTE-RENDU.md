# TP 4 — Versionner données et expérimentations avec DVC — Compte rendu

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
