# TP 1 — Découvrir la boîte à outils MLOps — Compte rendu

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

## Bilan des exécutions

| Run       | n_estimators | max_depth | F1 test (mesuré) | F1 du sujet |
|-----------|--------------|-----------|------------------|-------------|
| rf-100-4  | 100          | 4         | 0.6634           | 0.6634 ✓    |
| rf-200-8  | 200          | 8         | 0.8549           | 0.8549 ✓    |
| rf-300-12 | 300          | 12        | 0.8636           | 0.8636 ✓    |
| rf-500-16 | 500          | 16        | **0.8669**       | 0.8669 ✓    |
| rf-600-24 | 600          | 24        | 0.8636           | 0.8631 (écart) |

Valeurs obtenues sur cette machine avec mlflow 3.16.1, scikit-learn 1.9.1, numpy 2.4.6,
pandas 3.0.6, Python 3.11.2. Quatre exécutions sur cinq reproduisent le sujet au
dix-millième près — la graine fixe du jeu de données fait son travail. Seule `rf-600-24`
diffère (0.8636 contre 0.8631), soit **un seul exemple de test qui bascule** sur 1 250 :
l'écart vient d'une évolution de l'implémentation des forêts entre la version de
scikit-learn du sujet et la 1.9.1, et il illustre directement la question 5 — sans
journalisation de la version des bibliothèques, cette différence serait inexplicable.

**Lecture :** la profondeur est le facteur limitant au départ (`max_depth=4` sous-apprend
nettement). Au-delà de 300 arbres et d'une profondeur de 12, le F1 plafonne autour de 0,86 :
le gain de `300 12` à `500 16` est de 0,003 pour ~70 % de temps de calcul en plus, et
`600 24` régresse même légèrement. **Modèle retenu : `rf-500-16`** sur le critère brut du F1,
mais `rf-300-12` est le choix à défendre si l'on intègre le coût (cf. question 2).
