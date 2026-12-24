import yaml, joblib, pandas as pd
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import HistGradientBoostingClassifier

p = yaml.safe_load(open('params.yaml'))['entrainement']
tr = pd.read_csv('data/prepare/train.csv')             # entree : sortie de l'etape 1
X, y = tr.drop(columns='cible'), tr['cible']

nom = p['modele']
if nom == 'hist_gb':                                    # notre meilleur reglage : boosting de gradient
    c = p['hist_gb']
    m = HistGradientBoostingClassifier(max_iter=c['max_iter'], max_depth=c['max_depth'],
                                        learning_rate=c['learning_rate'], random_state=42)
elif nom == 'hist_gb_simple':                            # meme famille, reglage nettement plus leger (phase D, 2e version)
    c = p['hist_gb_simple']
    m = HistGradientBoostingClassifier(max_iter=c['max_iter'], max_depth=c['max_depth'],
                                        learning_rate=c['learning_rate'], random_state=42)
elif nom == 'arbre_simple':                              # volontairement faible : pour demontrer le refus (phase C.5)
    m = DecisionTreeClassifier(max_depth=p['arbre_simple']['max_depth'], random_state=42)
else:
    raise SystemExit(f"modele inconnu : {nom}")

m.fit(X, y)
joblib.dump(m, 'models/model.pkl')                       # sortie : l'artefact modele
print('entrainement :', nom, '- modele ecrit dans models/model.pkl')
