import yaml, pandas as pd
from variables import lire_brut

p = yaml.safe_load(open('params.yaml'))['donnees']
df = lire_brut(p['fichier'])

print('Dimensions :', df.shape)
print('\nColonnes :', list(df.columns))
print('\nValeurs manquantes par colonne :')
print(df.isna().sum()[df.isna().sum() > 0])
print('\nRepartition de la cible (PRINCEPS_GENERIQUE) :')
print(df['PRINCEPS_GENERIQUE'].value_counts())
print('\nRepartition des taux de remboursement :')
print(df['TAUX_REMBOURSEMENT'].value_counts())

ppv = pd.to_numeric(
    df['PPV'].astype(str).str.strip().str.replace(' ', '', regex=False)
    .str.replace(',', '.', regex=False).replace('-', '0'), errors='coerce').fillna(0.0)
print('\nStatistiques du prix public (PPV, DH) :')
print(ppv.describe().round(2))
print('\nNombre de molecules (DCI1) differentes :', df['DCI1'].nunique())
