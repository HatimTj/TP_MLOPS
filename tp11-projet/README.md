# TP 11 - Projet fraude : modele + API REST + applications web et mobile

Parcours mobile choisi : **React Native (Expo)** -> dossier `app_mobile/`

## Environnement Python
    python3 -m venv .venv && source .venv/bin/activate
    pip install -r api/requirements.txt python-dotenv requests flask django

## API (dossier api/, port 8000)
    cd api
    uvicorn api.main:app --host 0.0.0.0 --port 8000 --env-file .env
ou dans un conteneur :
    docker build -t fraude-api:tp11 api
    docker run -d --name fraude-tp11 -p 8000:8000 --env-file api/.env fraude-api:tp11
Le fichier api/.env (non commite) contient API_KEY et ORIGINES_WEB : les pages web
autorisees a appeler l'API, separees par des virgules (8081 Expo, 8082 Flutter web).
Apres toute modification de .env : redemarrer l'API. Verification : python verifier_cors.py

## Applications web (depuis ce dossier)
    Flask  (modele dans le site) : flask --app web_flask/app run --port 5000
    Flask v1 (sans bornes, etape 4) : flask --app web_flask/app_v1 run --port 5000
    Django (appelle l'API)       : cd web_django ; python manage.py migrate
                                   python manage.py runserver 8080
    Historique Django            : http://localhost:8080/admin/ (compte prof, cree avec
                                   python manage.py createsuperuser)
Django lit l'adresse de l'API dans API_URL (defaut http://localhost:8000/v1/predict) et la cle
dans api/.env : la cle reste sur le serveur, le navigateur ne la voit jamais (pas de CORS).

## Application mobile
Parcours choisi : React Native (Expo) : app_mobile/
Adresse et cle de l'API : app_mobile/src/config.js
    cd app_mobile ; npm run web          (port 8081)
    ou npx expo start + Expo Go sur le telephone (mettre l'IP du poste dans src/config.js)
Essai de la couche service sans ecran : cd app_mobile ; node --no-warnings essai.mjs

## Documents du TP
    bilan-tp11.md      contrat, tableau Flask / Django, plan de tests joue, trace
    reponses-tp11.md   reponses aux dix questions du compte rendu

## Serveur muet (test du delai d'attente)
    python muet.py        (port 8998)

## Contrat
POST /v1/predict, en-tete X-API-Key
envoi   : {montant, anciennete, freq_24h, nuit}
reponse : {fraude, probabilite, version_modele, id_requete}
Test : Mme Benali (1800, 30, 4, 1) -> probabilite 0.8899

## Ports
8000 API (conteneur ou uvicorn)   5000 Flask   8080 Django   8081 Expo web   8082 Flutter web   8998 serveur muet
