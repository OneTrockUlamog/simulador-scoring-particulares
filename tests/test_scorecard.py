import json
from pathlib import Path

import numpy as np
import pytest

from scoring.datos import EXCLUIDAS, VARIABLES, agrupar, cargar, tramos
from scoring.scorecard import RATINGS, Scorecard, ajustar_pd, rating, score_a_pd
from scoring.validacion import gini, ks, psi

RAIZ = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def ajuste():
    df, y = cargar()
    X = agrupar(df)
    return X, y, Scorecard().fit(X, y)


def test_datos_completos(ajuste):
    X, y, _ = ajuste
    assert len(X) == 1000 and y.sum() == 300
    for c in X:
        assert set(X[c]) == set(tramos(c))


def test_ninguna_variable_excluida_entra_en_el_modelo():
    usadas = {v["columna"] for v in VARIABLES.values()}
    assert not usadas & set(EXCLUIDAS)
    assert len(usadas) + len(EXCLUIDAS) == 20


def test_coeficientes_con_signo_correcto(ajuste):
    assert all(b < 0 for b in ajuste[2].coef.values())


def test_redondear_los_puntos_apenas_cambia_la_pd(ajuste):
    X, _, m = ajuste
    exacta = m.modelo.predict_proba(m._woe(X))[:, 1]
    assert np.abs(exacta - m.pd_(X)).max() < 0.02


def test_50_puntos_duplican_los_odds():
    p1, p2 = score_a_pd(550), score_a_pd(600)
    assert (1 - p2) / p2 == pytest.approx(2 * (1 - p1) / p1)
    assert (1 - p2) / p2 == pytest.approx(10)


def test_rating():
    assert [rating(s) for s in (700, 590, 589, 500, 459)] == ["A", "A", "B", "C", "E"]
    assert [r for r, _ in RATINGS] == list("ABCDE")


def test_ajuste_a_la_cartera():
    assert ajustar_pd(0.3, 0.3, 0.05) == pytest.approx(0.05)
    assert ajustar_pd(0.2, 0.3, 0.3) == pytest.approx(0.2)


def test_metricas():
    y, p = np.array([0, 0, 1, 1]), np.array([0.1, 0.2, 0.8, 0.9])
    assert gini(y, p) == 1 and ks(y, p) == 1
    x = np.arange(100.0)
    assert psi(x, x) == pytest.approx(0)


def test_impago_sube_al_empeorar_el_rating():
    modelo = json.loads((RAIZ / "informes" / "modelo.json").read_text(encoding="utf-8"))
    tasas = [r["impago"] for r in modelo["ratings"]]
    assert tasas == sorted(tasas)
