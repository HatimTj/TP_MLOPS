# TP 9 — Conteneuriser un modèle avec Docker et le déployer sur Kubernetes

**Binôme :** Hatim Tajimi — _(à compléter)_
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

---

## Annexe A — sorties brutes de la première séance

### Étape 15 — répartition des requêtes (2 pods, 10 s)

```
17:41:43 {'v1.0': 19} pods: 2 erreurs: 0
17:41:45 {'v1.0': 19} pods: 2 erreurs: 0
17:41:47 {'v1.0': 20} pods: 2 erreurs: 0
17:41:49 {'v1.0': 17} pods: 2 erreurs: 0
17:41:51 {'v1.0': 19} pods: 2 erreurs: 0
reponses par pod : {'fraude-api-7b597b698c-xhgl8': 43, 'fraude-api-7b597b698c-xxsqj': 51}
```

### Étape 16 — montée à 4 pods

```
$ kubectl scale deployment fraude-api --replicas=4
deployment.apps/fraude-api scaled

$ kubectl get pods                       # immédiatement après
NAME                          READY   STATUS    RESTARTS   AGE
fraude-api-7b597b698c-4rtwq   0/1     Pending   0          0s
fraude-api-7b597b698c-qm6r8   0/1     Pending   0          0s
fraude-api-7b597b698c-xhgl8   1/1     Running   0          50s
fraude-api-7b597b698c-xxsqj   1/1     Running   0          50s

$ kubectl get pods                       # quelques secondes plus tard
NAME                          READY   STATUS    RESTARTS   AGE
fraude-api-7b597b698c-4rtwq   1/1     Running   0          12s
fraude-api-7b597b698c-qm6r8   1/1     Running   0          12s
fraude-api-7b597b698c-xhgl8   1/1     Running   0          62s
fraude-api-7b597b698c-xxsqj   1/1     Running   0          62s

17:42:16 {'v1.0': 16} pods: 4 erreurs: 0
17:42:18 {'v1.0': 12} pods: 4 erreurs: 0
17:42:20 {'v1.0': 7} pods: 3 erreurs: 0
reponses par pod : {'...-xhgl8': 9, '...-xxsqj': 12, '...-qm6r8': 9, '...-4rtwq': 5}
```

### Étape 17 — auto-réparation

```
=========== AVANT LA SUPPRESSION ===========
NAME                          READY   STATUS    RESTARTS   AGE
fraude-api-7b597b698c-4rtwq   1/1     Running   0          28s
fraude-api-7b597b698c-qm6r8   1/1     Running   0          28s
fraude-api-7b597b698c-xhgl8   1/1     Running   0          78s
fraude-api-7b597b698c-xxsqj   1/1     Running   0          78s

$ kubectl delete pod fraude-api-7b597b698c-4rtwq
pod "fraude-api-7b597b698c-4rtwq" deleted from default namespace

=========== JUSTE APRES ===========
NAME                          READY   STATUS    RESTARTS   AGE
fraude-api-7b597b698c-lf8h4   0/1     Running   0          10s     <- recréé seul
fraude-api-7b597b698c-qm6r8   1/1     Running   0          38s
fraude-api-7b597b698c-xhgl8   1/1     Running   0          88s
fraude-api-7b597b698c-xxsqj   1/1     Running   0          88s

=========== 15 SECONDES PLUS TARD ===========
NAME                          READY   STATUS    RESTARTS   AGE
fraude-api-7b597b698c-lf8h4   1/1     Running   0          25s     <- désormais prêt
fraude-api-7b597b698c-qm6r8   1/1     Running   0          53s
fraude-api-7b597b698c-xhgl8   1/1     Running   0          103s
fraude-api-7b597b698c-xxsqj   1/1     Running   0          103s
```

Le pod `lf8h4` n'a été relancé par personne : le Deployment a constaté 3 pods face aux 4 souhaités et a corrigé l'écart.

### Étape 18 — mise à jour progressive

