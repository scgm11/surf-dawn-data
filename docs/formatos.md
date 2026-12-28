# Formatos que bajan las apps

Todo se sirve por GitHub Pages desde `https://scgm11.github.io/surf-dawn-data/`. Los archivos que
lee el reloj son chicos a propósito: el proceso de segundo plano de la esfera tiene 64 KB, y un
JSON de 3,5 KB llega a ocupar 12 KB al leerse. Tope: **6 KB por archivo** (la Action falla si pasa).

## Picos: `spots/`

### `spots/g/<LAT>_<LON>.json` — qué regiones hay cerca (esfera y apps, modo automático)

Una celda de 10° × 10°; `<LAT>` y `<LON>` son el piso de la posición en múltiplos de 10
(`-40_-60` cubre de −40 a −30 de latitud y de −60 a −50 de longitud). Lista las regiones cuyo
círculo (centro y radio) toca la celda:

```json
[["AR-MDP",-38.21,-57.71,95,"3f2a9c"],["UY-MAL",-34.91,-54.86,45,"a1b2c3"]]
```

Fila: `[región, lat del centro, lon del centro, radio km, versión]`. Una celda sin regiones no
existe (404): el reloj lo toma como "sin picos acá".

### `spots/idx.json` — continentes (apps)

```json
{"v":1,"c":[["AM","América","Americas",76],["OC","Oceanía","Oceania",33]],
 "pt":{"AM":"Américas","OC":"Oceania"}}
```

Fila: `[código, nombre es, nombre en, regiones]`. `pt`: el nombre en portugués de los que no se
escriben igual que en español (el reloj en portugués usa el español para los demás). Va aparte de
las filas porque los relojes de antes de él revisan cuántos datos tiene cada una.

### `spots/idx/<CONTINENTE>.json` — países y regiones de un continente (apps)

```json
{"c":[["AR","Argentina","Argentina"],["BR","Brasil","Brazil"]],
 "r":[["AR-MDP","AR","Mar del Plata–Necochea","Mar del Plata–Necochea",-38.21,-57.71,95,24,2950,"3f2a9c"]],
 "pt":{"BR-RJ":"Rio de Janeiro"}}
```

Fila de región: `[código, país, nombre es, nombre en, lat, lon, radio km, picos, bytes, versión]`.
`pt`: países y regiones en portugués, como en `idx.json`.

### `spots/c/<I>_<J>.json` — los picos de una celda de 0,2° (campos de datos)

```json
{"z":[["UY-ROC","ncep_gfswave025","gfs_seamless"]],
 "p":[["la-paloma",-34.6533,-54.1417,135,-10800]],
 "s":[["EL FARO",-34.667,-54.1608,206,0,0],["PLAYA X",-34.7,-54.2,180,0,-1,-34.75,-54.2]],
 "w":[[1.8,13.0]]}
```

`I = piso(lat × 5)`, `J = piso(lon × 5)`. Lo que necesitan los campos de datos Marea y Olas y viento
para elegir el pico más cercano y bajar sus datos, sin la región entera: el servicio de fondo de un
campo tiene 32 KB en los relojes anteriores a Connect IQ 4 (fēnix 6 Pro) y ahí una respuesta de más
de 1 KB no entra (una región llega a 3 KB). Los picos a menos de 10 km de la celda (como mucho 24:
primero los de adentro, después los más cercanos al centro; menos si el archivo pasa de 1100 bytes,
porque la celda de Bali, de 1351, no entraba en el fēnix 6 Pro), cada uno
`[NOMBRE, lat, lon, orientación, índice en z, índice en p o -1, (lat ola, lon ola)]`; `z` son sus
regiones (`[región, modelo de olas, modelo de viento]`) y `p` sus puertos de marea, elegidos acá
como en el reloj (`TideTable.portFor`: el más cercano cuyo radio lo cubre); `w`, uno por fila de `z`, la escala
de las olas de cada región (su `w`, o `null`), aparte de `z` porque los campos anteriores solo aceptan filas
de 3 ahí; `sw`, uno por fila de `s`, la ventana de swell de cada pico (el `sw` de su región, o `null`),
aparte de `s` por lo mismo y solo en las celdas que tienen alguna. Una celda sin picos cerca
no tiene archivo (404). Los arma `tools/build_cells.py` desde las regiones después de cada corrida
de las zonas.

### `spots/r/<REGIÓN>.json` — una región (esfera y apps)

```json
{"id":"AR-MDP","v":"3f2a9c","c":"AR","tz":"America/Argentina/Buenos_Aires",
 "n":["Mar del Plata–Necochea","Mar del Plata–Necochea"],
 "m":["ncep_gfswave025","gfs_seamless"],
 "p":[["mdp",-38.04,-57.53,80,0]],
 "s":[["BIOLOGÍA",-38.03,-57.53,105,1],
      ["PLAYA GRANDE",-38.02,-57.53,110,1,-38.0,-57.25]],
 "x":[129140163,129127395],
 "w":[1.48,13.0]}
```

- `v`: versión (hash corto del contenido). Cambia si cambia cualquier cosa de la región.
- `tz`: el huso horario de la región, con su nombre de la base IANA (`America/Montevideo`,
  `Asia/Makassar`, `Europe/Lisbon`): el de la mayoría de sus picos (en un empate, el del primero), que
  `tools/build_zones.py` saca de sus posiciones con `timezonefinder`, sin red. Con el nombre, y no un
  desfase, sirve para cualquier fecha, con el horario de verano de ese lugar: los teléfonos muestran
  las sesiones de un pico en su hora. Un pico en el mar cuenta el huso del mar (`Etc/GMT+3`). Los
  relojes de Garmin no tienen la base de husos y no lo usan.
- `np` (opcional): el nombre en portugués, si no es el mismo que en español (`n` es `[es, en]`: los
  relojes de antes de él toman dos nombres).
- `m`: `[modelo de olas, modelo de viento]` de Open-Meteo para esa región.
- `p`: puertos de marea que la cubren: `[clave, lat, lon, radio km, desfase UTC en segundos]`. La
  clave arma la URL de los meses (`tide/<clave>/AAAA-MM.json`) y de los armónicos. Un pico fuera
  de todos los radios usa `sea_level_height_msl` de Open-Meteo.
