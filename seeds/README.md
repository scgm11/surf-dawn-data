# Semillas de los picos

De acá sale todo lo que el reloj sabe de cada pico. `tools/build_zones.py` lee estas tablas,
ajusta cada pico a la costa de OpenStreetMap, calcula hacia dónde mira la playa y el punto de
mar donde pedir las olas, y escribe `spots/` (lo que bajan las apps).

## Tablas

- `continents.csv`: `code,name_es,name_en,name_pt,order`.
- `countries.csv`: `code,continent,name_es,name_en,name_pt`. Código ISO 3166-1 alfa-2 (ojo: Namibia es `NA`;
  se lee con el módulo `csv`, nunca con pandas, que lo toma como vacío).
- `regions.csv`: `code,country,name_es,name_en,name_pt`. El código de región es `<PAÍS>-<ZONA>`, solo
  mayúsculas, dígitos y guiones (`AR-MDP`, `US-HI-OAN`, `BB-ALL`). Una región es de un solo país.
- `spots/<REGIÓN>.csv`: los picos de cada región, de 20 a 60 (un país chico puede tener menos).

## Una fila de `spots/<REGIÓN>.csv`

```
name,lat,lon,type,conf,src,flags,note
PIPELINE,21.6650,-158.0520,R,V,web:hawaii-gis,top,WSL CT
```

