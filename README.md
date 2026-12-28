# surf-dawn-data

Datos públicos que bajan la esfera **Surf Dawn**, **Pronóstico** y **Sesión** (repo
[`scgm11/surf-dawn`](https://github.com/scgm11/surf-dawn)) en los Garmin. Todo se sirve como JSON
por GitHub Pages desde `https://scgm11.github.io/surf-dawn-data/`, lo arman las Actions de este
repo y los formatos están en [`docs/formatos.md`](docs/formatos.md).

**La web** (portada, Soporte, Privacidad, testers) está desde el 23/11/2026 en [surfdawn.app](https://surfdawn.app/),
repo [`scgm11/surf-dawn-web`](https://github.com/scgm11/surf-dawn-web): los cambios de la web van allá. Acá quedan
`index.html`, `support.html`, `privacy.html` y `testers.html` como redirecciones (las apps todavía enlazan estas
direcciones), `web/` (las apps muestran `web/gonzalo.jpg`) y los manuales en `manual/`. El dominio no se pone en
este repo: GitHub redirigiría también los datos que bajan los relojes. `google78534b9b27cb149f.html` es la
verificación de Search Console: no borrarlo.

| Carpeta | Qué es | Lo arma |
|---|---|---|
| `spots/` | Los picos del mundo en zonas de hasta 60: una por región (`r/`), los índices por continente (`idx.json`, `idx/`) las celdas de 10° que el reloj mira por posición (`g/`) y la costa de cada pico para la carta de los teléfonos (`costa/`) | `tools/build_zones.py` y `tools/build_coast.py` (Action `zones.yml`) |
| `tide/` | Mareas de los puertos de cada zona, mes a mes, con armónicos de respaldo | `tools/tide/` (Action `tides.yml`), `tools/sohma_tide.py` y `tools/ciram_tide.py` (Action `update.yml`) |
| `validation/` | Los modelos de olas y viento de Open-Meteo contra boyas y estaciones, por región; los controles de cada pico (`spots.md`); y los mareógrafos de la Armada de Uruguay guardados día a día (`armada/`, nivel cada 5 min en UTC: la página muestra solo 48 h) | `validate/` (Action `validation.yml`), `tools/check_spots.py` (Action `checks.yml`), `tools/lookup.py` (Action `lookup.yml`), `tools/armada.py` (Action `armada.yml`) |
| `models.csv` | Los modelos elegidos por región (el resto usa la regla por defecto) | a mano, desde `validation/models-suggested.csv` |
| `normals/` | Lo normal de cada región para Cómo viene en el iPhone: cuántos días de cada mes dan olas (`normals.json`) y, para la web, los días propios de los picos con mar mínimo (`spots.json`) | la app, con las respuestas de ERA5 que baja `tools/era5_normals.py` (Action `era5.yml`, release `era5`) |
| `salinidad/` | El agua dulce cerca de cada pico (`bocas.json`) para la salinidad del mar de los teléfonos, que va en los releases `salinidad` (el día de cada zona) y `salinidad-historia` (cada día desde 2010) | `tools/agua_dulce.py` (a mano); los releases, `tools/salinidad.py` (Action `viento.yml`) |
| `camaras/` | Las cámaras en vivo de los picos, que el botón «Cámara en vivo» de los teléfonos enlaza (`camaras.json`) | a mano; `tools/check_camaras.py` la revisa |
| `novedades.json` | Cuándo cambió cada lista que miran los teléfonos: piden este archivo y bajan solo lo que cambió | `tools/novedades.py` (Actions `zones.yml` y `marcas.yml`) |
| `seeds/` | Las tablas de las que sale todo: continentes, países, regiones y picos | a mano ([`seeds/README.md`](seeds/README.md)) |
| `manual/` | El manual de las apps en PDF, el link público de la tienda Connect IQ: en español ([`manual/Surf-Dawn-manual.pdf`](https://scgm11.github.io/surf-dawn-data/manual/Surf-Dawn-manual.pdf)) y en inglés ([`manual/Surf-Dawn-manual-en.pdf`](https://scgm11.github.io/surf-dawn-data/manual/Surf-Dawn-manual-en.pdf)) | copiado de `docs/Surf-Dawn-manual.pdf` del repo de las apps en cada versión de la tienda |

## Picos — `spots/`

Unas 210 regiones y más de 2.400 picos: las Américas completas, Hawái, Nueva Zelanda, Australia,
Maldivas, Sudáfrica y los picos más conocidos del resto del mundo (`seeds/emblematicos.md`). Cada
pico sale de una fila de `seeds/spots/<REGIÓN>.csv`; `build_zones.py` lo ajusta a la costa de
OpenStreetMap, calcula hacia dónde mira la playa y el punto de mar donde pedir las olas (Open-Meteo: la
celda de mar más cercana delante de la playa que la API no corra a otra), y le pone a la región sus modelos (`models.csv` o la regla) y sus puertos de marea
(`tide/regions.json`). Las regiones de Uruguay y Santa Catarina están congeladas: sus semillas traen
las posiciones, orientaciones y puntos de olas validados en 2026-10 (Canelones y Montevideo, `UY-CAN`:
calculados por `build_zones.py` el 2026-10-22 y congelados igual), con los puntos de Florianópolis y
Punta del Diablo revisados a mano en 2026-11.

**Agregar o corregir un pico:** una fila en la tabla de su región y un PR
([`seeds/README.md`](seeds/README.md) tiene las columnas y las reglas). `tools/check_seeds.py`
valida las tablas (nombres que el reloj puede dibujar, a lo sumo 60 por región, posiciones en su
región); la Action `zones.yml` arma `spots/` y deja el detalle en `spots/build.log`. La costa sale
del archivo de líneas de costa de OSM de osmdata.openstreetmap.de (se baja una vez, ~1 GB) cortado en
mosaicos fijos de 0,5° que quedan en caché: mover un pico no obliga a bajar nada salvo que caiga en un
mosaico nuevo; Overpass queda de respaldo si osmdata no está. Una semilla a
más de 2,5 km de la costa no entra: `tools/resolve_seeds.py` (Action `resolve.yml`) la busca por
nombre en OpenStreetMap y la mueve al lugar con ese nombre sobre la costa; un pico mar adentro
(un reef) lleva `nosnap` y su `facing=`.

**Las apps:** traen de fábrica las zonas de Uruguay y Santa Catarina (las copia `tools/sync_zones.py`
del repo del reloj) y bajan las demás solas donde estás, o a mano desde el selector de picos:
continente → país → región. Guardan hasta 10 además de las de fábrica y borran la menos usada.

## Mareas — `tide/`

Alturas horarias, mes a mes (`tide/<puerto>/AAAA-MM.json`), en cm sobre el cero de cada puerto y en
su hora local (`utc_offset`), y `harmonics.json` con 30 períodos ajustados para cuando no hay red.
`tide/ports.json` lista todos los puertos; `tide/regions.json`, los de cada región (el reloj usa el
más cercano que cubra el pico; si no hay ninguno, el nivel del mar de Open-Meteo). El último build
está en [`tide/report.md`](tide/report.md): unos 266 puertos para unas 155 regiones.

- **Uruguay:** las Tablas de Mareas del **SOHMA** (Armada Nacional) para Montevideo, Punta del Este y
  La Paloma (`tools/sohma_tide.py`; la Action `update.yml` las busca los días 1 y 15, y a diario de
  diciembre a febrero). Cada PDF trae al final la página de enero del año siguiente, que no se importa:
  la de enero de 2027 viene 3 h adelantada. Antes de escribir, cada mes se compara con un ajuste
  armónico de los otros 11. En Canelones la tabla de Montevideo llega hasta La Pantalla (26 km): de El
  Pinar a Jaureguiberry la marea es chica y casi diurna, y no se parece ni a la de Montevideo ni a la de
  Punta del Este (dos tablas sin relación entre sí), así que esos picos usan el nivel del mar de
  Open-Meteo, que además trae el viento. GOT5.6 no sirve ahí: no reproduce la tabla de Punta del Este.
- **Santa Catarina:** la tábua de la **DHN** (Marinha do Brasil) para Imbituba, del PDF que publica la
  Epagri/CIRAM (`tools/ciram_tide.py`).
- **El año que viene de esos cuatro**, hasta que salga su tabla oficial: un análisis armónico de este
  año (con correcciones nodales) lo predice, en meses marcados `"ext": true` (`tools/tide/extend_official.py`,
  en `tides.yml`; error del análisis de 1,1 a 3,8 cm). Sin eso, el último tramo de diciembre salía corto
  y en enero el reloj quedaba con sus 30 armónicos. La tabla oficial los reemplaza cuando se corre.
- **El resto** (`tools/tide/build_tides.py`): predicciones oficiales de **NOAA** (EE. UU. y sus
  territorios), **JMA** (Japón), **Marine Institute** (Irlanda) y **LINZ** (Nueva Zelanda); donde no
  hay, las constantes armónicas de **TICON-3** (mareógrafos GESLA-3) con correcciones nodales de pyTMD.
  Las predicciones de TICON-3 se comparan con las de NOAA en las mismas estaciones (el reporte trae la
  tabla: entre 1,6 y 3,7 cm de error RMS).
- **Si una fuente no contesta**, el armado sigue: quedan sus puertos ya publicados en `tide/`, y si les falta
  el año que viene, sale del mismo análisis armónico. La corrida lo avisa y `tide/report.md` lo dice. TICON-3 y
  GOT5.6 tienen además una copia propia en el release `fuentes-mareas`, que `tides.yml` usa si no tiene la caché.
- **Donde no hay mareógrafo cerca** (Argentina, buena parte de Indonesia, Centroamérica, Maldivas…): el
  modelo global **GOT5.6** de la NASA (R. Ray, GSFC; dominio público), con sus grillas extendidas a la
  costa, predicho con pyTMD en un pico de cada grupo de picos a menos de 50 km (`tools/tide/got.py`).
  Es menos preciso que un mareógrafo cerca, pero mejor que el nivel del mar genérico.

Son predicciones astronómicas: no incluyen el viento ni la presión, que en el Río de la Plata suelen
mover el agua más que la marea.

## Modelos — `validation/` y `models.csv`

Cada región usa un modelo de olas y uno de viento de Open-Meteo. Por defecto: GFS-Wave 0,16° entre
15°S y 52,5°N (0,25° fuera) y GFS. Uruguay, Argentina, Santa Catarina y Rio Grande do Sul quedan fijos
en GFS-Wave 0,25° + GFS, los de Windguru, la referencia de quien surfea ahí (issue #7 del repo del
reloj). En el resto, `validate/` compara cada mes los modelos contra boyas (NDBC, CDIP, IMOS/AODN y el
Marine Institute) y estaciones de viento, y sugiere un cambio cuando otro modelo erra claramente
menos (`validation/models-suggested.csv`, con el porqué); la sugerencia entra a `models.csv` por PR.
La regla y la lectura de `models.csv` están en `tools/lib/models.py`. Detalle en
[`validate/README.md`](validate/README.md) y el último resultado en
[`validation/report.md`](validation/report.md).

## Lo normal — `normals/`

Cómo viene, en la app de iPhone, compara los días buenos de los próximos 16 con lo normal de la región
en esas fechas: de cada mes, cuántos días de 30 dieron olas (3 estrellas o más en algún pico) de 2016 a
2024, el año del medio y la mitad de los años alrededor. Sale del mismo ranking que Pronóstico, corrido
sobre cada día de **ERA5** (el viento, 0,25°) y **ERA5-Ocean** (las olas, 0,5°, con período pico hasta el
17/11/2024) en el pico de referencia de la región (el del punto de olas que comparten más picos), con
las alturas llevadas a las del modelo de la región (la relación de los dos en los últimos 92 días). Junto
con eso, el agua y el aire de esas fechas: la máxima y la mínima de ERA5 (llevadas al modelo de viento de la
región, como las alturas) y la temperatura del mar del pronóstico, que tiene historia desde 2023.

Son unas 570 llamadas de Open-Meteo por región, así que no se piden desde el teléfono ni desde la
conexión de quien las calcula: `tools/era5_normals.py` (Action `era5.yml`, todos los días a las 00:17 UTC, hasta 9.000
llamadas) baja las respuestas de las regiones que faltan y las deja en el release
[`era5`](https://github.com/scgm11/surf-dawn-data/releases/tag/era5), una por región con `index.json`.
Una región se vuelve a bajar solo si cambia su pico de referencia. El cálculo lo hace la app con su
propio código (repo de las apps: `watchos/tools/normals.sh`), que comprueba que cada respuesta sea del
pedido que ella haría, y lo publica en `normals/normals.json`, que el iPhone baja una vez por semana.

## Fuentes y créditos

- Costas y nombres: © colaboradores de **OpenStreetMap** (ODbL), vía osmdata.openstreetmap.de, Overpass y Nominatim; los ríos,
  las lagunas y las dársenas de la carta de cada pico, de los mosaicos de **OpenFreeMap** (© OpenMapTiles), y la costa de unos
  pocos, de fotos del satélite **Sentinel-2** (contiene datos Copernicus Sentinel modificados, 2024–2026); nombres y
  posiciones de **Wikidata** (CC0) y **GeoNames** (CC BY 4.0) para revisar los picos.
- Olas, viento, nivel del mar y puntos de olas: **Open-Meteo** (CC BY 4.0; uso no comercial
  gratis), con los modelos de NOAA, ECMWF, Météo-France, DWD, ECCC, JMA, UK Met Office y BoM.
- Lo normal: el reanálisis **ERA5** y **ERA5-Ocean** de Copernicus (ECMWF), vía Open-Meteo.
- La salinidad del mar: generado con información del **E.U. Copernicus Marine Service** (GLO12 y GLORYS); el caudal de los ríos, **GloFAS** (Copernicus Emergency Management Service, CC BY 4.0) vía Open-Meteo; las desembocaduras, **HydroRIVERS** (HydroSHEDS, Lehner y Grill 2013).
- Mareas: SOHMA (Uruguay), DHN vía Epagri/CIRAM (Brasil), NOAA CO-OPS (dominio público), JMA
  (Public Data License 1.0), Marine Institute (CC BY 4.0), LINZ (CC BY 4.0, Crown copyright) y
  TICON-3 (CC BY 4.0, Hart-Davis et al. 2022) y el modelo GOT5.6 (NASA GSFC, dominio público), con pyTMD.
- Boyas y estaciones: NOAA NDBC, CDIP (SIO/UCSD), IMOS/AODN y Marine Institute (detalle y licencias
  en `validate/README.md`).
- Tierra y mar para los puntos de olas: `global-land-mask`.
- El huso horario de cada región: `timezonefinder`, con los límites de timezone-boundary-builder
  (ODbL, de OpenStreetMap).

Las apps son gratuitas y no comerciales.
