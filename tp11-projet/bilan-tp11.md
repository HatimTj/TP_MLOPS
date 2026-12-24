# TP 11 - Bilan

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
