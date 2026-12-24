"""Catalogue des algorithmes compares (un nom -> un modele scikit-learn de REGRESSION).

La cible est la croissance des nuitees N -> N+1 (en log). Peu de lignes
(destinations x annees) : modeles volontairement simples et peu profonds.

La variable croissance_2 est absente la premiere annee de chaque historique :
- arbre, foret et HistGradientBoosting acceptent nativement les NaN ;
- ridge recoit une imputation par la mediane APPRISE SUR LE TRAIN (pas de fuite),
  puis une mise a l'echelle (log_lits ~ 10 contre occupation ~ 0.4).
"""
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeRegressor

# Types autorises a la deserialisation du modele journalise dans MLflow (securite skops).
TYPES_APPROUVES = ["numpy.dtype", "sklearn.tree._tree.Tree",
                   "sklearn.ensemble._hist_gradient_boosting.predictor.TreePredictor"]


def construire_modele(nom, **hp):
    """Rend un modele scikit-learn pret a .fit(). `hp` vient de params.yaml."""
    if nom == "ridge":
        return make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), Ridge(**hp))
    if nom == "arbre_decision":
        return DecisionTreeRegressor(random_state=42, **hp)
    if nom == "foret_aleatoire":
        return RandomForestRegressor(random_state=42, n_jobs=-1, **hp)
    if nom == "hist_gradient_boosting":
        return HistGradientBoostingRegressor(random_state=42, **hp)
    raise ValueError(f"algorithme inconnu : {nom}")
