import subprocess, json, yaml, joblib, pandas as pd, mlflow, mlflow.sklearn

P = yaml.safe_load(open('params.yaml'))
mlflow.set_tracking_uri('http://127.0.0.1:5003')
mlflow.set_experiment('medicaments-pipeline')

with mlflow.start_run(run_name='pipeline'):                      # execution parente
    for etape in ['preparer', 'entrainer', 'evaluer']:
        with mlflow.start_run(run_name=etape, nested=True):      # execution enfant
            subprocess.run(['python', f'src/{etape}.py'], check=True)

    mets = json.load(open('reports/metrics.json'))
    nom_modele = P['entrainement']['modele']
    mlflow.log_params({'modele': nom_modele, **P['preparation']})
    mlflow.log_metrics(mets)
    mlflow.log_artifact('reports/confusion.png')

    seuil = P['validation']['seuil_f1']
    if mets['f1'] >= seuil:                                       # regle de validation
        modele = joblib.load('models/model.pkl')
        Xte = pd.read_csv('data/prepare/test.csv').drop(columns='cible')
        mlflow.sklearn.log_model(
            modele, name='model', input_example=Xte[:3],
            registered_model_name='medicament-generique',
            skops_trusted_types=['sklearn.tree._tree.Tree',
                                  'sklearn.ensemble._hist_gradient_boosting.predictor.TreePredictor'])
        print(f"modele accepte (F1 {mets['f1']} >= {seuil}) et enregistre")
    else:
        mlflow.set_tag('statut', 'refuse')
        raise SystemExit(f"modele refuse : F1 {mets['f1']} < seuil {seuil}")