- `s`: picos `[NOMBRE, lat, lon, orientación, tipo, (lat ola, lon ola)]`. Tipo: 0 sin dato,
  1 beach, 2 point, 3 reef. Orientación: grados hacia donde mira la playa (al mar). El punto de
  olas va solo si la celda del modelo de la región es tierra en la posición del pico.
- `x` (opcional): qué tan abierto al mar está cada pico, un número por pico en el orden de `s`
  (`tools/lib/shelter.py`). Guarda un nivel por cada uno de 18 sectores de 20° (el sector `i`
  centrado en `i × 20°`, la dirección **desde** la que viene el viento o el swell) en base 3:
  `nivel(i) = (x ÷ 3^i) mod 3`, con 0 = tierra a menos de 2 km, 1 = tierra a menos de 25 km,
  2 = mar abierto (la mediana de 5 rayos por sector, sobre la costa de OpenStreetMap). Un pico
  sin ningún sector abierto suele haber quedado pegado a un río, una ría o un puerto, con la
  orientación cruzando el agua: el build lo mueve al punto de costa más abierto a menos de 2 km
  de su semilla (salvo `nosnap`; con `facing=` conserva esa orientación y solo se mueve por costa
  que mire a menos de 60° de ella) y lo avisa en el reporte. `null` si aun así no hay mar abierto: el reloj puntúa ese pico como antes. El reloj
  lo usa en el puntaje: viento que cruza tierra cerca levanta poco picado, y swell con tierra en
  el camino llega cortado. Va aparte de `s` porque los relojes anteriores rechazan filas que no
  tengan 5 o 7 valores.
- `w` (opcional): la escala de las olas de la región, `[altura m, período s]` donde el puntaje de
  las olas de las apps llega a todo (`Score.wave` en surf-dawn: con la del mundo, 1,8 m y 13 s).
  El 88 % de la altura que se pasa el 10 % de las horas con luz (07–18 h) de un año y 1,7 s más que
  el período que se pasa el 10 % de las horas, en el punto de olas del pico del medio de la región
  (o del pico que nombra `SPOT` en `tools/build_scale.py`, donde el del medio no es el mar de la
  región: una bahía, o el lado de una isla que recibe más o menos que el resto) y en su modelo de
  olas, con el período que las apps le piden a ese modelo (el `wave_peak_period` de ECMWF WAM, el
  `wave_period` de los demás). El año es de noviembre de 2024 a octubre de 2025; el de ECMWF WAM,
  que en Open-Meteo tiene historia desde el 18/11/2025, del 18/11/2025 al 17/11/2026 (hasta
  entonces sus regiones se medían en GFS Wave 0,25°). Si el modelo tiene tierra en ese pico, en la
  celda de mar delante de él:
  así la de Rocha (UY-ROC) es la del mundo. Lo calcula `tools/build_scale.py` en
  `seeds/scale.csv` (un año pesa 26 llamadas de la API gratis: se corre a mano, no en cada build) y
  `tools/build_zones.py` lo copia acá. Los niveles de la energía del mar van con ella. Las apps
  anteriores no la leen; sin `w`, la del mundo.
- `sw` (opcional): la ventana de swell de los reefs y las puntas donde el swell entra dando la vuelta
  (el Bukit, G-Land, Raglan, Rincón…), un valor por pico en el orden de `s`: grados **desde** donde
  viene el swell que lo hace andar, o `null` donde no hay (la semilla `swell=`). Con ventana, el
  reloj mide el swell contra ella y no contra la orientación, sin el corte de `x` (la ventana ya
  cuenta con la punta que el swell rodea); el viento sigue con la orientación y `x`. Solo en las
  regiones que tienen alguna, y aparte de `s` como `x`.
- `mn` (opcional): los picos que solo andan con mar grande, `{"NOMBRE": kJ}` (la semilla `min=`): la
  energía (`1,962 × (altura m × período s)²`) hasta la que el puntaje de las olas de ese pico es cero;
  de ahí sube hasta el tope de `w`, el mismo de sus vecinos. 350 kJ son 1,5 m de 9 s. Tiene que estar
  entre el tope de FLAT y el de la escala de la región (en `UY-MAL`, de 20 a 829); si no, las apps no lo
  toman. Las apps anteriores no lo leen.
- El id de un pico en el reloj es `<REGIÓN>/<NOMBRE>`.

### `spots/costa/<REGIÓN>.json` — la costa de cada pico (teléfonos)

```json
{"id":"UY-MAL",
 "s":{"EL EMIR":[-34.9629,-54.94,[-402,760,-310,655,-12,8,96,-120,860,0],[210,340,260,350,240,390]]}}
```

La tierra a menos de 860 m de cada pico, para la carta donde los teléfonos dibujan el swell y el viento. Por
nombre de pico, `[lat, lon, anillo, …]`: la posición desde la que se mide y los contornos de la tierra, cada uno
una lista `x, y, x, y…` en metros enteros hacia el este y hacia el norte del pico, sin repetir el primer punto.
Se rellenan par-impar: un anillo dentro de otro es agua. El borde del círculo de 860 m también es parte del
contorno, y por eso la app dibuja menos que eso (unos 740 m). Un pico sin anillos es todo agua (un reef lejos de la
costa); uno que falta no tiene carta (su costa no cierra).

- El teléfono baja la de una región la primera vez que muestra un pico de ahí y la guarda en su base. Cuando se publica
  un pico nuevo o cambia una costa, `novedades.json` lo dice (`costas`) y vuelve a pedir, solo, las que tiene.
- La posición es la del pico al armarla: uno que cambió de lugar no usa la costa de antes.
- La arma `tools/build_coast.py` después de cada corrida de las zonas, con los mismos mosaicos de OpenStreetMap,
  simplificada a 5 m. La línea de costa cruza las bocas de los ríos y de los puertos de orilla a orilla, así que a la
  tierra se le quitan los ríos, las lagunas y las dársenas (`tools/lib/water.py`, de los mosaicos de OpenFreeMap, que son
  OpenStreetMap), salvo lo que mide menos de 10 m de ancho o de una hectárea, y los lagos que se secan parte del año.
- Donde esa costa es vieja o tosca (una barra que se movió, una playa ancha que quedaba como mar, una laguna que nadie
  dibujó), la del pico sale de una foto del satélite Sentinel-2: `seeds/costa.json`, que escribe
  `tools/costa_satelite.py` con la escena más limpia de los últimos años. Son pocos picos y vale mientras no se muevan.
