import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from variables import VARIABLES, construire_variables, variables_pour  # noqa: E402
from ingerer import annee_de, cle, nombre  # noqa: E402


def table():
    lignes = []
    for d, base in [("A", 100.0), ("B", 50.0)]:
        for i, a in enumerate(range(2012, 2018)):
            lignes.append((d, a, base * 1.1 ** i, 10.0 + i))
    return pd.DataFrame(lignes, columns=["destination", "annee", "nuitees", "lits"])


def test_colonnes():
    v = construire_variables(table())
    assert v.columns.is_unique and set(VARIABLES) <= set(v.columns)


def test_cible_est_l_annee_suivante():
    v = construire_variables(table())
    a = v[(v.destination == "A") & (v.annee == 2014)].iloc[0]
    assert a.nuitees_suivantes == pytest.approx(100 * 1.1 ** 3)
    assert a.cible == pytest.approx(np.log(1.1))


def test_aucune_variable_ne_voit_le_futur():
    t = table()
    base = construire_variables(t)
    t.loc[t.annee >= 2016, ["nuitees", "lits"]] *= 7   # on change le futur
    modif = construire_variables(t)
    passe = base.annee <= 2014                          # 2015 a pour cible 2016 : seule la cible change
    pd.testing.assert_frame_equal(base.loc[passe, VARIABLES], modif.loc[passe, VARIABLES])


def test_annee_manquante_pas_de_croissance_fausse():
    t = table()
    t = t[~((t.destination == "A") & (t.annee == 2014))]
    v = construire_variables(t)
    assert np.isnan(v[(v.destination == "A") & (v.annee == 2015)].croissance_1.iloc[0])
    assert np.isnan(v[(v.destination == "A") & (v.annee == 2013)].cible.iloc[0])


def test_simulation_lits_ne_change_que_la_capacite():
    t = table()
    a = variables_pour(t, "A", 2017)
    b = variables_pour(t, "A", 2017, lits_supplementaires=5)
    assert b.log_lits.iloc[0] > a.log_lits.iloc[0] and b.log_nuitees.iloc[0] == a.log_nuitees.iloc[0]


def test_prevision_impossible():
    with pytest.raises(ValueError):
        variables_pour(table(), "A", 2030)


@pytest.mark.parametrize("v,attendu", [(2012, 2012), ("2019", 2019), (2015.0, 2015), ("2019*", 2019),
                                       ("2020 (p)", 2020), ("Var 20/19 (%)", None), (12.5, None),
                                       ("Total", None)])
def test_annee(v, attendu):
    assert annee_de(v) == attendu


def test_cle():
    assert cle(" Fès ") == cle("Fes") == "fes" and cle("Laâyoune") == "laayoune"
    assert cle("Agadir+Taghazout") == cle("Agadir-Taghazout")   # cas reel des fichiers MTAESS


@pytest.mark.parametrize("v,attendu", [(1234, 1234.0), ("12 345", 12345.0), ("12\u00a0345", 12345.0),
                                       ("1234,5", 1234.5)])
def test_nombre(v, attendu):
    assert nombre(v) == attendu


def test_nombre_vide():
    assert np.isnan(nombre("-")) and np.isnan(nombre("n.d."))