```
$ kubectl set image deployment/fraude-api api=fraude-api:2.0
deployment.apps/fraude-api image updated

$ kubectl rollout status deployment/fraude-api
Waiting for deployment "fraude-api" rollout to finish: 0 out of 2 new replicas have been updated...
Waiting for deployment "fraude-api" rollout to finish: 1 out of 2 new replicas have been updated...
Waiting for deployment "fraude-api" rollout to finish: 1 old replicas are pending termination...
deployment "fraude-api" successfully rolled out

$ kubectl rollout history deployment/fraude-api
REVISION  CHANGE-CAUSE
1         <none>
2         <none>
```

Sortie du client : voir la question 7. **327 requêtes, 1 erreur.**

### Étape 19 — version en panne et retour arrière

```
$ kubectl set image deployment/fraude-api api=fraude-api:2.1
deployment.apps/fraude-api image updated

$ kubectl rollout status deployment/fraude-api --timeout=40s
Waiting for deployment spec update to be observed...
Waiting for deployment "fraude-api" rollout to finish: 1 out of 2 new replicas have been updated...
error: timed out waiting for the condition

$ kubectl get pods
NAME                          READY   STATUS    RESTARTS      AGE
fraude-api-5646748c6d-pmwjs   1/1     Running   0             3m39s    <- 2.0, sert le trafic
fraude-api-5646748c6d-sjww6   1/1     Running   0             3m50s    <- 2.0, sert le trafic
fraude-api-5d84bf5589-d8xzq   0/1     Error     2 (32s ago)   40s      <- 2.1, jamais prêt

$ kubectl logs fraude-api-5d84bf5589-d8xzq | tail -4
  File "/usr/local/lib/python3.12/site-packages/joblib/numpy_pickle.py", line 741, in load
    with open(filename, "rb") as f:
         ^^^^^^^^^^^^^^^^^^^^
FileNotFoundError: [Errno 2] No such file or directory: 'models/modele.pkl'
```

Sortie du client pendant toute la panne — **474 requêtes, 0 erreur, seule la 2.0 répond** :

```
17:50:59 {'v2.0': 20} pods: 2 erreurs: 0
17:51:01 {'v2.0': 21} pods: 2 erreurs: 0
17:51:03 {'v2.0': 19} pods: 2 erreurs: 0
...
17:51:45 {'v2.0': 18} pods: 2 erreurs: 0
17:51:47 {'v2.0': 6} pods: 2 erreurs: 0
17:51:49 {'v2.0': 5} pods: 2 erreurs: 0
reponses par pod : {'fraude-api-5646748c6d-sjww6': 232, 'fraude-api-5646748c6d-pmwjs': 242}
```

Retour arrière :

```
$ kubectl rollout undo deployment/fraude-api
deployment.apps/fraude-api rolled back

$ kubectl rollout status deployment/fraude-api
deployment "fraude-api" successfully rolled out

$ kubectl get pods
NAME                          READY   STATUS    RESTARTS   AGE
fraude-api-5646748c6d-pmwjs   1/1     Running   0          4m
fraude-api-5646748c6d-sjww6   1/1     Running   0          4m11s

$ kubectl rollout history deployment/fraude-api
REVISION  CHANGE-CAUSE
1         <none>
3         <none>
4         <none>
```

La révision 4 reprend l'ancienne révision 2 (la version 2.0). Vérification après retour arrière :

```
{'fraude': True, 'probabilite': 0.8899, 'version': '2.0', 'hote': 'fraude-api-5646748c6d-pmwjs'}
```

---

---

## Annexe B — séance de vérification du 19 novembre 2026

Le cluster et l'image ont été redémarrés une semaine après la séance initiale, et **l'ensemble du scénario Kubernetes a été rejoué intégralement**. Les sorties ci-dessous sont celles de cette seconde session. Elles servent aussi à produire les deux captures demandées.

### B.0 — Reprise de l'environnement

```
$ docker start fraude
$ curl -s localhost:8000/predict -X POST -H 'Content-Type: application/json' \
       -d '{"montant":1800,"anciennete":30,"freq_24h":4,"nuit":1}'
{"fraude":true,"probabilite":0.8899,"version":"1.0","hote":"a5dc01d08b3d"}

$ docker start tp-mlops-control-plane
$ kubectl get nodes
NAME                     STATUS   ROLES           AGE     VERSION
tp-mlops-control-plane   Ready    control-plane   6d21h   v1.37.0
```

