# TP 7 — Synthèse comparative : Prefect, Node-RED et une chaîne d'intégration continue

Étudiant : Hatim Tajimi — EMSI 5ᵉ année — module Déploiement d'applications intelligentes (MLOps)

| | **Prefect** (orchestrateur) | **Node-RED** (automatisation low-code) | **Chaîne CI** (GitHub Actions, GitLab CI) |
|---|---|---|---|
| Ce qui déclenche l'exécution | une planification (cron `0 6 * * 1`), un appel d'API, ou un déclenchement manuel | un **événement** : clic sur un bouton, minuterie, message entrant, **erreur** d'un nœud | un **événement du dépôt** : `push`, *pull request*, étiquette, planification |
| Ce qui est exécuté | du **code Python** organisé en tâches (`@flow`, `@task`) | des **nœuds reliés à la souris**, sans code (ou un peu de JSONata) | des **commandes** décrites dans un fichier YAML (lint, tests, build, publication d'image) |
| Qui peut la modifier | un développeur Python, via une revue de code et un commit | **toute personne ayant accès à l'éditeur** sur le port 1880 : aucune revue, aucune trace d'auteur | un développeur, via une *pull request* sur le fichier de workflow |
| Ce qui se passe en cas d'échec | état `Failed` dans l'interface, journaux par tâche, **réessais automatiques** (`retries=2, retry_delay_seconds=10`), relance possible | un nœud `catch` intercepte l'erreur et la route vers une branche dédiée ; sinon **l'erreur passe inaperçue** (incident de l'étape 8) | le *job* est rouge, le commit est marqué, l'auteur est notifié, la fusion peut être bloquée |
| Comment on la versionne | naturellement : c'est du code dans Git (`flow_mlops.py`) | **mal** : le flux vit dans `~/.node-red/flows.json` ; il faut penser à l'exporter et à le commiter | nativement : le fichier YAML est **dans** le dépôt, versionné avec le code qu'il teste |
| Observabilité | tableau de bord, états, durées, journaux par tâche, historique des exécutions | barre *Debug* en direct, statut sous les nœuds ; aucun historique sans écriture de fichier | historique complet par commit, artefacts, journaux |
| Tâche pour laquelle il est adapté | **traitements récurrents et longs** : réentraînement, calcul de métriques, chargement de données | **branchements et réactions** : déclencher, surveiller, alerter, relier deux systèmes | **valider le code** : tests, qualité, construction et publication d'images |

## Conclusion

Prefect **exécute et surveille des traitements** récurrents écrits en Python ; Node-RED **branche
ces traitements sur des événements** sans écrire de code ; une chaîne CI **valide le code** à
chaque modification. Les trois sont complémentaires : dans une chaîne MLOps complète, la CI
garantit que le code du pipeline est correct, Prefect l'exécute et le surveille selon un
calendrier, Node-RED donne aux profils métier un bouton de déclenchement et une sonde de
surveillance.

Mesures de référence de ce TP : flow `reentrainement-fraude` en 4 tâches
(`rejouer_pipeline` → `lire_metriques` → `valider` → `notifier`), seuil `validation.seuil_f1 = 0.82`
lu dans `params.yaml`, work-pool `pool-tp` de type `process`, 4 exécutions terminées en
`Completed()` avec « F1 0.8306 >= 0.82 : modele accepte » (voir `worker.log`), flux 1 Node-RED
déployé et appelant l'API Prefect `create_flow_run`.
