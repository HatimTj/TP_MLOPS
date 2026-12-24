import os, yaml
from sklearn.model_selection import train_test_split
from variables import lire_brut, construire_variables

p = yaml.safe_load(open('params.yaml'))
df = lire_brut(p['donnees']['fichier'])
X, y = construire_variables(df)
d = X.copy(); d['cible'] = y

tr, te = train_test_split(d, test_size=p['preparation']['test_size'],
                           random_state=p['preparation']['random_state'])
os.makedirs('data/prepare', exist_ok=True)
tr.to_csv('data/prepare/train.csv', index=False)
te.to_csv('data/prepare/test.csv', index=False)
print('preparation :', len(tr), 'lignes train /', len(te), 'lignes test')