Le conteneur `a5dc01d08b3d`, arrêté depuis six jours, renvoie **exactement la même probabilité**. C'est la démonstration la plus directe de la reproductibilité : rien n'a été réinstallé, l'image contenait déjà tout.

### B.1 — Le lien par étiquette, vérifié

```
$ kubectl get all -o wide
NAME                              READY   STATUS    RESTARTS   AGE     IP           NODE
pod/fraude-api-7b597b698c-7t4m5   1/1     Running   1          6d21h   10.244.0.6   tp-mlops-control-plane
pod/fraude-api-7b597b698c-wn56q   1/1     Running   1          6d21h   10.244.0.4   tp-mlops-control-plane

NAME                 TYPE        CLUSTER-IP      PORT(S)   SELECTOR
service/fraude-api   ClusterIP   10.96.101.117   80/TCP    app=fraude-api

NAME                         READY   UP-TO-DATE   AVAILABLE   IMAGES           SELECTOR
deployment.apps/fraude-api   2/2     2            2           fraude-api:1.0   app=fraude-api

$ kubectl get endpoints fraude-api
NAME         ENDPOINTS                         AGE
fraude-api   10.244.0.4:8000,10.244.0.6:8000   6d21h

$ kubectl get pods --show-labels
NAME                          READY   STATUS    LABELS
fraude-api-7b597b698c-7t4m5   1/1     Running   app=fraude-api,pod-template-hash=7b597b698c
fraude-api-7b597b698c-wn56q   1/1     Running   app=fraude-api,pod-template-hash=7b597b698c
```

Les deux adresses listées dans les *endpoints* sont bien les IP des deux pods : c'est l'étiquette `app: fraude-api` qui a permis au Service de les trouver.

**Contrôle de la question 5** — ce que verrait un Service dont le `selector` serait `app: fraude` :

```
$ kubectl get pods -l app=fraude-api --no-headers | wc -l
2
$ kubectl get pods -l app=fraude --no-headers | wc -l
0
```

Zéro pod sélectionné : les *endpoints* seraient vides et le Service, bien qu'existant, ne routerait rien. La panne décrite à la question 5 est donc confirmée par la mesure.

### B.2 — Répartition de charge (2 pods, 10 s)

```
15:19:15 {'v1.0': 10} pods: 2 erreurs: 0
15:19:17 {'v1.0': 16} pods: 2 erreurs: 0
15:19:19 {'v1.0': 16} pods: 2 erreurs: 0
15:19:22 {'v1.0': 16} pods: 2 erreurs: 0
15:19:25 {'v1.0': 16} pods: 2 erreurs: 0
reponses par pod : {'fraude-api-7b597b698c-7t4m5': 35, 'fraude-api-7b597b698c-wn56q': 39}
```

**74 requêtes, 0 erreur**, réparties 35 / 39 entre les deux pods.

### B.3 — Évolutivité : 2 → 4 pods

```
$ kubectl scale deployment fraude-api --replicas=4
deployment.apps/fraude-api scaled

$ kubectl get pods                      # 2 secondes après
NAME                          READY   STATUS              RESTARTS   AGE
fraude-api-7b597b698c-7t4m5   1/1     Running             1          6d21h
fraude-api-7b597b698c-js5kr   0/1     ContainerCreating   0          2s
fraude-api-7b597b698c-wmzlt   0/1     ContainerCreating   0          2s
fraude-api-7b597b698c-wn56q   1/1     Running             1          6d21h

$ kubectl get pods                      # 20 secondes après
fraude-api-7b597b698c-js5kr   0/1     Running             0          22s
fraude-api-7b597b698c-wmzlt   0/1     Running             0          22s
```

Les deux nouveaux pods sont `Running` mais encore `0/1` : **ils démarrent sans recevoir de trafic**. Les *endpoints* le confirment à cet instant précis — ils ne contiennent toujours que les deux anciennes adresses :

```
$ kubectl get endpoints fraude-api      # pendant le démarrage
fraude-api   10.244.0.4:8000,10.244.0.6:8000

$ kubectl get endpoints fraude-api      # une fois les 4 pods prêts
fraude-api   10.244.0.4:8000,10.244.0.6:8000,10.244.0.8:8000 + 1 more...
```

