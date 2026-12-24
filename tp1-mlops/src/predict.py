"""Etape 6 - recharge le modele par son ALIAS, sans connaitre ni chemin ni version.

Correction par rapport a l'enonce : 'montant' doit etre un FLOAT.
La signature du modele, deduite par autolog du CSV d'entrainement, declare
montant: double. Ecrire 8500 (int64) fait echouer la validation de schema avec
"Can not safely convert int64 to float64". On ecrit donc 8500.0.
"""
import mlflow, pandas as pd

mlflow.set_tracking_uri('http://127.0.0.1:5000')
m = mlflow.pyfunc.load_model('models:/fraude-tp1@production')   # chargement par ALIAS
X = pd.DataFrame([{'montant': 8500.0,   # float : conforme a la signature du modele
                   'anciennete': 3, 'freq_24h': 9, 'nuit': 1}])
print('prediction :', m.predict(X))
