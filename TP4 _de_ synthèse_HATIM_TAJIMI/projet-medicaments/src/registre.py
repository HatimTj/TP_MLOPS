from mlflow import MlflowClient
import mlflow, pandas as pd

mlflow.set_tracking_uri('http://127.0.0.1:5003')
c = MlflowClient()
nom = 'medicament-generique'

# etape 1 : lister les versions avec leur F1 (lu sur le run qui les a produites)
versions = c.search_model_versions(f"name='{nom}'")
lignes = [(int(v.version), c.get_run(v.run_id).data.metrics.get('f1'), v.version) for v in versions]
lignes.sort(key=lambda t: t[1], reverse=True)
print('Versions au registre (F1 decroissant) :')
for version, f1, _ in lignes:
    print(f'  version {version} - F1 {f1}')

meilleure, autre = lignes[0][0], lignes[1][0]

# etape 2 : alias production/staging + description de la version en production
c.set_registered_model_alias(nom, 'production', meilleure)
c.set_registered_model_alias(nom, 'staging', autre)
c.update_model_version(nom, meilleure, description='meilleur F1 mesure sur le jeu de test, validee pour la production')
for a in ['staging', 'production']:
    v = c.get_model_version_by_alias(nom, a)
    print(a, '-> version', v.version)

# etape 3 : prediction pour deux medicaments reels, via l'alias (le code ne depend jamais du numero de version)
exemples = pd.DataFrame([
    {'DOSAGE1': 5.0, 'PPV': 36.2, 'PH': 22.6, 'PRIX_BR': 36.2, 'TAUX_REMBOURSEMENT': 0.7,
     'dosage_manquant': 0.0, 'nb_presentations_dci': 14.0, 'ppv_relatif_dci': 1.1003, 'ecart_ppv_ph': 13.6},
    {'DOSAGE1': 40.0, 'PPV': 239.0, 'PH': 0.0, 'PRIX_BR': 239.0, 'TAUX_REMBOURSEMENT': 0.7,
     'dosage_manquant': 1.0, 'nb_presentations_dci': 4.0, 'ppv_relatif_dci': 1.2010, 'ecart_ppv_ph': 239.0},
], index=['BENCLAMID (generique reel)', 'PRETERAX (princeps reel)'])
print('servi (production) :', mlflow.pyfunc.load_model(f'models:/{nom}@production').predict(exemples))

# etape 4 : simulation d'une promotion puis d'un retour arriere
c.set_registered_model_alias(nom, 'production', autre)            # promotion de la candidate
print('servi (apres promotion de la v' + str(autre) + ') :',
      mlflow.pyfunc.load_model(f'models:/{nom}@production').predict(exemples))
c.set_registered_model_alias(nom, 'production', meilleure)         # retour arriere immediat
print('servi (apres retour arriere sur la v' + str(meilleure) + ') :',
      mlflow.pyfunc.load_model(f'models:/{nom}@production').predict(exemples))