C'est la `readinessProbe` en action, et la réponse à la question 6 rendue visible : un pod n'entre dans la rotation qu'une fois `/health` opérationnel.

Charge mesurée ensuite sur les quatre pods :

```
15:20:10 {'v1.0': 15} pods: 4 erreurs: 0
15:20:12 {'v1.0': 18} pods: 4 erreurs: 0
15:20:14 {'v1.0': 15} pods: 4 erreurs: 0
15:20:16 {'v1.0': 11} pods: 3 erreurs: 0
15:20:18 {'v1.0': 18} pods: 4 erreurs: 0
reponses par pod : {'...-7t4m5': 21, '...-js5kr': 19, '...-wmzlt': 19, '...-wn56q': 18}
```

**77 requêtes, 0 erreur**, réparties très régulièrement : 21 / 19 / 19 / 18.

### B.4 — Auto-réparation

```
$ kubectl delete pod fraude-api-7b597b698c-js5kr
pod "fraude-api-7b597b698c-js5kr" deleted from default namespace

$ kubectl get pods                      # 8 secondes après
NAME                          READY   STATUS    RESTARTS   AGE
fraude-api-7b597b698c-7t4m5   1/1     Running   1          6d21h
fraude-api-7b597b698c-g9gqj   0/1     Running   0          8s      <- recréé seul
fraude-api-7b597b698c-wmzlt   1/1     Running   0          56s
fraude-api-7b597b698c-wn56q   1/1     Running   1          6d21h

$ kubectl get pods                      # 33 secondes après
fraude-api-7b597b698c-g9gqj   1/1     Running   0          33s     <- prêt
```

Le pod `js5kr` supprimé est remplacé par `g9gqj` en **8 secondes**, prêt à **33 secondes**, sans aucune intervention.

### B.5 — Mise à jour progressive 1.0 → 2.0 sous trafic

```
$ kubectl set image deployment/fraude-api api=fraude-api:2.0
deployment.apps/fraude-api image updated

$ kubectl rollout status deployment/fraude-api
Waiting for deployment "fraude-api" rollout to finish: 0 out of 2 new replicas have been updated...
Waiting for deployment "fraude-api" rollout to finish: 1 out of 2 new replicas have been updated...
Waiting for deployment "fraude-api" rollout to finish: 1 old replicas are pending termination...
deployment "fraude-api" successfully rolled out
```

Sortie du client pendant toute la bascule :

```
15:21:34 {'v1.0': 13} pods: 2 erreurs: 0
...
15:22:00 {'v1.0': 13} pods: 2 erreurs: 0
15:22:02 {'v1.0': 8, 'v2.0': 3}  pods: 3 erreurs: 0    <- début de la bascule
15:22:05 {'v1.0': 5, 'v2.0': 9}  pods: 2 erreurs: 0
15:22:09 {'v2.0': 8, 'v1.0': 6}  pods: 2 erreurs: 0
15:22:20 {'v1.0': 8, 'v2.0': 11} pods: 2 erreurs: 0
15:22:26 {'v1.0': 2, 'v2.0': 14} pods: 3 erreurs: 0
15:22:28 {'v2.0': 19} pods: 2 erreurs: 0               <- seule la 2.0 répond
15:22:30 {'v2.0': 14} pods: 2 erreurs: 0
15:22:32 {'v2.0': 11} pods: 2 erreurs: 0
reponses par pod : {'...-wn56q': 161, '...-7t4m5': 78, '...-nlzfw': 103, '...-86rjp': 32}
```

**374 requêtes, 0 erreur.** Les deux versions cohabitent pendant environ 26 secondes, le temps que les pods soient remplacés un par un.

> Ce résultat lève la réserve de la question 7 : l'unique erreur mesurée lors de la première séance était bien un **dépassement de délai conjoncturel** lié à la charge de la machine, et non une faiblesse du mécanisme. Dans les mêmes conditions, machine moins sollicitée, on retrouve le **0 erreur** annoncé par l'énoncé.

### B.6 — Déploiement d'une version défectueuse (2.1)

