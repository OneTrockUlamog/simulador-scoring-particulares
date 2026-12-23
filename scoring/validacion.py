"""Métricas habituales para validar un modelo de scoring."""
import numpy as np
from sklearn.metrics import roc_auc_score, roc_curve


def gini(y, p):
    return 2 * roc_auc_score(y, p) - 1


def ks(y, p):
    """Máxima distancia entre las distribuciones acumuladas de malos y buenos."""
    fpr, tpr, _ = roc_curve(y, p)
    return float(np.max(tpr - fpr))


def psi(esperado, observado, n=5):
    """Estabilidad de la distribución. Por debajo de 0,10 se considera estable."""
    cortes = np.quantile(esperado, np.linspace(0, 1, n + 1))[1:-1]
    a = np.bincount(np.digitize(esperado, cortes), minlength=n) / len(esperado)
    b = np.bincount(np.digitize(observado, cortes), minlength=n) / len(observado)
    a, b = np.clip(a, 1e-4, None), np.clip(b, 1e-4, None)
    return float(np.sum((b - a) * np.log(b / a)))


def intervalo_gini(y, p, repeticiones=2000, semilla=42):
    """Intervalo de confianza del 95 % por bootstrap."""
    rng, y, p = np.random.default_rng(semilla), np.asarray(y), np.asarray(p)
    valores = []
    while len(valores) < repeticiones:
        i = rng.integers(0, len(y), len(y))
        if 0 < y[i].sum() < len(i):
            valores.append(gini(y[i], p[i]))
    return tuple(float(v) for v in np.quantile(valores, [0.025, 0.975]))
