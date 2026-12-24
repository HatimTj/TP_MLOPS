"""Fonction unique de preparation, partagee par l'exploration, la comparaison et le pipeline."""
import pandas as pd

VARIABLES = ['DOSAGE1', 'PPV', 'PH', 'PRIX_BR', 'TAUX_REMBOURSEMENT',
             'dosage_manquant', 'nb_presentations_dci', 'ppv_relatif_dci', 'ecart_ppv_ph']
ALGOS_A_ECHELLE = {'logreg', 'knn', 'svm', 'reseau_neurones'}  # sensibles a l'echelle des variables


def lire_brut(chemin):
    if str(chemin).endswith('.xlsx'):
        return pd.read_excel(chemin, engine='openpyxl')
    return pd.read_csv(chemin, sep=';', encoding='latin-1')   # export CSV en ISO-8859-1 (ex. UNITE_DOSAGE1 = "µG")


def _prix_en_nombre(colonne):
    # " 2 882,00   " -> 2882.0 ; " -     " (prix nul) -> 0.0
    s = colonne.astype(str).str.strip().str.replace(' ', '', regex=False)
    s = s.str.replace(',', '.', regex=False).replace('-', '0')
    return pd.to_numeric(s, errors='coerce').fillna(0.0)


def construire_variables(df):
    """Transforme le tableau brut (12 colonnes CNOPS) en variables numeriques + cible."""
    d = df.copy()
    d['PPV'] = _prix_en_nombre(d['PPV'])
    d['PH'] = _prix_en_nombre(d['PH'])
    d['PRIX_BR'] = _prix_en_nombre(d['PRIX_BR'])
    d['TAUX_REMBOURSEMENT'] = pd.to_numeric(
        d['TAUX_REMBOURSEMENT'].astype(str).str.rstrip('%'), errors='coerce').fillna(0.0) / 100.0

    dosage = pd.to_numeric(d['DOSAGE1'], errors='coerce')     # valeurs manquantes ou non numeriques -> NaN
    d['dosage_manquant'] = dosage.isna().astype(int)          # variable construite 1
    d['DOSAGE1'] = dosage.fillna(dosage.median())

    # variable construite 2 : combien de presentations partagent la meme molecule (DCI1)
    # un generique n'existe que parce que d'autres laboratoires vendent deja la molecule
    d['nb_presentations_dci'] = d.groupby('DCI1')['CODE'].transform('count')

    # variable construite 3 : prix public rapporte au prix median de sa molecule (un generique est en general moins cher)
    med_ppv_dci = d.groupby('DCI1')['PPV'].transform('median')
    d['ppv_relatif_dci'] = d['PPV'] / (med_ppv_dci + 1e-6)     # +epsilon : certains PPV de groupe sont a 0

    # variable construite 4 : ecart entre prix public et prix hopital
    d['ecart_ppv_ph'] = d['PPV'] - d['PH']

    X = d[VARIABLES].astype(float)
    y = (d['PRINCEPS_GENERIQUE'].astype(str).str.strip() == 'G').astype(int)  # generique = 1, princeps = 0
    return X, y
