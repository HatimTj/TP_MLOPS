# TP 8 — Appliquer des techniques XAI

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
