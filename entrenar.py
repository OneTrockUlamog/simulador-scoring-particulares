"""Entrena la scorecard, la valida y genera el simulador web.

Uso:  python entrenar.py
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import roc_curve
from sklearn.model_selection import RepeatedStratifiedKFold, StratifiedKFold, train_test_split

from scoring.datos import EXCLUIDAS, VARIABLES, agrupar, cargar, tramos
from scoring.scorecard import DESPLAZAMIENTO, FACTOR, RATINGS, Scorecard, rating
from scoring.validacion import gini, intervalo_gini, ks, psi

RAIZ, SEMILLA = Path(__file__).resolve().parent, 42


def main():
    df, y = cargar()
    X = agrupar(df)
    i_tr, i_te = train_test_split(X.index, test_size=0.3, stratify=y, random_state=SEMILLA)
    m = Scorecard().fit(X.loc[i_tr], y[i_tr])

    # Con WoE, todos los coeficientes deben ser negativos: más WoE, menos impago.
    malos = [c for c, b in m.coef.items() if b >= 0]
    if malos:
        raise ValueError(f"Coeficientes con signo incorrecto: {malos}")

    p_tr, p_te = m.pd_(X.loc[i_tr]), m.pd_(X.loc[i_te])
    s_tr, s_te = m.score(X.loc[i_tr]), m.score(X.loc[i_te])

    # Validación cruzada repetida: con 1.000 filas, un solo reparto engaña.
    # El bosque aleatorio usa TODAS las variables, incluidas las excluidas.
    dummies = pd.get_dummies(df.drop(columns="credit_risk")).astype(float)
    cv, cv_rf = [], []
    for a, b in RepeatedStratifiedKFold(n_splits=5, n_repeats=10, random_state=SEMILLA).split(X, y):
        cv.append(gini(y.iloc[b], Scorecard().fit(X.iloc[a], y.iloc[a]).pd_(X.iloc[b])))
        rf = RandomForestClassifier(300, min_samples_leaf=5, random_state=SEMILLA, n_jobs=-1)
        rf.fit(dummies.iloc[a], y.iloc[a])
        cv_rf.append(gini(y.iloc[b], rf.predict_proba(dummies.iloc[b])[:, 1]))

    # Puntuaciones fuera de muestra de las 1.000 solicitudes, para el punto de corte.
    fuera = np.zeros(len(X))
    for a, b in StratifiedKFold(5, shuffle=True, random_state=SEMILLA).split(X, y):
        fuera[b] = Scorecard().fit(X.iloc[a], y.iloc[a]).score(X.iloc[b])

    por_rating = (
        pd.DataFrame({"rating": [rating(s) for s in fuera], "impago": y})
        .groupby("rating")["impago"].agg(["size", "mean"]).reindex([r for r, _ in RATINGS])
    )

    fpr, tpr, _ = roc_curve(y[i_te], p_te)
    bajo, alto = intervalo_gini(y[i_te], p_te)
    metricas = {
        "gini_train": gini(y[i_tr], p_tr), "gini_test": gini(y[i_te], p_te),
        "gini_test_ic": [bajo, alto], "ks_test": ks(y[i_te], p_te),
        "psi": psi(s_tr, s_te),
        "gini_cv": float(np.mean(cv)), "gini_cv_sd": float(np.std(cv)),
        "gini_cv_rf": float(np.mean(cv_rf)), "gini_cv_rf_sd": float(np.std(cv_rf)),
        "n_train": len(i_tr), "n_test": len(i_te),
    }

    modelo = {
        "tasa_muestra": float(y[i_tr].mean()),
        "desplazamiento": DESPLAZAMIENTO, "factor": FACTOR,
        "ratings": [
            {"rating": r, "min": None if np.isinf(c) else c,
             "n": int(por_rating.loc[r, "size"]), "impago": float(por_rating.loc[r, "mean"])}
            for r, c in RATINGS
        ],
        "variables": [
            {"id": c, "etiqueta": VARIABLES[c]["etiqueta"], "iv": m.iv[c], "coef": m.coef[c],
             "limites": [None if np.isinf(l) else l for l, _ in VARIABLES[c].get("cortes", [])],
             "tramos": [
                 {"etiqueta": t, "puntos": int(m.puntos[c][t]), "woe": float(m.tablas[c].loc[t, "woe"]),
                  "n": int(m.tablas[c].loc[t, "n"]), "impago": float(m.tablas[c].loc[t, "tasa_impago"])}
                 for t in tramos(c)]}
            for c in X
        ],
        "metricas": metricas,
        "roc": [[round(float(a), 4), round(float(b), 4)] for a, b in zip(fpr, tpr)],
        "muestra": [[round(float(s), 1), int(v)] for s, v in zip(fuera, y)],
    }

    datos = json.dumps(modelo, ensure_ascii=False, indent=1)
    (RAIZ / "informes" / "modelo.json").write_text(datos, encoding="utf-8")
    plantilla = (RAIZ / "web" / "plantilla.html").read_text(encoding="utf-8")
    compacto = json.dumps(modelo, ensure_ascii=False, separators=(",", ":"))
    (RAIZ / "docs" / "index.html").write_text(plantilla.replace("/*MODELO*/null", compacto), encoding="utf-8")
    escribir_informe(modelo)
    print((RAIZ / "informes" / "validacion.md").read_text(encoding="utf-8"))


def num(x, d=2):
    return f"{x:.{d}f}".replace(".", ",")


def escribir_informe(m):
    k = m["metricas"]
    lineas = [
        "# Informe de validación", "", "Generado por `entrenar.py`. No editar a mano.", "",
        "## Discriminación y estabilidad", "", "| Métrica | Valor |", "|---|---|",
        f"| Gini en entrenamiento ({k['n_train']} casos) | {num(k['gini_train'])} |",
        f"| Gini en test ({k['n_test']} casos) | {num(k['gini_test'])} (IC 95 %: {num(k['gini_test_ic'][0])} a {num(k['gini_test_ic'][1])}) |",
        f"| KS en test | {num(k['ks_test'])} |",
        f"| PSI entre entrenamiento y test | {num(k['psi'], 3)} |",
        f"| Gini medio, validación cruzada 5x10 | {num(k['gini_cv'])} (desv. típica {num(k['gini_cv_sd'])}) |",
        f"| Gini medio de un bosque aleatorio con todas las variables | {num(k['gini_cv_rf'])} (desv. típica {num(k['gini_cv_rf_sd'])}) |",
        "", "## Impago observado por rating (fuera de muestra)", "",
        "| Rating | Puntuación mínima | Solicitudes | Impago observado |", "|---|---|---|---|",
    ]
    lineas += [f"| {r['rating']} | {r['min'] if r['min'] is not None else 'sin mínimo'} | {r['n']} | {num(100 * r['impago'], 1)} % |" for r in m["ratings"]]
    lineas += ["", "## Variables", "", "| Variable | IV | Coeficiente |", "|---|---|---|"]
    lineas += [f"| {v['etiqueta']} | {num(v['iv'], 3)} | {num(v['coef'])} |" for v in sorted(m["variables"], key=lambda v: -v["iv"])]
    lineas += ["", "## Puntos por tramo", "", "| Variable | Tramo | Casos | Impago | WoE | Puntos |", "|---|---|---|---|---|---|"]
    lineas += [f"| {v['etiqueta']} | {t['etiqueta']} | {t['n']} | {num(100 * t['impago'], 1)} % | {num(t['woe'])} | {t['puntos']} |" for v in m["variables"] for t in v["tramos"]]
    lineas += ["", "## Variables excluidas", "", "| Columna | Motivo |", "|---|---|"]
    lineas += [f"| `{c}` | {t} |" for c, t in EXCLUIDAS.items()]
    (RAIZ / "informes" / "validacion.md").write_text("\n".join(lineas) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
