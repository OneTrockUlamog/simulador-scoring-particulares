"""Scorecard clásica: WoE + regresión logística + escala de puntos."""
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

# Escala: 600 puntos equivalen a 10 buenos por cada malo,
# y cada 50 puntos más duplican esa proporción.
PUNTOS_BASE, ODDS_BASE, PDO = 600, 10, 50
FACTOR = PDO / np.log(2)
DESPLAZAMIENTO = PUNTOS_BASE - FACTOR * np.log(ODDS_BASE)

# Rating: puntuación mínima de cada nivel.
RATINGS = [("A", 590), ("B", 540), ("C", 500), ("D", 460), ("E", -np.inf)]


def tabla_woe(x, y):
    """WoE e IV por tramo. WoE positivo = menos riesgo que la media."""
    t = pd.DataFrame({"x": x, "y": y}).groupby("x")["y"].agg(["size", "sum"])
    malos, buenos = t["sum"], t["size"] - t["sum"]
    # El 0,5 evita dividir entre cero en tramos pequeños.
    p_buenos = (buenos + 0.5) / (buenos.sum() + 0.5 * len(t))
    p_malos = (malos + 0.5) / (malos.sum() + 0.5 * len(t))
    woe = np.log(p_buenos / p_malos)
    return pd.DataFrame({
        "n": t["size"], "tasa_impago": malos / t["size"],
        "woe": woe, "iv": (p_buenos - p_malos) * woe,
    })


class Scorecard:
    def fit(self, X, y):
        self.tablas = {c: tabla_woe(X[c], y) for c in X}
        self.iv = {c: t["iv"].sum() for c, t in self.tablas.items()}
        # C alto: regularización mínima, para que los pesos sean interpretables.
        self.modelo = LogisticRegression(C=100, max_iter=1000).fit(self._woe(X), y)
        self.coef = dict(zip(X.columns, self.modelo.coef_[0]))
        self.intercepto = float(self.modelo.intercept_[0])
        n = len(self.coef)
        # score = desplazamiento + factor * ln(odds de pagar)
        # Los puntos se redondean: la puntuación se puede sumar a mano.
        self.puntos = {
            c: ((DESPLAZAMIENTO - FACTOR * self.intercepto) / n
                - FACTOR * self.coef[c] * t["woe"]).round().astype(int)
            for c, t in self.tablas.items()
        }
        return self

    def _woe(self, X):
        # Un tramo que no aparece al entrenar recibe WoE 0 (riesgo medio).
        return pd.DataFrame({
            c: X[c].map(t["woe"]).fillna(0).astype(float)
            for c, t in self.tablas.items()
        })

    def score(self, X):
        """Suma de puntos. Un tramo no visto al entrenar recibe la media de su variable."""
        return sum(
            X[c].map(p).fillna(p.mean()).astype(float) for c, p in self.puntos.items()
        ).to_numpy()

    def pd_(self, X):
        return score_a_pd(self.score(X))


def score_a_pd(score):
    """Probabilidad de impago en la muestra que corresponde a una puntuación."""
    return 1 / (1 + np.exp((np.asarray(score) - DESPLAZAMIENTO) / FACTOR))


def rating(score):
    return next(r for r, minimo in RATINGS if score >= minimo)


def ajustar_pd(p, tasa_muestra, tasa_cartera):
    """Lleva la PD de la muestra (con impagos sobrerrepresentados) a otra tasa media."""
    logit = np.log(p / (1 - p))
    logit += np.log(tasa_cartera / (1 - tasa_cartera))
    logit -= np.log(tasa_muestra / (1 - tasa_muestra))
    return 1 / (1 + np.exp(-logit))
