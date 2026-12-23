# Informe de validación

Generado por `entrenar.py`. No editar a mano.

## Discriminación y estabilidad

| Métrica | Valor |
|---|---|
| Gini en entrenamiento (700 casos) | 0,64 |
| Gini en test (300 casos) | 0,52 (IC 95 %: 0,40 a 0,64) |
| KS en test | 0,43 |
| PSI entre entrenamiento y test | 0,030 |
| Gini medio, validación cruzada 5x10 | 0,57 (desv. típica 0,05) |
| Gini medio de un bosque aleatorio con todas las variables | 0,58 (desv. típica 0,05) |

## Impago observado por rating (fuera de muestra)

| Rating | Puntuación mínima | Solicitudes | Impago observado |
|---|---|---|---|
| A | 590 | 249 | 5,2 % |
| B | 540 | 183 | 17,5 % |
| C | 500 | 124 | 23,4 % |
| D | 460 | 137 | 35,0 % |
| E | sin mínimo | 307 | 58,0 % |

## Variables

| Variable | IV | Coeficiente |
|---|---|---|
| Cuenta corriente en el banco | 0,640 | -0,82 |
| Historial de crédito | 0,391 | -0,76 |
| Ahorros | 0,204 | -0,87 |
| Finalidad | 0,189 | -1,01 |
| Importe solicitado | 0,155 | -0,86 |
| Plazo del préstamo | 0,152 | -0,65 |
| Antigüedad en el empleo | 0,105 | -0,72 |
| Pagos a plazos con otras entidades | 0,070 | -0,39 |
| Avalista | 0,024 | -1,68 |

## Puntos por tramo

| Variable | Tramo | Casos | Impago | WoE | Puntos |
|---|---|---|---|---|---|
| Cuenta corriente en el banco | Sin cuenta | 193 | 49,2 % | -0,81 | 7 |
| Cuenta corriente en el banco | En descubierto | 187 | 39,0 % | -0,40 | 31 |
| Cuenta corriente en el banco | Saldo de 0 a 200 DM | 41 | 19,5 % | 0,53 | 86 |
| Cuenta corriente en el banco | 200 DM o más, o nómina domiciliada | 279 | 12,2 % | 1,12 | 121 |
| Historial de crédito | Retrasos o cuenta problemática | 66 | 59,1 % | -1,20 | -11 |
| Historial de crédito | Sin créditos previos, o todos pagados | 378 | 33,6 % | -0,16 | 46 |
| Historial de crédito | Créditos vigentes al día | 57 | 29,8 % | -0,00 | 55 |
| Historial de crédito | Créditos en este banco, todos pagados | 199 | 13,6 % | 0,99 | 109 |
| Plazo del préstamo | Hasta 12 meses | 259 | 22,4 % | 0,39 | 74 |
| Plazo del préstamo | De 13 a 24 meses | 279 | 29,7 % | 0,01 | 56 |
| Plazo del préstamo | De 25 a 36 meses | 105 | 37,1 % | -0,32 | 40 |
| Plazo del préstamo | Más de 36 meses | 57 | 52,6 % | -0,95 | 11 |
| Importe solicitado | Hasta 4.000 DM | 538 | 25,7 % | 0,22 | 69 |
| Importe solicitado | De 4.001 a 8.000 DM | 119 | 40,3 % | -0,46 | 27 |
| Importe solicitado | Más de 8.000 DM | 43 | 55,8 % | -1,07 | -12 |
| Ahorros | Sin ahorros o no constan | 415 | 36,1 % | -0,28 | 38 |
| Ahorros | Menos de 100 DM | 76 | 34,2 % | -0,20 | 42 |
| Ahorros | 100 DM o más | 209 | 16,3 % | 0,78 | 104 |
| Antigüedad en el empleo | Sin empleo o menos de 1 año | 161 | 39,8 % | -0,43 | 33 |
| Antigüedad en el empleo | De 1 a 4 años | 222 | 32,9 % | -0,13 | 48 |
| Antigüedad en el empleo | 4 años o más | 317 | 23,0 % | 0,36 | 74 |
| Finalidad | Coche nuevo | 77 | 14,3 % | 0,91 | 122 |
| Finalidad | Coche usado | 126 | 31,7 % | -0,08 | 49 |
| Finalidad | Muebles o equipamiento | 204 | 22,1 % | 0,41 | 85 |
| Finalidad | Otra | 293 | 38,9 % | -0,39 | 26 |
| Pagos a plazos con otras entidades | Sí | 134 | 41,8 % | -0,52 | 40 |
| Pagos a plazos con otras entidades | No | 566 | 27,2 % | 0,14 | 59 |
| Avalista | No | 668 | 30,7 % | -0,03 | 51 |
| Avalista | Sí | 32 | 15,6 % | 0,76 | 148 |

## Variables excluidas

| Columna | Motivo |
|---|---|
| `personal_status_sex` | Sexo y estado civil: riesgo de discriminación |
| `foreign_worker` | Condición de extranjero: riesgo de discriminación |
| `age` | Edad: riesgo de discriminación |
| `property` | Relación con el impago contraria a la lógica de negocio |
| `housing` | Relación con el impago contraria a la lógica de negocio |
| `installment_rate` | Relación con el impago contraria a la lógica de negocio |
| `present_residence` | Sin poder predictivo (IV < 0,02) |
| `number_credits` | Sin poder predictivo (IV < 0,02) |
| `job` | Sin poder predictivo (IV < 0,02) |
| `people_liable` | Sin poder predictivo (IV < 0,02) |
| `telephone` | Sin poder predictivo (IV < 0,02) |
