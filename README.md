# Clima La Serena

Meteograma de cinco días para La Serena, Chile (29,907° S · 71,254° O · 30 m), con el mismo
dibujo que [Clima Cerro La Silla](https://github.com/jhonbricepach/clima-cerro-la-silla): allá
está explicado cómo se arman los iconos, la luna, las nubes y la llegada de nubes. Aquí va solo
lo que cambia. Es una sola página, sin nada que compilar.

La versión 3D que había antes está completa en la rama `version-3d`.

## La camanchaca

ECMWF y GFS ven poco la nube baja de la costa y CMA nada. Contra 7840 informes horarios del
aeropuerto La Florida (SCSE), de enero al 20 de diciembre de 2026, para las horas con techo
bajo (BKN u OVC hasta 6500 pies):

| | Horas nubladas que ve | Avisos falsos |
|---|---|---|
| Lo más nublado entre ECMWF y GFS | 39 % | 25 % |
| `camanchaca()` | 69 % | 32 % |

`camanchaca()` es una regresión logística con la nube baja de los dos modelos, la humedad a 2 m
y a 1000, 925 y 850 hPa, la diferencia de temperatura con la altura (la inversión) y la hora.
La tabla sale de predecir cada mes sin haberlo usado para ajustar. Son pronósticos de corto
plazo: a varios días acertará menos.

La altura es la de los modelos y, si no la ponen a ninguna, entre 500 y 800 m. El aeropuerto
suele ver la base cerca de 400 m.

## Temperatura

Solo ECMWF y GFS. CMA da hasta 5 °C de más en la tarde; sin él el error medio contra el
aeropuerto baja de 1,8 a 1,5 °C. En la tarde quedan todavía cerca de 2 °C de más. Cerca de la hora actual la curva se
corre para pasar por lo medido.

## Lo medido

Del informe METAR del aeropuerto, uno por hora, a 5 km hacia el interior y 141 m de altura. Se lee de Iowa
State, que permite hacerlo desde el navegador, y si falla del servicio meteorológico de EE. UU.
con un lector público.

## Lluvia y tormenta

La nieve se calcula igual que en La Silla, sin la corrección de 1 °C; en 2026 lo más frío fue
5 °C. Tormenta «posible»: código 95 o más, o lluvia con CAPE de 300 J/kg o más. El aeropuerto
no informó ninguna en 2026, así que no se pudo comprobar.

## Satélite

La posición de la foto se ajustó haciendo calzar las líneas de costa y frontera que trae con
las de Natural Earth. `fondo.png` es el suelo despejado de esta zona y cambia con la estación:
se rehace con `python tools/fondo.py` (numpy y pillow). El infrarrojo casi no distingue la
camanchaca, así que esa parte de la probabilidad sale del pronóstico.

## Dibujo

El mar, la playa y los faros son adorno: solo dan lugar a los iconos de abajo.
