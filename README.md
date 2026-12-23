# Simulador de scoring para particulares

Scorecard de riesgo de crédito para préstamos a particulares, desde los datos hasta un simulador web que explica cada decisión punto a punto.

**Simulador:** abre `docs/index.html` en el navegador, o publícalo con GitHub Pages.

*In English: a retail credit scorecard (WoE binning + logistic regression) with validation, cut-off analysis and an interactive web simulator.*

## Qué hace

- Convierte una solicitud en una puntuación, un rating de A a E y una probabilidad de impago.
- Muestra qué respuestas restan más y qué cambio llevaría a aprobar la operación.
- Permite mover el punto de corte y ver el efecto en aprobaciones, impagos y resultado.

## Resultados

| Métrica | Valor |
|---|---|
| Gini en test (300 créditos) | 0,52 (IC 95 %: 0,40 a 0,64) |
| KS en test | 0,43 |
| PSI entre entrenamiento y test | 0,030 |
| Gini en validación cruzada (5x10) | 0,57 |
| Gini de un bosque aleatorio con todas las variables | 0,58 |

La scorecard predice casi igual que un bosque aleatorio que usa todas las variables, incluidas las sensibles. A cambio, se puede explicar a un cliente y sumar a mano.

| Rating | Impago observado | Solicitudes |
|---|---|---|
| A | 5,2 % | 249 |
| B | 17,5 % | 183 |
| C | 23,4 % | 124 |
| D | 35,0 % | 137 |
| E | 58,0 % | 307 |

El detalle está en [`informes/validacion.md`](informes/validacion.md).

## Cómo funciona

1. **Tramos.** Cada variable se agrupa en pocos tramos con sentido de negocio.
2. **WoE e IV.** El WoE mide si un tramo paga mejor o peor que la media. El IV mide cuánto separa la variable. Se descartan las que no llegan a 0,02.
3. **Regresión logística** sobre los WoE. El entrenamiento falla si algún coeficiente sale con el signo contrario al esperado.
4. **Escala de puntos.** 600 puntos equivalen a 10 buenos por cada malo, y cada 50 puntos más duplican esa proporción.
5. **Ajuste a la cartera.** En la muestra impaga el 30 % porque los impagos están sobrerrepresentados. El simulador lleva la probabilidad a la morosidad media que se elija (5 % por defecto, como hipótesis).

## Decisiones

- **Variables sensibles fuera.** No se usan el sexo, el estado civil, la edad ni la condición de extranjero.
- **Variables contrarias a la lógica fuera.** Con estos datos, ser propietario de la vivienda aparece asociado a más impago. No sabría justificarlo ante un comité, así que no entra.
- **Datos corregidos.** El dataset *German Credit* más usado tiene errores en las etiquetas: por ejemplo, llama «sin cuenta corriente» al grupo que mejor paga. Este proyecto usa la versión corregida, *South German Credit*.

## Limitaciones

- Son 1.000 créditos de 1973 a 1975. No sirve para decidir créditos reales.
- Solo hay créditos concedidos, así que no se sabe qué habría pasado con los rechazados (*reject inference*).
- Los tramos y los cortes de rating se eligieron viendo la muestra completa, lo que puede mejorar algo las métricas.
- Algunos tramos tienen pocos casos. El de avalista tiene 32 en entrenamiento, y sus puntos hay que tomarlos con cautela.
- No hay fechas por crédito, así que no se puede validar fuera de tiempo (*out-of-time*).

## Uso

```bash
pip install -r requirements.txt
python entrenar.py        # entrena, valida y genera docs/index.html
python -m pytest          # pruebas
```

```
data/       datos y su origen
scoring/    tramos, scorecard y métricas
entrenar.py proceso completo
web/        plantilla del simulador
docs/       simulador generado (GitHub Pages)
informes/   validación y modelo en JSON
tests/      pruebas
```

## Datos y licencia

South German Credit (2020), UCI Machine Learning Repository, [doi.org/10.24432/C5QG88](https://doi.org/10.24432/C5QG88), licencia CC BY 4.0. El código se publica con licencia MIT.

Autor: Carlos Crespo Pintané
