# Captures d'écran du TP 9

Les deux captures demandées, prises sur l'interface Swagger (`/docs`) de l'API en exécutant
réellement la requête du fil rouge `{"montant": 1800, "anciennete": 30, "freq_24h": 4, "nuit": 1}`.

| Fichier | Étape | Adresse appelée | `probabilite` | `hote` |
|---|---|---|---|---|
| `etape07-docker.png` | 7 — conteneur Docker | `http://localhost:8000/predict` | `0.8899` | `a5dc01d08b3d` (identifiant de conteneur) |
| `etape14-kubernetes.png` | 14 — pod Kubernetes | `http://localhost:8080/predict` (port-forward du Service) | `0.8899` | `fraude-api-7b597b698c-wn56q` (nom de pod) |

Même probabilité dans les deux environnements : seul le champ `hote` change.