| Columna | Qué |
|---|---|
| `name` | Como lo dice la gente del lugar, en MAYÚSCULAS, hasta 18 caracteres. Letras: A–Z, `ÁÉÍÓÚÑÜÃÕÂÊÔÇÀ`, dígitos, espacio, `'`, `.` y `-`. Otras letras se transliteran (È→E, Ō→O, ʻ→'). Único dentro de la región |
| `lat`, `lon` | Grados decimales, 4 decimales, sobre la rompiente o la playa (no tierra adentro). Puede ser aproximado: el script lo lleva a la costa más cercana, hasta 2,5 km |
| `type` | `B` beach break, `P` point break, `R` reef; vacío si no se sabe |
| `conf` | Confianza en la posición: `V` verificada contra una fuente pública, `K` conocimiento general (±0,02°), `L` dudosa |
| `src` | Procedencia: `local`, `osm:<tipo>/<id>`, `wd:Q<id>`, `geonames:<id>`, `gov:<fuente>`, `web:<sitio>` (solo para chequear un dato suelto: nunca se copian listas de Surfline, surf-forecast, wannasurf ni breakfinder) |
| `flags` | Separadas por espacio: `top` pico emblemático (revisión a mano obligatoria); `nosnap` no ajustar a la costa (arrecifes mar adentro, o picos ya validados); `checked` posición revisada a mano aunque el ítem de Wikidata u OSM con su nombre esté lejos (es el pueblo, un hotel u otra ola: `validation/spots.md`); `facing=NNN` orientación puesta a mano (grados hacia donde mira la playa, al mar); `swell=NNN` ventana de swell de un reef o una punta donde el swell entra dando la vuelta (grados **desde** donde viene el swell que lo hace andar: las apps miden el swell contra ella y el viento contra la orientación); `min=NNN` el pico solo anda con mar grande: la energía en kJ hasta la que sus olas no suman (350: 1,5 m de 9 s); `wave=LAT;LON` punto de mar para pedir las olas; `bay` adentro de una bahía o un estuario, o detrás de una isla: sus olas son las de su propia celda aunque quede detrás de la playa, a propósito (`tools/check_spots.py` no la marca) |
| `note` | Corta: `WSL CT`, `ola grande`, `isla`, por qué la posición es dudosa… |

## Reglas

- Una fila por pico real que la gente surfea; nada de piscinas de olas.
- Arrecifes a más de 2,5 km de la costa (Cloudbreak, Belharra, Mavericks…): `nosnap` y
  `facing=` a mano, con la posición sobre el arrecife.
- La orientación es hacia dónde **mira** la playa (al mar), no de dónde viene el swell: es la que decide
  el viento de tierra. En un reef o una punta que casi nunca recibe el swell de frente porque le entra
  dando la vuelta (el Bukit mira al NO y anda con el swell del SSO), la orientación se deja y se le
  pone `swell=` con la dirección del swell que lo hace andar: la del modelo de su zona en un año de
  olas, comparada con las guías (revisión del 2026-11-04, `validation/spots.md` marca los que faltan).
- La carta de cada pico (`spots/costa/`) se dibuja girada con la orientación, el mar arriba: una flecha que cruza tierra
  a menos de 800 m es una orientación equivocada, o un pico adentro de un puerto. La revisión del 2026-12-28 miró las
  2682 una por una sobre el satélite. Una costa que no coincide con la foto se arregla con
  `python3 tools/costa_satelite.py REGIÓN/PICO`, que la guarda en `costa.json` (no se edita a mano).
- Los picos de Uruguay y Santa Catarina (`UY-CAN`, `UY-MAL`, `UY-ROC`, `BR-SC-FLN`, `BR-SC-SUL`)
  están congelados con `nosnap`, `facing=` y `wave=` de la lista validada de 2026-10 (`UY-CAN`: los
  que calculó `build_zones.py` el 2026-10-22): no se recalculan; los puntos de Florianópolis y Punta del
  Diablo se revisaron a mano el 2026-11-06 (la API corre `-27.75;-48.5` a `-28;-48.5` y no hay coordenada
  que llegue a `-34;-53.5`). La Brava de Punta del Este, de La Virgen a Parada 30, lee `-35;-54.75` desde el
  2026-11-07: su celda más cercana (`-35;-55`) queda del otro lado de la Punta y partía la playa en dos entre
  Parada 30 y La Boca. Un `wave=` se pone a una celda de la que la API contesta (sección «Celdas de olas»
  de `validation/spots.md`, cuya columna «Enfrente» propone una; `tools/check_spots.py --cells` la arma
  sin la revisión entera). Una región nueva que se congela va
  también en `FROZEN` de `tools/build_zones.py`, `tools/resolve_seeds.py` y `tools/tide/build_tides.py`.
- Un código de región no se borra ni se cambia (`docs/formatos.md`, «Cuando cambia una región»). Al partir
  una región, el código viejo se queda con los picos que cambian de celda o de escala, y los que quedan
  iguales van al código nuevo. Las apps muestran el nombre, no el código, así que puede quedar raro:
  desde el 2026-11-07, `VE-ALL` es la costa central de Venezuela y Margarita es `VE-MAR`.

## Al agregar picos

Lo que tiene un pico de Uruguay lo tiene que tener cualquiera. Antes de subir, en la Mac:

1. Cada pico nuevo en su `spots/<REGIÓN>.csv` (y la región en `regions.csv` si es nueva), mirado en el satélite.
2. `python3 tools/check_seeds.py`, `python3 tools/build_zones.py --regions …` (local, para mirar orientación y
   reparo; `spots/` no se sube: lo arma `zones.yml`) y `python3 tools/check_spots.py --regions … --no-wikidata --cells
   OUT.json`: un pico que lee olas de una celda detrás de la playa lleva `wave=` con la de enfrente.
3. `python3 tools/build_scale.py REGIÓN` para las regiones nuevas y para las que cambiaron de pico del medio (agregar
   picos lo corre), y subir `seeds/scale.csv` con las semillas.
4. `python3 -m unittest discover -s tools -p "test_*.py"`.

Después de subir, solo: `zones.yml` arma las zonas y las bocas de los ríos (con `outlets.json` del release `bocas`); `tides.yml` elige los puertos de marea y,
si cambiaron, vuelve a pedir las zonas; `armada.yml` (cada día) y `nivel.yml` (cada noche) el nivel del mar de los
puertos nuevos; `viento.yml` la salinidad del día (a las 05:07 UTC; la historia el 5, o a mano con salinidad = mes);
`era5.yml` el ERA5 de lo normal (cada noche). Lo que no corre solo es lo normal:
`watchos/tools/normals.sh ~/surf-dawn-data` en la Mac (repo surf-dawn) y subir `normals/normals.json`.

Tampoco las páginas de los picos de surfdawn.app: cuando `zones.yml` terminó (y lo normal, si cambió), en
surf-dawn-web `python3 tools/picos_data.py ~/surf-dawn-data` y `python3 tools/site_gen.py`, y subirlas (su README,
«Picos»). `python3 tools/parity.py picos` en surf-dawn avisa si quedaron atrás.

A los dos días, `validation/completo.md` (`completo.yml`, todos los días; o `python3 tools/completo.py` en la Mac)
tiene que estar sin faltas de los picos nuevos.
