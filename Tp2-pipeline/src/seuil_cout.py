import joblib, numpy as np, pandas as pd
from sklearn.metrics import confusion_matrix
COUT_FN, COUT_FP = 1000, 50          # fraude manquee / fausse alerte, en MAD
te = pd.read_csv('data/prepare/test.csv')
m = joblib.load('models/model.pkl')
proba = m.predict_proba(te.drop(columns='fraude'))[:, 1]    # probabilite de fraude
def cout(seuil):
    tn, fp, fn, tp = confusion_matrix(te['fraude'], (proba >= seuil).astype(int)).ravel()
    return int(COUT_FN * fn + COUT_FP * fp), int(fn), int(fp)
print('seuil 0.50 :', cout(0.50))
seuils = np.round(np.arange(0.05, 0.96, 0.01), 2)          # 0.05 -> 0.95 par pas de 0.01
best = min(seuils, key=lambda s: cout(s)[0])               # premier seuil au cout minimal
c, fn, fp = cout(best)
c50, fn50, fp50 = cout(0.50)
print(f'meilleur seuil {best:.2f} : cout {c} MAD | {fn} fraudes manquees | {fp} fausses alertes')
print(f'economie : {c50 - c} MAD ({(c50 - c) / c50:.0%}) | '
      f'fausses alertes : {fp50} -> {fp} ({fp - fp50:+d})')