- Va aparte de la región porque los relojes la bajan entera y no la usan.

### Cuando cambia una región

Las apps guardan por código la zona, el pico elegido a mano, los tipos de ola y las sesiones, y solo
vuelven a bajar una zona que `spots/g/` lista y que cubre la posición (`Zones.wanted` en surf-dawn).

- **Un código nuevo** no pide nada en las apps: aparece en `spots/g/` e `idx/` y se baja como cualquier otro.
  Las zonas de un solo pico ya existen (`MV-CEN`, `BS-ALL`).
- **Un código que deja de existir** queda como estaba en el reloj que lo tenía: nada lo actualiza ni lo
  borra, y su `r/` da 404 si hay que bajarlo. En un empate de distancia `Zones.locate` elige la zona de
  centro más lejano, que suele ser la vieja. Por eso un código no se borra (`seeds/README.md`).
- **Un pico que sale de su zona**: al bajar la versión nueva, el id viejo deja de encontrarse
  (`Zones.find`) y las apps vuelven al pico más cercano, al último mostrado o al de fábrica. La copia vieja
  de la zona sigue valiendo hasta que el reloj pasa cerca de ella.

## Mareas: `tide/`

### `tide/<clave>/AAAA-MM.json` — un mes (formato de siempre)

```json
{"port":"mdp","month":"2026-10","days":31,"utc_offset":0,"unit":"cm","src":"ticon:...",
 "datum":"LAT","h":[99,98,96]}
```

24 alturas horarias por día en cm, `h[(día-1)*24 + hora]`, con día y hora en el reloj de
`utc_offset` (horas). Los puertos de Uruguay y Brasil siguen en −3; los nuevos van en UTC (0).
Alturas sobre el datum del puerto (`datum`): `LAT`/`MLLW`/cero de carta en las tablas oficiales;
en las calculadas desde armónicos, el nivel medio más la suma de amplitudes (siempre ≥ 0); en las del
modelo global GOT5.6 (`got-…`, donde no hay mareógrafo cerca), el nivel medio más lo justo para que
ninguna altura sea negativa (`"datum":"MSL+N cm (modelo)"`).

### `tide/<clave>/harmonics.json` — respaldo sin red

```json
{"port":"mdp","t0":1767225600,"mean":120.3,"cos":[...30],"sin":[...30],"rms":3.1}
```

Ajuste de un año de alturas horarias con los 30 períodos de `TideTable.PERIODS` (mismo orden),
en cm, con `t0` en segundos Unix. El reloj calcula
`h(t) = mean + Σ cos[k]·cos(2π·τ/P[k]) + sin[k]·sin(2π·τ/P[k])`, con `τ = (t − t0)/3600`.

### `tide/<clave>/d/AAAA-MM-DD.json` — un tramo, para el campo Marea

```json
{"t0":1793199600,"h":[40,47,50,48,43]}
```

156 alturas horarias en cm (las mismas de los meses) desde `t0` (segundos Unix): las 12:00 del día
anterior al día del nombre, en el reloj del puerto, hasta 6 días después. Hay un tramo cada 4 días
(1, 5, 9… 29) del mes en curso y el siguiente; los arma `tools/tide/chunks.py` en cada corrida de
las mareas (días 1 y 15) y borra los demás. El campo pide el tramo del día de ahora (unos 500
bytes): un mes entero ocupa unos 11 KB en la memoria del reloj y el servicio de fondo de un campo
tiene 32 KB en el fēnix 6 Pro. Al final de los datos del año el tramo sale más corto (nunca con
menos de 60 horas).

### `tide/ports.json` — todos los puertos

```json
[{"key":"mdp","name":"Mar del Plata","lat":-38.04,"lon":-57.53,"utc_offset":0,
  "src":"ticon:MAR_DEL_PLATA","datum":"LAT","license":"CC BY 4.0","credit":"TICON-3"}]
```

### `tide/regions.json` — puertos de cada región (lo lee `build_zones.py`)

```json
{"AR-MDP":[["mdp",-38.04,-57.53,80,0]]}
```

## El nivel del mar: `nivel/`

### `nivel/<clave>.json` — lo normal del nivel de Open-Meteo en un puerto (apps)

```json
{"port":"punta-del-este","lat":-34.9617,"lon":-54.9517,"ref":0.05,"days":92,"at":"2026-11-25",
 "hi":0.3,"lo":-0.26,"hl_at":"2026-11-30","hl_days":1314}
```

