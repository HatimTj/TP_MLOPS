# TP 10 - Bilan

Machine : macOS (Darwin), 2 coeurs physiques / 4 logiques, 8 Go RAM.
Python 3.14, scikit-learn 1.9.1, fastapi 0.165, uvicorn 0.54, pandas 3.1.1.
Fil rouge verifie partout : dossier de Mme Benali -> probabilite = 0.8899.

## Mesures (etapes 6 et 7)
| Mesure                          | req/s | mediane | p95     |
|---------------------------------|-------|---------|---------|
| Modele charge une seule fois    | 27    | 35.8 ms | 45.5 ms |
| Modele recharge a chaque appel  | 7     | 140.2 ms| 214.1 ms|
| 1 processus, 20 clients         | 26    | 746.8 ms| 1000.5 ms|
| 2 processus, 20 clients         | 36    | 546.4 ms| 964.8 ms|

- Charger une seule fois vs recharger : rapport des medianes ~ 140.2 / 35.8 = **3.9x** plus lent quand on recharge le modele a chaque requete.
- 1 vs 2 processus : gain ~ **x1.4** en debit (26 -> 36 req/s), mediane ~ -27 %. Le gain reste modeste car la machine n'a que 2 coeurs physiques : au-dela, les 20 clients se partagent les memes CPU.

## Securite (etapes 9 a 16)
| Pratique             | Attaque            | Brouillon                                  | Version securisee                                   |
|----------------------|--------------------|--------------------------------------------|-----------------------------------------------------|
| 1 HTTPS              | espion             | cle `admin` + dossier lus en clair         | uniquement des octets TLS chiffres                  |
| 2 Cle d'API          | dictionnaire       | cle trouvee en **11 essais** (`admin`)     | 14 essais -> 14x 401, echec                         |
| 3 Secrets            | docker history     | `printenv API_KEY` = `k3y-ex3mple-2026`    | aucune cle dans l'image ni l'historique             |
| 4 Validation         | entrees piegees    | 3x 200 absurdes + 3x 500 (plante)          | 6x 422, refus avant le modele                       |
| 5 Limite de debit    | 100 requetes       | 100x 200 (aucune limite)                   | ~54x 200 puis 46x 429                               |
| 6 Erreurs discretes  | montant = abc      | 500 avec 7578 car. (chemin, code, libs)    | 422 (151 car.), aucune trace ; corrige -> 21 car.   |
| 7 Sans privileges    | touch dans models/ | `whoami`=root, faux modele depose          | `whoami`=app, `Permission denied`                   |
| 8 Journal            | lecture des logs   | journalise cle + dossier client            | id/version/proba/duree ; 401/422/429 tracent l'attaque |

## Qui assure quoi (code vs deploiement)
- **Assure par le code de l'API** : 2 cle d'API (`APIKeyHeader` + `compare_digest`), 4 validation (schema `Transaction`, bornes `Field`, `extra="forbid"`), 5 limite de debit (`limiter_debit`), 6 erreurs discretes (pas de `debug=True`), 8 journal sans donnees personnelles.
- **Assure par la facon de deployer** : 1 HTTPS (uvicorn `--ssl-*` ou passerelle Nginx devant), 3 secrets (cle dans `.env` / `--env-file`, `.gitignore`/`.dockerignore`, jamais dans l'image), 7 conteneur sans privileges (`useradd` + `USER app` dans le Dockerfile).
