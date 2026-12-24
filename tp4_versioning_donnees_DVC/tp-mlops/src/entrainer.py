import os, yaml, numpy as np, pandas as pd, joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, TunedThresholdClassifierCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler
p = yaml.safe_load(open('params.yaml'))['entrainement']
tr = pd.read_csv('data/prepare/train.csv')                # entree : sortie de l'etape 1
X, y = tr.drop(columns='fraude'), tr['fraude']
if p['modele'] == 'random_forest':                        # modele de base de l'enonce
    m = RandomForestClassifier(n_estimators=p['n_estimators'],
                               max_depth=p['max_depth'], random_state=42)
elif p['modele'] == 'logreg_log':                         # defi 1 : la regle du TP 1 est lineaire en log10(montant)
    log_montant = ColumnTransformer([('log', FunctionTransformer(np.log10), ['montant'])],
                                    remainder='passthrough')
    m = TunedThresholdClassifierCV(                       # seuil qui maximise le F1, choisi par CV sur le train seul
        make_pipeline(log_montant, StandardScaler(), LogisticRegression(max_iter=1000)),
        scoring='f1', cv=StratifiedKFold(p['cv'], shuffle=True, random_state=42))
else:
    raise SystemExit(f"modele inconnu : {p['modele']}")
m.fit(X, y)
os.makedirs('models', exist_ok=True)
joblib.dump(m, 'models/model.pkl')                        # sortie : l'artefact modele
print('entrainement : modele ecrit dans models/model.pkl')