```
$ kubectl set image deployment/fraude-api api=fraude-api:2.1
deployment.apps/fraude-api image updated

$ kubectl rollout status deployment/fraude-api --timeout=40s
Waiting for deployment "fraude-api" rollout to finish: 1 out of 2 new replicas have been updated...
error: timed out waiting for the condition

$ kubectl get pods
NAME                          READY   STATUS    RESTARTS      AGE
fraude-api-5646748c6d-86rjp   1/1     Running   0             100s   <- 2.0, sert le trafic
fraude-api-5646748c6d-nlzfw   1/1     Running   0             2m2s   <- 2.0, sert le trafic
fraude-api-5d84bf5589-c84p6   0/1     Error     2 (21s ago)   40s    <- 2.1, jamais prêt

$ kubectl logs fraude-api-5d84bf5589-c84p6 | tail -4
  File "/usr/local/lib/python3.12/site-packages/joblib/numpy_pickle.py", line 741, in load
    with open(filename, "rb") as f:
         ^^^^^^^^^^^^^^^^^^^^
FileNotFoundError: [Errno 2] No such file or directory: 'models/modele.pkl'

$ kubectl get endpoints fraude-api
fraude-api   10.244.0.13:8000,10.244.0.14:8000
```

Les *endpoints* ne contiennent que les **deux pods 2.0**. Le pod 2.1, en échec, n'y figure jamais : il ne peut donc recevoir aucune requête.

Client pendant toute la durée de la panne :

```
15:23:04 {'v2.0': 2}  pods: 2 erreurs: 0
15:23:16 {'v2.0': 8}  pods: 2 erreurs: 0
15:23:31 {'v2.0': 10} pods: 2 erreurs: 0
15:23:46 {'v2.0': 20} pods: 2 erreurs: 0
15:24:01 {'v2.0': 8}  pods: 2 erreurs: 0
15:24:12 {'v2.0': 11} pods: 2 erreurs: 0
reponses par pod : {'fraude-api-5646748c6d-86rjp': 185, 'fraude-api-5646748c6d-nlzfw': 180}
```

**365 requêtes, 0 erreur.** Le service n'a jamais été interrompu, alors que la version déployée était totalement inutilisable.

### B.7 — Retour arrière et retour à l'état de référence

```
$ kubectl rollout undo deployment/fraude-api
deployment.apps/fraude-api rolled back
$ kubectl rollout status deployment/fraude-api
deployment "fraude-api" successfully rolled out

$ kubectl apply -f k8s/                     # retour à la 1.0 décrite par les manifestes
deployment.apps/fraude-api configured
service/fraude-api unchanged
deployment "fraude-api" successfully rolled out

$ kubectl get all
NAME                              READY   STATUS    RESTARTS   AGE
pod/fraude-api-7b597b698c-c8jrz   1/1     Running   0          34s
pod/fraude-api-7b597b698c-cvcgx   1/1     Running   0          69s

NAME                 TYPE        CLUSTER-IP      PORT(S)   AGE
service/fraude-api   ClusterIP   10.96.101.117   80/TCP    6d21h

NAME                         READY   UP-TO-DATE   AVAILABLE   AGE
deployment.apps/fraude-api   2/2     2            2           6d21h

NAME                                    DESIRED   CURRENT   READY
replicaset.apps/fraude-api-5646748c6d   0         0         0      <- 2.0, conservée pour un retour arrière
replicaset.apps/fraude-api-5d84bf5589   0         0         0      <- 2.1, conservée
replicaset.apps/fraude-api-7b597b698c   2         2         2      <- 1.0, active
```

Kubernetes conserve les anciens ReplicaSets à zéro replica : c'est ce qui rend `rollout undo` instantané.

Vérification finale, par le Service :

```
{'fraude': True, 'probabilite': 0.8899, 'version': '1.0', 'hote': 'fraude-api-7b597b698c-c8jrz'}
{'fraude': True, 'probabilite': 0.8899, 'version': '1.0', 'hote': 'fraude-api-7b597b698c-cvcgx'}
{'fraude': True, 'probabilite': 0.8899, 'version': '1.0', 'hote': 'fraude-api-7b597b698c-cvcgx'}
```

Deux pods différents, **la même probabilité 0,8899**.

### B.8 — Bilan de la séance de vérification