`ref` es la media, en metros, del `sea_level_height_msl` de Open-Meteo en el puerto en los últimos `days` días
(`tools/nivel.py`, cada día con `armada.yml`; solo se reescribe cuando cambia al centímetro). Las apps le restan
`ref` al promedio de 25 h del nivel que ya piden: lo que queda es el agua de más o de menos que traen el viento
y la presión, y lo suman a la tabla del puerto (scgm11/surf-dawn#84). Solo hay archivo en los puertos donde se
midió contra mareógrafos (los de Uruguay y los de Brasil, `PORTS` en `tools/nivel.py`): un puerto sin archivo
(404) queda con la tabla sola.

`hi` y `lo` (opcionales, en metros) son las rayas desde las que las apps dicen «mucha agua» y «poca agua» en ese
puerto: el percentil 90 y el 10 del agua de más de cada día (la media de sus horas de 05 a 19, con `ref` de los
92 días anteriores a cada día) en los `hl_days` días de la serie de Open-Meteo, desde 2023 (`tools/nivel.py
--rayas`, Action `nivel.yml`; `hl_at`, cuándo se calcularon: se rehacen pasado un año). Las apps no avisan más
cerca de la tabla que 0,20 m (`hi` de 0,20 o más, `lo` de −0,20 o menos), y sin `hi` ni `lo` avisan desde
0,20 m. Un puerto con `hl_at` y sin `hi` ni `lo` no tuvo serie suficiente: se le vuelve a pedir a los 30 días.

## Validación: `validation/`

### `validation/<REGIÓN>.json`

```json
{"region":"US-CA-SD","from":"2026-09-01","to":"2026-09-30","buoys":["cdip:100","ndbc:46225"],
 "wave":{"ecmwf_wam":{"n":712,"hs_bias":0.05,"hs_rmse":0.19,"hs_si":0.18,"tp_bias":-0.4,"tp_mae":1.6,"dir_mae":14,"eligible":true},
         "meteofrance_wave":{"n":712,"hs_bias":-0.02,"hs_rmse":0.18,"hs_si":0.16,"tp_bias":-2.1,"tp_mae":2.4,"dir_mae":12,"eligible":false}},
 "wind":{"stations":["ndbc:46086"],"current":"gfs_seamless",
         "models":{"ecmwf_ifs":{"n":700,"spd_bias":0.04,"spd_bias_ms":0.2,"spd_rmse":1.5,"dir_mae":21,"dir_bias":-3,"dir_n":520,"obs_spd":5.6},
                   "gfs_seamless":{"n":700,"spd_bias":0.12,"spd_bias_ms":0.7,"spd_rmse":1.8,"dir_mae":24,"dir_bias":-5,"dir_n":520,"obs_spd":5.6}},
         "best":"ecmwf_ifs","confidence":"media","vs":"gfs_seamless","margin":0.2,
         "per_station":{"ndbc:46086":{"n":700,"best":"ecmwf_ifs","km":76.4,"kind":"buoy","z":4.1}}},
 "best":{"wave":"ecmwf_wam","wind":"ecmwf_ifs"},"confidence":"media"}
```

`hs_bias` relativo (fracción), `hs_rmse` en m, `tp_bias` y `tp_mae` en s, `dir_mae` en grados.

Lo escribe `validate/run.py` (ver `validate/README.md`), que agrega estos campos:

- `wave.<modelo>`: además `dir_bias` (media circular de modelo − boya, °), `tm_bias` (período medio
  del modelo − período medio de la boya, s), `obs_hs` (Hs media de las boyas, m), `tp_mae` (error
  medio absoluto de período contra el período pico de la boya, s) y `tp_type`: `"peak"` si `tp_bias`
  usa el período pico del modelo (ECMWF WAM, siempre su `wave_peak_period`); si el modelo no lo da en
  Open-Meteo se usa su `wave_period`: `"primary"` en GFS-Wave (período del sistema principal, se
  comporta como un pico) y `"mean"` en MFWAM y EWAM (período medio: `tp_bias` negativo por
  construcción). `eligible`: si el modelo se puede elegir (`ecmwf_wam`, `ncep_gfswave016`,
  `ncep_gfswave025`, los que dan período pico); MFWAM y EWAM se miden para informar. Van primero los
  elegibles, cada grupo del mejor al peor.
- `best.wave` y `confidence` (`alta`/`media`/`baja`): el elegible de menor `hs_rmse` con
  |`hs_bias`| ≤ 0,15 (empates de 0,01 m: menor `tp_mae`, después menor `dir_mae`); sin `best.wave` si
  ningún elegible califica o hay menos de 72 horas. `vs`: el modelo contra el que se mide la confianza
  (el de hoy, o el segundo elegible si el mejor ya es el de hoy); `margin`: cuánto peor es su
  `hs_rmse` (fracción).
- `per_buoy`: por boya, `n`, el mejor modelo elegible con esa boya sola y la distancia `km` al pico
  más cercano.
- `excluded`: boyas a menos de 150 km que no se usaron, con el motivo (`why`): miran a otro mar o
  están abrigadas (ven menos de la mitad de las direcciones abiertas de los picos), todos los modelos
  con |sesgo| > 0,5, o Open-Meteo no tiene ahí (o tiene pocas horas de) el modelo de hoy. Un modelo
  con menos del 80 % de las horas del mejor cubierto en una boya no se compara en esa región.
- `current`: el modelo de olas que usa hoy la región; `fixed`: `true` en las regiones fijas del issue #7.
- `spread`: dispersión de Hs entre modelos donde las apps piden las olas de un pico (`point`: su punto
  de olas si tiene, si no el pico; el del pico más cercano al centro donde el modelo de hoy tiene mar,
  probando hasta 4 puntos; `cell`: la celda de la que contestó la API): `hs` (desvío / media,
  promedio de `hours` horas) y `mean_hs` por modelo. En una región sin boyas (`"buoys": []`) es lo
  único que hay, y `confidence` es `baja` si `hs` > 0,30.
- `wind`: el viento a 10 m de los modelos de Open-Meteo contra hasta 3 estaciones (boyas y estaciones
  costeras) a menos de 150 km, con la misma lógica (la más cercana primero, mismo mar, mismas horas
  para todos los modelos). `stations` (vacío si no hay), `current` (el modelo de viento de hoy) y,
  con estaciones, `models.<modelo>`: `n`, `spd_bias` (relativo, fracción), `spd_bias_ms` (m/s),
  `spd_rmse` (m/s), `dir_mae` y `dir_bias` (°, sólo horas con viento observado ≥ 3 m/s, `dir_n`
  horas) y `obs_spd` (velocidad media observada a 10 m, m/s), del mejor al peor. `best`: el de menor
  `spd_rmse` con |`spd_bias`| ≤ 0,20 (con ≥ 72 horas); `confidence`, `vs` y `margin` como en olas
  (con `spd_rmse`); `per_station`: `n`, `best`, `km`, `kind` (`buoy` o `fixed`, en tierra) y `z`
  (altura del anemómetro sobre el mar, m; `null` si la estación no la publica: entonces la velocidad
  va sin ajustar); `excluded` como en olas (una estación donde todos los modelos erran la velocidad
  por más de 35 % no se usa). Se comparan `gfs_seamless` y `ecmwf_ifs` en todas partes, y
  `meteofrance_seamless` (Europa), `ukmo_seamless` (Islas Británicas), `cmc_gem_seamless`
  (Norteamérica), `jma_seamless` (Japón, Corea, Taiwán), `bom_access_global` (Australia, Nueva Zelanda,
  Pacífico sudoeste) e `icon_seamless` (Europa) en su dominio (`validate/models.py`, `WIND_DOMAINS`).
- `best`: `{"wave": ..., "wind": ...}`, cada uno sólo si hay un mejor; `confidence` (arriba) es la de olas.

`validation/models-suggested.csv` tiene las columnas de `models.csv` y sólo las regiones no fijas en
las que el mejor modelo de olas o de viento, con confianza alta o media, no es el de hoy (la regla por
defecto o la fila de `models.csv`); la otra columna queda con el modelo de hoy y `why` explica cada
cambio. `validation/buoys.csv` tiene las boyas de olas usadas (`id,name,lat,lon,hours,regions`);
`validation/wind-stations.csv`, las estaciones de viento usadas o descartadas
(`id,name,lat,lon,kind,z,factor,hours,regions`: `factor` es lo que se multiplicó la velocidad para
llevarla a 10 m); `validation/stations.csv`, todas las estaciones leídas con sus horas
(`id,name,lat,lon,kind,records,hours,wind_hours,first,last`, para diagnóstico).

### `validation/spots.md` y `validation/spots.json` — controles por pico

`tools/check_spots.py` (Action `checks.yml`, el día 5 de cada mes) revisa cada pico de `spots/`:
la orientación contra las olas de las últimas dos semanas en su punto de olas (se marca el que casi
nunca las recibe de frente mientras su zona sí: suele ser una orientación del lado equivocado de una
punta o una laguna), la altura contra la mediana de su zona (sin olas, o más del doble) y, para los
emblemáticos (`top`), la posición contra el ítem más cercano con su nombre en Wikidata o GeoNames
(si no hay, OpenStreetMap). También pregunta a la API desde qué celda contesta a cada pico, como las
apps (sin `cell_selection`, que puede correr el punto): marca el punto de olas corrido o detrás de la
playa (a más de 75° de hacia donde mira, o de su ventana de swell), el pico que la API corre a una
celda detrás de la playa o a más de 35 km, y el que contesta desde su propia celda cuando esa queda
detrás de la playa y tiene menos del 70 % de las olas de la de enfrente (una laguna o una bahía: así
leían el agua de atrás de la isla de barrera los picos de Texas). La grilla de ECMWF WAM es la
gaussiana reducida O1280 (filas cada 0,07°), no una de 0,1°. Para cada uno propone la celda de
enfrente (a menos de 75° y de 25 km, con olas y desde la que contesta la API), el `wave=` para su
semilla; el que la semilla marca `bay` (adentro de una bahía o un estuario, o detrás de una isla) lee su propia celda a
propósito y no se marca. Con `--cells OUT.json` revisa solo las celdas, sin tocar `validation/`. El JSON tiene `flags`
(`region`, `spot`, `why`, `top`), `cells` (`region`, `spot`, `wave`, `cell`, `km`, `why`, `front`,
`h`, `hf`: la celda de enfrente y la altura media en la suya y en esa), `flagship`
(`status`: `ok`, `lejos`, `revisado`, `sin fuente` o `error`; `km`, `qid`, `wd_lat`, `wd_lon`) y, por
región, la mediana de la altura y de las horas con olas de frente.

Buscar los emblemáticos lleva casi una hora, así que lo demás se escribe antes. Si la corrida se corta
en esa búsqueda, o corre con `--no-wikidata`, quedan los emblemáticos de la corrida anterior y
`flagship_old` es `true`.

### `validation/completo.md` y `validation/completo.json` — qué le falta a cada pico

`tools/completo.py` (Action `completo.yml`, todos los días a las 14:47 UTC) revisa que cada pico de `spots/` tenga
lo de todos: la escala de su región medida en el pico que toca (`seeds/scale.csv`, que guarda en `spot` dónde se
midió), sus mareas (la región en `tide/regions.json` y la zona armada con esos puertos), el nivel del mar de esos
puertos con su referencia y sus rayas, una celda de olas que no quede detrás de la playa (de `validation/spots.json`),
su boca de río como la daría hoy `tools/agua_dulce.py`, su salinidad (en `estado.json` y en el archivo de su zona de
`salinidad` y de `salinidad-historia`), el ERA5 de su región bajado en el pico de referencia de hoy y lo normal hecho
después de ese ERA5. El JSON es `{"date", "skipped", "faltan": {control: {región: [qué falta]}}}`; lo que se agrega
llega solo en uno o dos días, y lo que sigue ahí necesita una mano (`seeds/README.md`, «Al agregar picos»).

### `validation/lookup.md` — búsqueda por nombre

`tools/lookup.py` (Action `lookup.yml`, a mano) lista, para los emblemáticos sin fuente o lejos de la
suya (o los picos que se le pidan), todo lo que Wikidata (con qué es cada ítem), Wikipedia, GeoNames
(de cualquier tipo) y OpenStreetMap tienen con su nombre o una de sus palabras a 15 km. Es para la
revisión a mano: no cambia semillas.

### `models.csv` — modelos elegidos (lo lee `build_zones.py`)

`region,wave,wind,why`. Una región sin fila usa la regla por defecto: olas `ncep_gfswave016`
entre 15°S y 52,5°N y `ncep_gfswave025` fuera; viento `gfs_seamless`. Uruguay, Santa Catarina,
Rio Grande do Sul y Argentina quedan fijos en `ncep_gfswave025` + `gfs_seamless` (como Windguru,
decidido en el issue #7). La regla y la lectura de este archivo están una sola vez, en
`tools/lib/models.py` (las usan `build_zones.py` y `validate/`). Una fila nueva entra por PR con su
`validation/<REGIÓN>.json`; las de la validación del 2026-10-13 (confianza alta o media) ya están. En `wave` sólo van modelos
que dan período pico (el reloj lo muestra y puntúa las horas con él): `ecmwf_wam`, `ncep_gfswave016`
(en su dominio) o `ncep_gfswave025`; MFWAM y DWD EWAM no, sólo dan período medio.

## Lo normal: `normals/`

### `normals/normals.json` — lo normal de cada región (app de iPhone, Cómo viene)

```json
{
"UY-MAL": {"k":0.87,"m":[[7.7,8.7,11.6],[8.6,12.9,15], ...],"y":"2016-2024"},
...
}
```

Por región: `m`, los 12 meses de enero a diciembre, cada uno con los días que dan olas en 30 (algún
pico con 3 estrellas o más en el ranking de Pronóstico): el cuartil de abajo, la mediana y el de arriba
de los años `y`; `k`, el factor por el que van las alturas de ERA5-Ocean (el modelo de olas de la región
sobre ERA5-Ocean en los últimos 92 días, entre 0,7 y 1,6). El agua y el aire en el pico de referencia, cada uno
con 12 meses de [cuartil de abajo, mediana, cuartil de arriba] de la media de cada año, en °C: `tx` la máxima
del aire y `tn` la mínima (ERA5 de los años `y`, llevado al modelo de viento de la región por lo que dio de más
o de menos en los últimos 92 días), `tw` el agua (la temperatura del mar del pronóstico de Open-Meteo, que
tiene historia recién desde 2023: sus años en `yw`). Pueden faltar. Una línea por región, en orden. Lo escribe la
app (repo de las apps: `swift run normals --answers`, con `watchos/tools/normals.sh`) y el iPhone lo baja
una vez por semana (unos 50 KB); una región que no está, o que no es válida (12 meses de tres números
crecientes entre 0 y 31), queda sin "lo normal". Los relojes no lo leen.

### `normals/spots.json` — los días propios de los picos con mar mínimo (la web)

```json
{
"PA-BDT/SILVERBACKS": [[7.7,9.7,10.6],[6.4,9.3,11.8], ...],
...
}
```

Por cada pico con `mn` en su región, los mismos 12 meses de `m` contados solo en ese pico: los de la región son
los de cualquiera de sus picos. Sale de la misma corrida que `normals.json` y lo lee la página del pico en
surfdawn.app; las apps no.

### Release `era5` — las respuestas de las que sale

`<REGIÓN>.json.gz`: las siete respuestas de Open-Meteo de una región tal como llegan (`wind`, ERA5
en el pico de referencia: viento en km/h, salida y puesta del sol y la máxima y la mínima del aire, del
1/1/2016 al 17/11/2024 en su hora; `marine`, ERA5-Ocean en su punto de olas, los mismos días en la hora
del viento; `factor_model` y `factor_era5`, la altura del modelo de la región y la de ERA5-Ocean en los
últimos 92 días, en GMT; `water`, la temperatura del mar en el pico de 2023 a 2025; `air_model` y
`air_era5`, la máxima y la mínima del modelo de viento de la región y las de ERA5 en los últimos 92 días),
con `v` (2 desde que tienen el agua y el aire: una región de la versión 1 se vuelve a pedir) y `asked` (la consulta de cada pedido, que la app compara con la suya), `spot`, `at`,
`wave`, `model` y `fetched`. `index.json`: por región, dónde se pidió, cuándo y cuántas horas con
período pico trajo (`hours` de `of`), o `error` si no se pudo (sin olas en el punto: no se vuelve a pedir
hasta que se mueva el pico de referencia). Lo arma `tools/era5_normals.py` (Action `era5.yml`).


## Mapa del tiempo: release `viento`

### `mapa.json` — dónde está todo (app de iPhone)

```json
{"v":1,
 "wind":{"file":"viento-2026111312.bin","run":"2026-11-13T12:00:00Z","hours":[0,3,6,...,120],"k":0.3,"n":41,
         "size":137842,"levels":[{"deg":10,"rows":18,"cols":36,"offset":0},{"deg":40,"rows":5,"cols":9,"offset":89321616}]},
 "waves":{"layer":"GLOBAL_ANALYSISFORECAST_WAV_001_027/cmems_mod_glo_wav_anfc_0.083deg_PT3H-i_202411","last":"2026-11-23T00:00:00Z"}}
```

`wind`: el viento a 10 m de GFS (NOAA, dominio público), el mismo modelo que el viento de los picos. El
ciclo `run`, las horas desde él (`hours`, cada 3 hasta 120) y el archivo del release que tiene las
baldosas. `later`: lo mismo del mismo ciclo de 120 a 252 horas cada 6, en `viento-<CICLO>-mas.bin`, para
que el viento dure lo que duran las olas (unos diez días); una app que no lo conoce lee lo de siempre. `waves`: la capa del WMTS de Copernicus Marine con las olas (su nombre lleva la versión del
producto, que cambia más o menos una vez por año: la app no la deja fija) y su última hora. Se pisa
cada 6 horas (Action `viento.yml`, `tools/wind.py`).

### `viento-<CICLO>.bin` — las baldosas

Dos niveles, uno detrás del otro desde `offset`: baldosas de 10° con un punto cada 0,25° (las costas) y
de 40° con un punto cada 1° (el océano). Cada una tiene `n` × `n` puntos desde su esquina suroeste
(latitud `-90 + fila × deg`, longitud `-180 + columna × deg`, los dos bordes incluidos; arriba de 90°
repite el polo) y ocupa `size` bytes: hora por hora, `u` y después `v` (hacia el este y hacia el norte),
por filas desde el sur, cada valor un entero de 8 bits con signo por `k` m/s. La baldosa de (lat, lon)
empieza en `offset + (fila × cols + columna) × size`, con `fila = ⌊(lat + 90) / deg⌋` y `columna =
⌊(lon + 180) / deg⌋`: el iPhone baja solo esos bytes (un pedido con Range) y una vez por ciclo. Quedan
el ciclo nuevo y el anterior, para que una app que leyó el `mapa.json` de antes encuentre su archivo.

### Release `viento-historia` — el viento de cada día que pasó

`<DÍA>.bin` (`2026-11-12.bin`), una foto por día del viento a 10 m de GFS para el "Hace un año" del mapa:
cada lugar a su mediodía (la hora UTC cada 3 más cerca del mediodía en la longitud del medio de la
baldosa: 15 UTC en Uruguay; 24 es las 00 UTC del día siguiente). Empieza con `SDV1`, la versión (1),
`n` (41), `k` en centésimas (30) y cuántas baldosas (2 bytes, little-endian); después, por baldosa, su
nivel (0: 10° a 0,25°; 1: 40° a 1°), su fila, su columna y su hora (un byte cada uno), y las baldosas en
ese orden, 2 × `n` × `n` bytes cada una (`u` y después `v`, como en `viento-<CICLO>.bin` pero de una sola
hora). Van las baldosas de 10° que tienen algún pico (`spots/r/`) y todas las de 40°: unos 490 KB por día.
Quedan los últimos 400 días; `mapa.json` dice cuáles hay en `history` (`first`, `last`, `count`). Cada corrida
de `viento.yml` agrega los que falten hasta ayer (ayer recién cuando NOAA publicó las 00 UTC de hoy).


## La salinidad del mar: `salinidad/` y los releases `salinidad` y `salinidad-historia`

Lo salada que está el agua en cada pico, para los teléfonos: la de Copernicus Marine GLO12
(`GLOBAL_ANALYSISFORECAST_PHY_001_024`, por hora, 1/12°, la superficie) en la celda de mar del pico, y GLORYS
(`GLOBAL_MULTIYEAR_PHY_001_030`, el reanálisis) para lo normal y para antes de junio de 2022. Las lee
`tools/salinidad.py` de los almacenes ARCO de Copernicus (sin cuenta), una vez por día para todos los picos, en el
segundo trabajo de `viento.yml`: los teléfonos no le piden nada a Copernicus ni a GloFAS, solo estos archivos.
Todas las salinidades van en décimas de g/kg, enteros (la de Copernicus, en unidades prácticas, por
35,16504 / 35), o `null` donde no hay dato. Los relojes no las leen.

### `salinidad/bocas.json` — el agua dulce cerca de cada pico

```json
{"v":1,"z":{"UY-MAL":{"TÍO TOM":["boca",0.2,16.6,-34.87708,-55.07708,"Arroyo del Potrero"], ...}, ...}}
```

Por zona, los picos a los que llega un río o una laguna: la clase (`boca`, a 1,5 km o menos de una
desembocadura de 3 m³/s o más; `cerca`, más lejos pero a su alcance), los km, su caudal medio en m³/s, dónde
pedirle a GloFAS el caudal del día (latitud y longitud, `null` si no hay de dónde) y su nombre (`null` si no
tiene). El alcance de una desembocadura es medio km por la raíz de su caudal medio, entre 1 y 15 km (el arroyo
Maldonado, 29 m³/s, 2,7 km; una laguna sin caudal, 1,5). Fuera de Uruguay es, de las que llegan, la que más
pesa (su caudal sobre la distancia al cuadrado); en Uruguay, cada pico a mano, con los arroyos, las lagunas y
el canal Andreoni. Las quebradas de costas desérticas a las que HydroRIVERS les da caudal, pero que están secas casi
todo el año, no cuentan (`DRY` en `tools/agua_dulce.py`: la de Chilca). Lo arma `tools/agua_dulce.py` en cada armado de las zonas (`zones.yml`), con las salidas al mar
de HydroRIVERS de `outlets.json` en el release `bocas` (`[lat, lon, caudal medio m³/s]`). Ese archivo se hace una vez
en una computadora, con los ocho continentes de HydroRIVERS (data.hydrosheds.org no deja bajarlos desde Actions):
`python3 tools/agua_dulce.py DIR --outlets outlets.json` y `gh release upload bocas outlets.json`. Sin el release,
`zones.yml` deja `bocas.json` como está. `--clases` vuelve a sacar las clases del mismo archivo, sin HydroRIVERS.

### Release `salinidad` — `<ZONA>.json`, el día (teléfonos)

```json
{"v":1,"dia":"2026-12-07","t0":1795737600,"d0":1793145600,
 "src":{"glo12":"202406","glorys":"202311","ventana":[1996,2025]},
 "c":[{"h":[251,250,...],"d":[248,...],"n":[[262,241,252,272,281], ...]}, ...],
 "s":{"TÍO TOM":{"c":0,"b":["boca",0.2,"Arroyo del Potrero"],"q":[12,11,...]},"LA BOCA":{"c":1}, ...}}
```

`c`, las celdas de mar de la zona (los picos que caen en la misma comparten la suya): `h`, la de cada hora
desde `t0` (las 00 UTC de `dia` menos 240 horas) hasta 240 horas después de las 00 de `dia`, 480 valores (las
últimas, `null` mientras GLO12 no llegue); `d`, la media de cada día de los 30 antes de `t0`, desde `d0`; `n`,
lo normal de cada mes de enero a diciembre: [media, percentil 10, 25, 75 y 90] de las medias de ese mes en
GLORYS en los 30 años de `ventana`, llevadas a GLO12 por lo que GLO12 da de más o de menos en los meses que
tienen los dos. `s`, por pico: `c`, su celda; `b`, si tiene agua dulce cerca, [clase, km, nombre] de
`bocas.json`; `q`, si su boca tiene caudal, el de GloFAS (Open-Meteo Flood, `river_discharge`) de cada día
desde `d0`, 50 días, en décimas de veces lo normal de ese mes (su media de 2016 a 2025). `src`, las versiones
de Copernicus de las que sale y los años de lo normal. Unos 20 KB por zona; se pisa cada día hacia las 05:20 UTC
y el teléfono lo baja una vez por día.

### Release `salinidad-historia` — cada día que pasó

`<ZONA>.json`, para las sesiones de antes de lo que cubre el del día (el teléfono lo baja solo entonces,
unos 240 KB):

```json
{"v":1,"d0":1262304000,"src":{"glo12":"202406","glorys":"202311"},
 "c":[[252,249,...], ...],"s":{"TÍO TOM":{"c":0,"q0":1451606400,"q":[9,10,...]},"LA BOCA":{"c":1}, ...}}
```

Por celda, la media de cada día desde `d0` (1/1/2010) hasta el fin del mes pasado: GLORYS llevado a GLO12
(como lo normal) hasta el 31/5/2022 y GLO12 desde el 1/6/2022. Por pico, su celda y, si su boca tiene
caudal, el de cada día desde `q0` (1/1/2016) como en el del día. Se pone al día el día 5 de cada mes: agrega
el mes que pasó, o se rehace entero si cambió una versión o un pico.

`estado.json`, de lo que salen los otros: `s`, por pico (`ZONA/PICO`), su celda `c` ([latitud, longitud] de
la grilla), `o` (lo que se le suma a GLORYS para llevarlo a GLO12, en unidades prácticas) y `n` (lo normal en
g/kg, como en el del día); `q`, por boca (`"lat,lon"` de `bocas.json`), su caudal normal de cada mes en m³/s;
`src`. Lo normal se rehace entero cuando cambia una versión de Copernicus (su nombre la lleva, `_202406`, y
cada corrida busca la más nueva en su catálogo STAC) o cuando GLORYS tiene un año entero más (la ventana
corre un año); si no, solo se calculan los picos nuevos, al día siguiente de agregarlos. `caudal.json`: por boca, `q0` y el caudal de cada
día en m³/s desde el 1/1/2016; cada corrida baja el de las bocas que falten con lo que sobra de 7.000
llamadas de Open-Meteo (unas 285 por boca).

## Logos y portadas: `marcas/`

El logo y la portada de cada fotógrafo, escuela o coach, para los teléfonos (Fotos y Coaches y escuelas). Cada uno
pone dos imágenes arriba de su carpeta de Google Drive, una llamada `logo` y otra `portada` (o `cover`, `capa`;
jpg, png o webp), y las cambia cuando quiere; los fotógrafos, en la de sus álbumes, y las escuelas y coaches, en la
del código (el `folder` de cada una en `clases/escuelas.json`). `tools/marcas.py` (`marcas.yml`, una vez por día y
cuando cambia una lista) las copia chicas: el logo cuadrado de 256 px, la portada con su forma y 1200 px como mucho
del lado más largo, en JPEG. De dos con el mismo nombre va la subida última. Los teléfonos no le piden estas imágenes
a Drive. Drive cambia una imagen pero no la saca: si la carpeta ya no tiene logo o portada, queda la de antes (así queda
lo que alguien tenía antes de ponerlo en su carpeta), y se van al salir de la lista. Una carpeta en la que cualquiera puede
agregar archivos no se toma.

### `marcas/marcas.json` — de quién es cada archivo (teléfonos)

```json
{"clases": {"ejemplo": {"cover": "clases-ejemplo-portada-0b1c2d3e.jpg", "logo": "clases-ejemplo-logo-77aa01bc.jpg"}},
 "fotos": {"vistaleste": {"logo": "fotos-vistaleste-logo-3fa9c2e1.jpg"}}}
```

`fotos` va por el `id` del fotógrafo y `clases` por el de la escuela o el coach; cada uno con `logo`, `cover` o los
dos. Los archivos están en `marcas/` y llevan en el nombre el comienzo del md5 del original: una imagen nueva es un
archivo nuevo, y un teléfono puede guardar el que bajó sin preguntar si cambió.

## Cámaras en vivo: `camaras/camaras.json` (teléfonos)

```json
[{"spot": "UY-MAL/PLAYA GRANDE", "name": "SkylineWebcams", "url": "https://www.skylinewebcams.com/en/webcam/uruguay/maldonado/piriapolis/playa-grande.html#live"},
 {"spot": "PE-LLB/CHICAMA", "name": "SkylineWebcams · Playa", "url": "https://www.skylinewebcams.com/webcam/peru/department-of-la-libertad/ascope-province/playa-de-chicama.html#live"},
 {"spot": "AR-BAN/SAN BERNARDO", "name": "YouTube · Paseos y Turismo", "url": "https://www.youtube.com/watch?v=ONhWpU8JbWQ", "youtube": "ONhWpU8JbWQ"}]
```

El botón «Cámara en vivo» de la página de un pico, en el iPhone y en Android. Con `youtube` (el id del directo, los 11
caracteres de su dirección), la app muestra el video en una página suya, con el reproductor de YouTube: solo en las que
su dueño deja incrustar. Sin `youtube`, abre la página de la cámara, la de su dueño, en el navegador, sin incrustarla.
Si en esa página el video queda más abajo de la primera pantalla, `url` termina en el lugar donde está: el id de un
elemento (`#live`), un texto de al lado (`#:~:text=Live%20video`) o los dos juntos (`#id:~:text=…`: el id, si no encuentra
el texto), así se abre con el video a la vista.
Si un directo se reinicia con otro id, cambiar `youtube` acá. `spot` es el id del pico (`REGIÓN/nombre`, como en
`seeds/spots/<REGIÓN>.csv`), `name` lo que dice el menú cuando el pico tiene más de una (distinto en cada una) y `url`
la página, en https. Solo cámaras que cualquiera ve gratis y sin cuenta. Para sumar o sacar una: cambiar esta lista y
subirla a `main`; `tools/check_camaras.py` la revisa (lo corre «Logos y portadas», que además pone al día
`novedades.json`), y los teléfonos la toman la próxima vez que se abren. Una cámara mal escrita la saltean; una lista que
no se lee, o mientras no la bajaron, muestran la que traen (la de la versión de la app).

## Videos de los picos: `videos/videos.json` (teléfonos)

```json
[{"spot": "UY-MAL/LA POSTA", "name": "LA POSTA · Surf Dawn", "url": "https://www.youtube.com/watch?v=abcdefghijk", "youtube": "abcdefghijk"}]
```

El botón del video en la barra de la página de un pico, en el iPhone y en Android: un video de YouTube del pico, que la
app muestra en una página suya con el reproductor de YouTube, como una cámara que se puede incrustar. El mismo formato
que `camaras/camaras.json`: `spot` es el id del pico, `name` lo que dice debajo del video (distinto en cada video de un
mismo pico), `url` la página del video en YouTube y `youtube` su id (los 11 caracteres de su dirección). Un pico sin
video no muestra el botón. Para sumar uno: una línea en esta lista, subida a `main`; `python3 tools/check_camaras.py
videos/videos.json` la revisa, y los teléfonos la toman la próxima vez que se abren, sin versión nueva. Un video mal
escrito lo saltean; una lista que no se lee, o mientras no la bajaron, muestran la que traen.

## Qué cambió: `novedades.json` (teléfonos)

```json
{"v": 1,
 "fotos": {"t": 1797276388, "h": "0b1c2d3e4f5a"},
 "clases": {"t": 1797766423, "h": "77aa01bc2d3e"},
 "marcas": {"t": 1797766371, "h": "3fa9c2e15b6d"},
 "picos": {"t": 1797767099, "h": "9e8d7c6b5a4f"},
 "costas": {"t": 1798488000, "h": "1f0e2d3c4b5a"},
 "camaras": {"t": 1797807835, "h": "e7bd4065977a"},
 "videos": {"t": 1797871113, "h": "5c1d2e3f4a5b"}}
```

Cuándo cambió (`t`, segundos UTC) cada lista que miran los teléfonos: `fotos` (`fotos/*.json`), `clases`
(`clases/escuelas.json`), `marcas` (`marcas/marcas.json`), `picos` (`spots/idx.json` y `spots/idx/`), `costas`
(`spots/costa/`), `camaras` (`camaras/camaras.json`) y `videos` (`videos/videos.json`). Un teléfono pide este archivo al abrirse, a lo sumo cada 10 minutos, y baja solo la lista que cambió desde que la leyó; una leída menos de
30 minutos después del cambio la vuelve a pedir, porque GitHub Pages guarda cada archivo 10 minutos. Por las dudas mira
igual las tres primeras una vez por día, y los picos y las costas una vez por semana. `h` es lo que dicen los archivos, para que
`tools/novedades.py` sepa si cambiaron. Lo corren `zones.yml` y `marcas.yml` al publicar; después de cambiar una lista a
mano, mirar que «Logos y portadas» haya terminado bien. Las versiones de las apps sin esto siguen pidiendo cada lista.
