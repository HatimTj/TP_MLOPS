| Critere               | Manuel (TP 3) | H2O AutoML                     | FLAML         |
|------------------------|---------------|---------------------------------|---------------|
| F1 sur le jeu test     | 0.8669        | 0.8561                          | 0.8359        |
| Modele retenu          | foret 300     | StackedEnsemble_AllModels       | LightGBM      |
| Latence mediane        | ...           | 265.1 ms                        | 11.8 ms       |
| Latence p95            | ...           | 476.1 ms                        | 19.7 ms       |
| Taille du modele       | 2.4 Mo        | 4.5 Mo                          | 72 Ko         |
| Dependances en prod    | Python        | Python + Java + serveur H2O     | Python        |
| Explicabilite          | directe (foret unique, feature_importances_) | faible : ensemble de 10+ modeles combines par un meta-modele, decision difficile a retracer | directe (un seul LightGBM, feature_importance native) |

Observations :
- H2O a trouve un score legerement inferieur au reglage manuel du TP3, mais tres proche
  (ecart ~0.011 de F1) pour un cout de developpement quasi nul.
- FLAML est environ 22 fois plus rapide que H2O sur cette machine (11.8 ms vs 265.1 ms
  en mediane), pour un F1 un peu plus bas. Ecart attendu par le TP : facteur ~50, mais
  l'ordre de grandeur (un gain massif) est confirme.
- Panne controlee (etape 7) : un redemarrage du serveur H2O fait perdre le modele en
  memoire. Le point de terminaison H2O repond alors 400 avec
  `H2OKeyNotFoundArgumentException: Object '...' not found in function: predict`.
  Il faut relancer `mlflow models serve` pour que le modele soit recharge dans le
  nouveau serveur H2O. Le point de terminaison FLAML (port 8101), lui, n'a jamais ete
  affecte : le modele est un simple fichier serialise, autonome.
- Pour un paiement en temps reel, FLAML est le choix raisonnable : latence compatible
  avec un appel synchrone, pas de dependance a un serveur Java externe a surveiller.
