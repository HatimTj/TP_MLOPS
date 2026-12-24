# TP 11 - Compte rendu : reponses aux questions

Parcours mobile : React Native (Expo). Fil rouge : Mme Benali (1800, 30, 4, nuit) -> 0.8899.

## 1. Pourquoi le modele ne proteste-t-il pas avec un montant de -5 ?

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

## 2. Flask charge model.pkl, Django appelle l'API : comparaison lors d'une nouvelle version du modele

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

## 3. Role des fichiers Django, et ce que la base garde en plus du journal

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

## 4. Pourquoi CORS pour la page du navigateur, et pas pour Django ni pour le telephone ?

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

## 5. localhost dans l'emulateur, 10.0.2.2, kIsWeb, telephone reel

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

## 6. Pourquoi tester la couche service avant l'ecran ? Et le cas 5 sans delai d'attente ?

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

## 7. Les quatre etats de l'ecran, et le bouton desactive

1. **Formulaire** (etat initial) : les champs, preremplis avec le dossier de Mme Benali.
2. **En cours** : `enCours = true`, un `ActivityIndicator` tourne dans le bouton.
3. **Resultat** : `resultat` renseigne -> verdict, probabilite, version du modele, reference.
4. **Erreur** : `erreur` renseigne -> un message en clair, et l'application reste utilisable.

Le bouton est desactive (`disabled={enCours}`) pendant l'appel pour trois raisons : eviter les
doubles envois (deux predictions pour un seul dossier, deux lignes dans le journal, et le compteur de
la limite de debit qui monte pour rien), eviter les reponses qui arrivent dans le desordre et
ecrasent le resultat affiche, et montrer a l'utilisateur que quelque chose est en cours.

## 8. Qu'est-ce qui a permis de passer d'uvicorn au conteneur sans toucher aux applications ?

Le contrat, et rien d'autre : meme adresse (`http://localhost:8000`), meme route `POST /v1/predict`,
meme en-tete `X-API-Key`, memes champs envoyes et renvoyes, memes codes 200/401/422/429. Les
applications ne connaissent que ce contrat ; elles ignorent ce qui tourne derriere. Trois choix
concrets l'ont rendu possible : la publication du port (`-p 8000:8000`), le secret et les origines
fournis au lancement (`--env-file .env`, jamais ecrits dans l'image), et le fait qu'un seul fichier
de l'application (`src/config.js`) contienne l'adresse. C'est aussi ce qui permettra au TP 12 de
deployer la meme image dans le cloud : seule l'adresse de la configuration changera.

## 9. La cle lue dans .env par Django, ecrite dans la configuration mobile : quand reste-t-elle secrete ?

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

## 10. Android refuse le HTTP en clair : que changer avant de publier ?

Cote API : servir l'API en HTTPS avec un vrai certificat (TLS termine par un proxy inverse ou le
fournisseur de cloud), rediriger le HTTP vers le HTTPS, garder la cle et les origines hors de
l'image, et remplacer la liste `ORIGINES_WEB` de localhost par les vraies origines du site en
`https://`.

Cote application : mettre une adresse `https://...` dans `src/config.js` (ou `lib/config.dart`), et
retirer ce qui a ete ajoute pour le TP : `android:usesCleartextTraffic="true"` dans le manifeste
Android (et l'equivalent `NSAllowsArbitraryLoads` sur iOS). On garde la permission Internet, qui
reste necessaire. Le HTTP en clair laisserait passer la cle et les donnees du dossier en clair sur le
reseau : c'est exactement ce que le refus d'Android par defaut cherche a empecher.
