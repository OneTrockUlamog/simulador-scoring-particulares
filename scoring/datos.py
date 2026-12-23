"""Carga de datos y agrupación de cada variable en tramos con sentido de negocio."""
from pathlib import Path

import pandas as pd

RUTA = Path(__file__).resolve().parent.parent / "data" / "south_german_credit.csv"

# Cada variable: columna original, etiqueta y tramos.
# En las numéricas, el tramo es (límite superior incluido, etiqueta).
VARIABLES = {
    "cuenta": {
        "columna": "status",
        "etiqueta": "Cuenta corriente en el banco",
        "grupos": {
            "Sin cuenta": ["no checking account"],
            "En descubierto": ["... < 0 DM"],
            "Saldo de 0 a 200 DM": ["0<= ... < 200 DM"],
            "200 DM o más, o nómina domiciliada": [
                "... >= 200 DM / salary for at least 1 year"
            ],
        },
    },
    "historial": {
        "columna": "credit_history",
        "etiqueta": "Historial de crédito",
        "grupos": {
            "Retrasos o cuenta problemática": [
                "delay in paying off in the past",
                "critical account/other credits elsewhere",
            ],
            "Sin créditos previos, o todos pagados": [
                "no credits taken/all credits paid back duly"
            ],
            "Créditos vigentes al día": ["existing credits paid back duly till now"],
            "Créditos en este banco, todos pagados": [
                "all credits at this bank paid back duly"
            ],
        },
    },
    "plazo": {
        "columna": "duration",
        "etiqueta": "Plazo del préstamo",
        "cortes": [
            (12, "Hasta 12 meses"),
            (24, "De 13 a 24 meses"),
            (36, "De 25 a 36 meses"),
            (float("inf"), "Más de 36 meses"),
        ],
    },
    "importe": {
        "columna": "amount",
        "etiqueta": "Importe solicitado",
        "cortes": [
            (4000, "Hasta 4.000 DM"),
            (8000, "De 4.001 a 8.000 DM"),
            (float("inf"), "Más de 8.000 DM"),
        ],
    },
    "ahorro": {
        "columna": "savings",
        "etiqueta": "Ahorros",
        "grupos": {
            "Sin ahorros o no constan": ["unknown/no savings account"],
            "Menos de 100 DM": ["... <  100 DM"],
            "100 DM o más": [
                "100 <= ... <  500 DM",
                "500 <= ... < 1000 DM",
                "... >= 1000 DM",
            ],
        },
    },
    "empleo": {
        "columna": "employment_duration",
        "etiqueta": "Antigüedad en el empleo",
        "grupos": {
            "Sin empleo o menos de 1 año": ["unemployed", "< 1 yr"],
            "De 1 a 4 años": ["1 <= ... < 4 yrs"],
            "4 años o más": ["4 <= ... < 7 yrs", ">= 7 yrs"],
        },
    },
    "finalidad": {
        "columna": "purpose",
        "etiqueta": "Finalidad",
        "grupos": {
            "Coche nuevo": ["car (new)"],
            "Coche usado": ["car (used)"],
            "Muebles o equipamiento": ["furniture/equipment"],
            "Otra": [
                "others", "retraining", "repairs", "domestic appliances",
                "radio/television", "business", "vacation",
            ],
        },
    },
    "otros_planes": {
        "columna": "other_installment_plans",
        "etiqueta": "Pagos a plazos con otras entidades",
        "grupos": {"Sí": ["bank", "stores"], "No": ["none"]},
    },
    "avalista": {
        "columna": "other_debtors",
        "etiqueta": "Avalista",
        "grupos": {"No": ["none", "co-applicant"], "Sí": ["guarantor"]},
    },
}

# Variables que se dejan fuera a propósito (motivos en el README).
EXCLUIDAS = {
    "personal_status_sex": "Sexo y estado civil: riesgo de discriminación",
    "foreign_worker": "Condición de extranjero: riesgo de discriminación",
    "age": "Edad: riesgo de discriminación",
    "property": "Relación con el impago contraria a la lógica de negocio",
    "housing": "Relación con el impago contraria a la lógica de negocio",
    "installment_rate": "Relación con el impago contraria a la lógica de negocio",
    "present_residence": "Sin poder predictivo (IV < 0,02)",
    "number_credits": "Sin poder predictivo (IV < 0,02)",
    "job": "Sin poder predictivo (IV < 0,02)",
    "people_liable": "Sin poder predictivo (IV < 0,02)",
    "telephone": "Sin poder predictivo (IV < 0,02)",
}


def cargar():
    """Devuelve la tabla original y el objetivo (1 = impago)."""
    df = pd.read_csv(RUTA)
    return df, (df["credit_risk"] == "bad").astype(int)


def tramos(nombre):
    """Etiquetas de los tramos de una variable, en orden."""
    v = VARIABLES[nombre]
    return [e for _, e in v["cortes"]] if "cortes" in v else list(v["grupos"])


def agrupar(df):
    """Convierte cada variable original en su tramo."""
    salida = pd.DataFrame(index=df.index)
    for nombre, v in VARIABLES.items():
        col = df[v["columna"]]
        if "cortes" in v:
            limites = [float("-inf")] + [c for c, _ in v["cortes"]]
            salida[nombre] = pd.cut(col, limites, labels=tramos(nombre)).astype(str)
        else:
            mapa = {x: g for g, xs in v["grupos"].items() for x in xs}
            salida[nombre] = col.map(mapa)
    if salida.isna().any().any():
        raise ValueError("Hay categorías sin tramo asignado")
    return salida