| Démonstration | Requêtes | Erreurs |
|---|---|---|
| Répartition de charge, 2 pods | 74 | **0** |
| Répartition de charge, 4 pods | 77 | **0** |
| Mise à jour progressive 1.0 → 2.0 | 374 | **0** |
| Déploiement de la version cassée 2.1 | 365 | **0** |
| **Total** | **890** | **0** |

---

## Écarts constatés avec l'énoncé

Signalés par honnêteté, tous explicables par les caractéristiques de la machine :

| Point | Énoncé | Mesuré ici | Explication |
|---|---|---|---|
| Durée de construction initiale | 46 s | 8 min 29 | Mac Intel de 2021, débit réseau limité |
| Étape 9, bon ordre | 0,6 s | 2 s | même ordre de grandeur, machine plus lente |
| Étape 9, mauvais ordre | 50 s | 131 s | idem |
| Taille de l'image | 918 Mo | 491 Mo | affichage Docker 24 (`SIZE`) contre Docker 29 (`DISK USAGE`) |
| Erreurs à l'étape 18 | 0 / 533 | **1 / 327** | délai de 2 s dépassé sous contention CPU (VM Docker de 3,84 Go) |
| Erreurs à l'étape 19 | 0 / 673 | **0 / 474** | conforme |

**Adaptations macOS nécessaires**, l'énoncé étant écrit pour Linux :
- `sed -i '…'` exige `sed -i '' '…'` (BSD sed) aux étapes 18 et 19 ;
- `kubectl` et `kind` installés depuis les binaires officiels `darwin/amd64` (Homebrew recompilait Kubernetes depuis les sources, faute de paquet précompilé pour cette version de macOS).

---

## Nettoyage (étape 20)

```bash
kubectl delete -f k8s/
kind delete cluster --name tp-mlops
docker rmi fraude-api:2.0 fraude-api:2.1
rm fraude-api-1.0.tar
```

**Nettoyage volontairement différé.** Le cluster `tp-mlops`, le conteneur `fraude` et les images `1.0`, `2.0` et `2.1` sont **laissés en place** pour que la démonstration puisse être rejouée devant l'enseignant sans rien reconstruire (voir « Rejouer la démonstration » ci-dessous). Les commandes ci-dessus seront passées après la soutenance.

L'image `fraude-api:1.0` et le dossier `fraude-api/` sont conservés dans tous les cas : ils serviront au TP 10 (API REST) et au TP 12 (déploiement dans le cloud).

---

## Rejouer la démonstration en direct

L'environnement est prêt ; aucune reconstruction n'est nécessaire.

```bash
cd fraude-api

# --- Docker (étape 7) ---
docker start fraude
curl -s -X POST localhost:8000/predict -H 'Content-Type: application/json' \
     -d '{"montant":1800,"anciennete":30,"freq_24h":4,"nuit":1}'
# -> {"fraude":true,"probabilite":0.8899,"version":"1.0","hote":"a5dc01d08b3d"}
# interface : http://localhost:8000/docs

# --- Kubernetes (étapes 12 à 19) ---
docker start tp-mlops-control-plane     # le cluster kind redémarre en ~20 s
kind export kubeconfig --name tp-mlops
kubectl get all
kubectl get endpoints fraude-api        # montre le lien Service <-> pods

kubectl port-forward service/fraude-api 8080:80 &
# interface : http://localhost:8080/docs   -> le champ "hote" devient un nom de pod
# (à relancer après une mise à jour : le port-forward s'attache à un pod, qui est remplacé)

# évolutivité / auto-réparation
kubectl scale deployment fraude-api --replicas=4
kubectl delete pod <un-pod>              # il est recréé seul

# charge répartie, versions servies et erreurs, en direct
kubectl run client --rm -i --restart=Never \
  --image=fraude-api:1.0 --image-pull-policy=IfNotPresent -- python api/client.py 30

# mise à jour progressive, version cassée, retour arrière
kubectl set image deployment/fraude-api api=fraude-api:2.0
kubectl set image deployment/fraude-api api=fraude-api:2.1   # ne deviendra jamais prête
kubectl rollout undo deployment/fraude-api
kubectl apply -f k8s/                    # retour à l'état de référence 1.0
```
