# TP 10 — Construire, déployer et sécuriser l'API REST du modèle — Compte rendu

Binôme : —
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
