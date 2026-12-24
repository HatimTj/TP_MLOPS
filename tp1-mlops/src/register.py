"""Etape 5 - enregistre la MEILLEURE execution dans le registre et pose l'alias.
Version corrigee : le Run ID n'est plus colle a la main, il est retrouve
automatiquement en triant les executions de l'experimentation par f1_test.
"""
import mlflow
from mlflow import MlflowClient

mlflow.set_tracking_uri('http://127.0.0.1:5000')
client = MlflowClient()

exp = client.get_experiment_by_name('tp1-decouverte')
best = client.search_runs(
    experiment_ids=[exp.experiment_id],
    order_by=['metrics.f1_test DESC'],       # la meilleure d'abord
    max_results=1,
)[0]
RUN_ID = best.info.run_id
print('meilleure execution :', best.data.tags.get('mlflow.runName'),
      '| f1_test =', round(best.data.metrics['f1_test'], 4), '| run_id =', RUN_ID)

mv = mlflow.register_model(f'runs:/{RUN_ID}/model', 'fraude-tp1')
client.set_registered_model_alias('fraude-tp1', 'production', mv.version)
print('version', mv.version, 'promue en production')
