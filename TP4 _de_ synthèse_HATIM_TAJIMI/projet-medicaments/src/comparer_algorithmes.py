import time, yaml, mlflow
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.svm import SVC
from sklearn.naive_bayes import GaussianNB
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import f1_score, precision_score, recall_score
from variables import lire_brut, construire_variables, ALGOS_A_ECHELLE

p = yaml.safe_load(open('params.yaml'))
df = lire_brut(p['donnees']['fichier'])
X, y = construire_variables(df)
Xtr, Xte, ytr, yte = train_test_split(
    X, y, test_size=p['preparation']['test_size'], random_state=p['preparation']['random_state'])

# 7 algorithmes, 7 familles differentes (RandomForest et LightGBM sont interdits par l'enonce)
ALGOS = {
    'logreg': LogisticRegression(max_iter=1000),                                       # modele lineaire
    'knn': KNeighborsClassifier(n_neighbors=15),                                        # plus proches voisins
    'arbre_decision': DecisionTreeClassifier(max_depth=8, random_state=42),             # arbre seul
    'hist_gradient_boosting': HistGradientBoostingClassifier(                           # boosting de gradient
        max_iter=300, max_depth=6, learning_rate=0.08, random_state=42),
    'bayes_naif': GaussianNB(),                                                         # bayesien naif
    'svm': SVC(kernel='rbf', C=1.0),                                                    # machine a vecteurs de support
    'reseau_neurones': MLPClassifier(hidden_layer_sizes=(32, 16),                       # reseau de neurones simple
                                      max_iter=500, random_state=42),
}

mlflow.set_tracking_uri('http://127.0.0.1:5003')
mlflow.set_experiment('medicaments-exploration')

for nom, modele in ALGOS.items():
    m = make_pipeline(StandardScaler(), modele) if nom in ALGOS_A_ECHELLE else modele  # pas de fuite : scaler dans le pipeline
    with mlflow.start_run(run_name=nom):
        debut = time.time()
        m.fit(Xtr, ytr)
        duree = time.time() - debut
        pred = m.predict(Xte)
        f1, prec, rec = f1_score(yte, pred), precision_score(yte, pred), recall_score(yte, pred)
        mlflow.log_params({'algorithme': nom, 'nb_variables': Xtr.shape[1]})
        mlflow.log_metrics({'f1': f1, 'precision': prec, 'recall': rec, 'duree_s': round(duree, 4)})
        mlflow.set_tags({'jeu_de_donnees': 'ref-des-medicaments-cnops-2014', 'source': 'data.gov.ma - CNOPS'})
        print(f'{nom:25s} F1={f1:.4f}  precision={prec:.4f}  rappel={rec:.4f}  duree={duree:.2f}s')
