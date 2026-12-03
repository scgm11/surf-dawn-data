# Validación de los modelos de olas y viento

Ventana: **2026-11-03 a 2026-12-03** (UTC), hora a hora. Generado el 2026-12-03 09:01 UTC por `validate/run.py` (ver `validate/README.md`).

**Olas.** Cada región se compara con hasta 3 boyas a menos de 150 km de alguno de sus picos (la más cercana primero). Todos los modelos se miden sobre las mismas horas. Se elige sólo entre los modelos que dan **período pico** (el reloj muestra el período y puntúa las horas con él): ECMWF WAM, GFS-Wave 0,16°, GFS-Wave 0,25° (GFS-Wave 0,16° sólo entre 15°S y 52,5°N). MFWAM y DWD EWAM sólo dan período medio en Open-Meteo: se miden para informar y no se eligen. El mejor es el de menor `hs_rmse` con |sesgo| ≤ 15 % (empates de 0.01 m: menor error de período pico `tp_mae`, después menor error de dirección). La confianza mira las horas (≥ 480 alta, ≥ 240 media), cuánto peor es el modelo de hoy (≥ 10 % alta, ≥ 5 % media), que la mayoría de las boyas coincida y que la boya más cercana esté a ≤ 100 km (alta). Sólo se sugiere cambiar con confianza alta o media; las regiones sin boyas siguen con la regla por defecto (GFS-Wave 0,16° en su dominio, si no 0,25°).

**Viento.** Igual, con hasta 3 estaciones (boyas y estaciones costeras) a menos de 150 km: viento a 10 m de los modelos de Open-Meteo contra la estación llevada a 10 m. El mejor es el de menor rmse de velocidad con |sesgo| ≤ 20 %; se cambia de `gfs_seamless` sólo con confianza alta o media (mismas reglas).

## Resumen

- Regiones: **217**; con boyas de olas: **81**; con estaciones de viento: **50**.
- Olas, regiones con boyas por fuente: Copernicus Marine In Situ 50, CDIP 23, NOAA NDBC 14, AODN / IMOS 14, Marine Institute 4.
- Olas, mejor modelo elegible: ECMWF WAM 60, GFS-Wave 0,25° 12, GFS-Wave 0,16° 5, ninguno 4.
- Olas, confianza: alta 49, media 7, baja 25.
- Viento, regiones con estaciones por fuente: Copernicus Marine In Situ 26, NOAA NDBC 25, Marine Institute 4.
- Viento, mejor modelo: GFS 24, ECMWF IFS 7, ICON 7, GEM 4, UKMO 4, Météo-France 2, JMA 1, ninguno 1.
- Viento, confianza: alta 17, media 14, baja 19.
- Sugerencias (`models-suggested.csv`): **44** regiones (41 cambian olas, 17 cambian viento).
- Open-Meteo: 76 pedidos, 557 ubicaciones, ~1153 llamadas ponderadas como las cuenta la API (Forecast 23 pedidos, 170 llamadas; Marine 53 pedidos, 983 llamadas; límite gratuito 10.000/día).

## Fuentes

| Fuente | Datos | Licencia | Esta corrida |
|---|---|---|---|
| CDIP | Coastal Data Information Program, Scripps Institution of Oceanography (UCSD); ERDDAP `wave_agg` | uso libre, se agradece el crédito a CDIP | 77 estaciones, 76 con ≥ 72 h de Hs, 0 con ≥ 72 h de viento |
| AODN / IMOS | Boyas de olas de Australia (IMOS, estados y universidades), parquet `wave_buoy_realtime_nonqc` | CC BY 4.0 | 83 estaciones, 52 con ≥ 72 h de Hs, 0 con ≥ 72 h de viento |
| Marine Institute | Irish Wave Buoy Network, ERDDAP `IWaveBNetwork30Min`, y boyas meteorológicas M2–M6 (`IWBNetwork`, con viento) | CC BY 4.0 | 4 estaciones, 4 con ≥ 72 h de Hs, 4 con ≥ 72 h de viento |
| NOAA NDBC | National Data Buoy Center, `realtime2` (boyas, C-MAN y estaciones costeras con viento; incluye socios: PNBOIA, Canadá, etc.) | dominio público | 469 estaciones, 122 con ≥ 72 h de Hs, 285 con ≥ 72 h de viento |
| Copernicus Marine In Situ | `INSITU_GLO_PHYBGCWAV_DISCRETE_MYNRT_013_030`, archivos diarios `latest`: boyas de Europa (CANDHIS, Puertos del Estado, Cefas…), Marruecos, Canarias y del GTS; necesita cuenta (secretos `COPERNICUSMARINE_SERVICE_USERNAME` y `_PASSWORD`) | licencia de Copernicus Marine (libre, con crédito) | 269 estaciones, 251 con ≥ 72 h de Hs, 62 con ≥ 72 h de viento |

Boyas publicadas por dos fuentes (se usa una): cdip:150 = ndbc:41110, cdip:132 = ndbc:41112, cdip:134 = ndbc:41114, cdip:181 = ndbc:41115, cdip:194 = ndbc:41117, cdip:250 = ndbc:41120, cdip:249 = ndbc:41121, cdip:217 = ndbc:41159, cdip:279 = ndbc:42354, cdip:260 = ndbc:44085, cdip:243 = ndbc:44086, cdip:240 = ndbc:44087, cdip:171 = ndbc:44088, cdip:209 = ndbc:44091, cdip:192 = ndbc:44095, cdip:154 = ndbc:44097, cdip:160 = ndbc:44098, cdip:147 = ndbc:44099, cdip:430 = ndbc:44100, cdip:036 = ndbc:46211, cdip:029 = ndbc:46214, cdip:076 = ndbc:46215, cdip:071 = ndbc:46218, cdip:067 = ndbc:46219, cdip:028 = ndbc:46221, cdip:092 = ndbc:46222, cdip:045 = ndbc:46224, cdip:100 = ndbc:46225, cdip:139 = ndbc:46229, cdip:156 = ndbc:46236, cdip:142 = ndbc:46237, cdip:162 = ndbc:46243, cdip:168 = ndbc:46244, cdip:179 = ndbc:46248, cdip:203 = ndbc:46251, cdip:213 = ndbc:46253, cdip:201 = ndbc:46254, cdip:220 = ndbc:46258, cdip:153 = ndbc:46266, cdip:248 = ndbc:46267, cdip:271 = ndbc:46277, cdip:284 = ndbc:46285, cdip:285 = ndbc:46286, cdip:106 = ndbc:51201, cdip:098 = ndbc:51202, cdip:188 = ndbc:51206, cdip:189 = ndbc:51209, cdip:233 = ndbc:51211, cdip:265 = ndbc:41122, cdip:191 = ndbc:46232, cdip:143 = ndbc:41113, cdip:433 = ndbc:44056, cdip:262 = ndbc:46274, cdip:201 = ndbc:LJPC1, cdip:171 = ndbc:44014, cdip:273 = ndbc:51214, cdip:215 = ndbc:46256, cdip:264 = ndbc:46275, cdip:221 = ndbc:44090, cdip:200 = ndbc:41108, ndbc:42033 = ndbc:42034, cdip:263 = ndbc:44084, cdip:103 = ndbc:46268, cmems:Europlatform2 = cmems:Europlatform3, cmems:IJmuidenMunitiestort = cmems:IJmuidenMunitiestort2, cmems:K13a = cmems:K13a2, cmems:K13a = cmems:K13a3, cmems:LichteilandGoeree1 = cmems:LichteilandGoeree2, cmems:Schouwenbank = cmems:Schouwenbank2, cmems:MaeslantkeringZeezijdeNoordMeetpaal = cmems:MaeslantkeringZeezijdeZuidMeetpaal, cmems:4600207 = cmems:46207, cmems:4400258 = cmems:44258, cmems:4600304 = cmems:46304, cmems:4600131 = cmems:46131.

Estaciones de viento repetidas (se usa una): ndbc:CPMW1 = ndbc:CPNW1, ndbc:MZXC1 = ndbc:UPBC1, ndbc:NAXR1 = ndbc:PTCR1, ndbc:FSKM2 = ndbc:44080, ndbc:LJAC1 = ndbc:LJPC1, ndbc:DILA1 = ndbc:DPHA1, ndbc:42033 = ndbc:42034, cmems:4400258 = cmems:44258, cmems:4600304 = cmems:46304, cmems:4600207 = cmems:46207, cmems:4600131 = cmems:46131.

## Olas

### Por país

| País | Regiones con boyas | Gana |
|---|---|---|
| Estados Unidos | 22 | ECMWF WAM 14, GFS-Wave 0,25° 4, GFS-Wave 0,16° 2, ninguno 2 |
| Australia | 18 | ECMWF WAM 13, GFS-Wave 0,25° 3, ninguno 2 |
| Reino Unido | 7 | ECMWF WAM 6, GFS-Wave 0,16° 1 |
| Portugal | 7 | ECMWF WAM 6, GFS-Wave 0,25° 1 |
| España | 6 | ECMWF WAM 6 |
| Francia | 5 | ECMWF WAM 3, GFS-Wave 0,16° 1, GFS-Wave 0,25° 1 |
| Canadá | 2 | ECMWF WAM 2 |
| Irlanda | 2 | ECMWF WAM 2 |
| Puerto Rico | 2 | ECMWF WAM 2 |
| Alemania | 1 | GFS-Wave 0,25° 1 |
| Dinamarca | 1 | GFS-Wave 0,25° 1 |
| Guadalupe | 1 | ECMWF WAM 1 |
| Islandia | 1 | GFS-Wave 0,25° 1 |
| Italia | 1 | ECMWF WAM 1 |
| Corea del Sur | 1 | ECMWF WAM 1 |
| Martinica | 1 | GFS-Wave 0,16° 1 |
| México | 1 | ECMWF WAM 1 |
| Países Bajos | 1 | ECMWF WAM 1 |
| Reunión | 1 | ECMWF WAM 1 |

### Regiones con boyas

Métricas del mejor modelo elegible (o del de hoy si ninguno califica). `Tp` es el sesgo de período del modelo contra el período pico de la boya: ECMWF WAM con su `wave_peak_period`; ᵖ: GFS-Wave no da período pico en Open-Meteo y se usa su `wave_period`, que es el del sistema de olas principal (se comporta como un pico). *No elegible*: MFWAM o EWAM cuando tienen menos error de altura que el elegido (sólo dan período medio, así que no se usan). ⇐ = se sugiere cambiar (en `models-suggested.csv`). Las regiones fijas (issue #7) se validan sólo para informar.

| Región | Boyas | Mejor | n | rmse m | sesgo | SI | Tp s | dir ° | Hoy | rmse hoy | No elegible | Confianza |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MX-BCN | cdip:191 (28 km)<br>cdip:201 (40 km)<br>cdip:220 (43 km) | ECMWF WAM | 2181 | 0.37 | +12 % | 0.20 | 0.7 | 15 | ECMWF WAM | 0.37 | MFWAM 0.29 | alta |
| PR-NW | cdip:181 (2 km)<br>cdip:249 (40 km)<br>ndbc:41053 (103 km) | ECMWF WAM ⇐ | 2178 | 0.18 | +2 % | 0.17 | 0.3 | 17 | GFS-Wave 0,16° | 0.22 | — | alta |
| PR-N | ndbc:41053 (5 km)<br>cdip:249 (23 km)<br>cdip:181 (85 km) | ECMWF WAM ⇐ | 2178 | 0.18 | +2 % | 0.17 | 0.3 | 17 | GFS-Wave 0,16° | 0.22 | — | alta |
| GP-ALL | cmems:4100134 (17 km) | ECMWF WAM | 198 | 0.11 | +0 % | 0.09 | — | 14 | GFS-Wave 0,16° | 0.32 | — | baja |
| MQ-ALL | cmems:4100098 (1 km)<br>cmems:4100099 (66 km) | GFS-Wave 0,16° | 1415 | 0.21 | -12 % | 0.11 | —ᵖ | 10 | GFS-Wave 0,16° | 0.21 | MFWAM 0.17 | baja |
| US-CA-SD | cdip:153 (1 km)<br>cdip:262 (1 km)<br>cdip:201 (1 km) | ninguno | 2180 | 0.49 | -29 % | 0.28 | 0.5ᵖ | 38 | GFS-Wave 0,16° | 0.49 | MFWAM 0.31 | baja |
| US-CA-OC | cdip:284 (2 km)<br>cdip:271 (8 km)<br>cdip:264 (11 km) | ninguno | 2163 | 0.29 | +20 % | 0.17 | 0.1 | 26 | ECMWF WAM | 0.29 | MFWAM 0.20 | baja |
| US-CA-LA | cdip:103 (2 km)<br>cdip:028 (19 km)<br>ndbc:46025 (34 km) | ECMWF WAM | 2019 | 0.19 | +6 % | 0.14 | 0.4 | 19 | ECMWF WAM | 0.19 | — | alta |
| US-CA-SB | cdip:071 (26 km)<br>ndbc:46025 (34 km)<br>cdip:028 (37 km) | ECMWF WAM | 2170 | 0.28 | +4 % | 0.14 | 0.3 | 16 | ECMWF WAM | 0.28 | — | alta |
| US-CA-CEN | cdip:076 (8 km)<br>cmems:46011 (28 km)<br>ndbc:46011 (34 km) | GFS-Wave 0,16° ⇐ | 1559 | 0.31 | +1 % | 0.12 | 0.1ᵖ | 15 | ECMWF WAM | 0.54 | — | alta |
| US-CA-SC | cdip:156 (14 km)<br>ndbc:46042 (31 km)<br>cmems:46012 (61 km) | ECMWF WAM | 2117 | 0.65 | +9 % | 0.20 | 0.5 | 8 | ECMWF WAM | 0.65 | — | baja |
| US-CA-SF | cdip:142 (9 km)<br>ndbc:46026 (22 km)<br>cmems:46012 (36 km) | ECMWF WAM | 2121 | 0.58 | +10 % | 0.18 | 0.3 | 12 | ECMWF WAM | 0.58 | — | baja |
| US-CA-NOR | ndbc:46014 (18 km)<br>cdip:168 (18 km)<br>ndbc:46022 (22 km) | ECMWF WAM | 2159 | 0.49 | -5 % | 0.12 | -0.2 | 14 | ECMWF WAM | 0.49 | MFWAM 0.42 | alta |
| US-PNW | cdip:270 (7 km)<br>cdip:162 (9 km)<br>cdip:036 (10 km) | ECMWF WAM | 1675 | 0.44 | +2 % | 0.13 | -0.0 | 11 | ECMWF WAM | 0.44 | MFWAM 0.41 | media |
| US-GULF | ndbc:42033 (4 km)<br>cdip:252 (21 km)<br>ndbc:42035 (35 km) | ECMWF WAM | 1520 | 0.22 | -10 % | 0.22 | -0.4 | 18 | ECMWF WAM | 0.22 | — | alta |
| US-FL | cdip:265 (2 km)<br>cdip:143 (6 km)<br>cdip:134 (12 km) | GFS-Wave 0,25° | 2181 | 0.21 | +10 % | 0.21 | 0.1ᵖ | 21 | GFS-Wave 0,16° | 0.22 | — | baja |
| US-FL-PAN | ndbc:42357 (19 km)<br>ndbc:42012 (24 km)<br>cdip:279 (89 km) | ECMWF WAM | 2162 | 0.16 | -2 % | 0.16 | -0.3 | 21 | ECMWF WAM | 0.16 | — | alta |
| US-SE | cdip:433 (5 km)<br>cdip:150 (10 km)<br>cdip:430 (17 km) | GFS-Wave 0,25° | 2181 | 0.31 | -6 % | 0.25 | -0.1ᵖ | 17 | GFS-Wave 0,25° | 0.31 | — | baja |
| US-SC-GA | ndbc:41067 (12 km)<br>ndbc:41065 (16 km)<br>ndbc:41076 (28 km) | GFS-Wave 0,16° | 1945 | 0.20 | -8 % | 0.17 | -0.9ᵖ | 17 | GFS-Wave 0,16° | 0.20 | MFWAM 0.19 | baja |
| US-MID | cdip:263 (1 km)<br>cdip:147 (23 km)<br>cdip:430 (60 km) | GFS-Wave 0,25° | 2081 | 0.26 | -4 % | 0.23 | -0.4ᵖ | 22 | GFS-Wave 0,25° | 0.26 | — | baja |
| US-NE | ndbc:44007 (12 km)<br>ndbc:44029 (12 km)<br>ndbc:44030 (16 km) | ECMWF WAM | 1702 | 0.20 | +5 % | 0.24 | 0.5 | 28 | ECMWF WAM | 0.20 | — | baja |
| US-NY-NJ | ndbc:44065 (23 km)<br>cdip:209 (28 km)<br>ndbc:44025 (41 km) | ECMWF WAM | 2146 | 0.20 | +0 % | 0.15 | -0.5 | 27 | ECMWF WAM | 0.20 | — | alta |
| US-HI-OAN | cdip:106 (6 km) | ECMWF WAM ⇐ | 727 | 0.20 | +3 % | 0.08 | -0.5 | 28 | GFS-Wave 0,16° | 0.57 | — | alta |
| US-HI-OAS | cdip:238 (6 km)<br>cdip:233 (10 km) | ECMWF WAM | 946 | 0.26 | -0 % | 0.24 | 1.8 | 29 | ECMWF WAM | 0.26 | — | baja |
| US-HI-MAU | cdip:098 (116 km)<br>cdip:188 (149 km) | ECMWF WAM | 1454 | 0.33 | -9 % | 0.09 | -0.5 | 21 | ECMWF WAM | 0.33 | — | media |
| US-HI-MAS | cdip:233 (140 km) | ECMWF WAM | 727 | 0.23 | +8 % | 0.23 | 2.3 | 23 | ECMWF WAM | 0.23 | — | media |
| US-HI-KAU | cdip:238 (143 km) | GFS-Wave 0,25° | 219 | 0.31 | +13 % | 0.17 | -0.4ᵖ | 31 | ECMWF WAM | 0.33 | — | baja |
| CA-BC-VI | ndbc:46087 (31 km)<br>cmems:4600207 (118 km) | ECMWF WAM | 1435 | 0.47 | +2 % | 0.13 | 0.2 | 19 | ECMWF WAM | 0.47 | — | alta |
| CA-NS | cmems:4400258 (10 km) | ECMWF WAM ⇐ | 719 | 0.22 | +10 % | 0.15 | -0.3 | 19 | GFS-Wave 0,16° | 0.24 | — | media |
| AU-QLD-SC | cmems:55045 (5 km)<br>cmems:55030 (8 km)<br>cmems:55027 (17 km) | ninguno | 1821 | 0.26 | +16 % | 0.22 | -0.3ᵖ | 18 | GFS-Wave 0,25° | 0.26 | MFWAM 0.18 | baja |
| AU-QLD-GC | cmems:55050 (2 km)<br>cmems:55036 (2 km)<br>cmems:55037 (3 km) | GFS-Wave 0,25° | 1785 | 0.30 | +11 % | 0.28 | -0.1ᵖ | 23 | GFS-Wave 0,25° | 0.30 | — | alta |
| AU-NSW-NR | cmems:55037 (2 km)<br>cmems:55017 (8 km)<br>cmems:55057 (11 km) | ECMWF WAM ⇐ | 1633 | 0.25 | +9 % | 0.16 | -0.4 | 21 | GFS-Wave 0,25° | 0.36 | — | alta |
| AU-NSW-MN | cmems:55018 (15 km)<br>cmems:55019 (15 km)<br>aodn:wooli (22 km) | ECMWF WAM | 1642 | 0.28 | +10 % | 0.16 | -0.5 | 18 | GFS-Wave 0,25° | 0.27 | — | baja |
| AU-NSW-NC | aodn:collaroy-narrabeen (22 km)<br>cmems:55024 (25 km)<br>cmems:55022 (108 km) | ECMWF WAM ⇐ | 1731 | 0.49 | +6 % | 0.31 | -0.6 | 25 | GFS-Wave 0,25° | 0.57 | — | alta |
| AU-NSW-SYD | aodn:collaroy-narrabeen (1 km)<br>cmems:55024 (9 km)<br>cmems:55022 (32 km) | ECMWF WAM ⇐ | 1731 | 0.49 | +6 % | 0.31 | -0.6 | 25 | GFS-Wave 0,25° | 0.57 | — | alta |
| AU-NSW-SC | aodn:tathra (2 km)<br>aodn:bengello (3 km)<br>cmems:55014 (10 km) | ECMWF WAM ⇐ | 1956 | 0.45 | +8 % | 0.33 | -0.7 | 22 | GFS-Wave 0,25° | 0.48 | — | media |
| AU-VIC-SC | aodn:apollo-bay (32 km)<br>aodn:inverloch (115 km)<br>aodn:bob (146 km) | ECMWF WAM ⇐ | 1981 | 0.27 | +10 % | 0.11 | 0.4 | 12 | GFS-Wave 0,25° | 0.33 | — | alta |
| AU-VIC-PI | aodn:inverloch (44 km)<br>aodn:apollo-bay (97 km)<br>aodn:wilsons-prom (147 km) | ECMWF WAM ⇐ | 1978 | 0.28 | +14 % | 0.12 | 0.5 | 16 | GFS-Wave 0,25° | 0.35 | — | alta |
| AU-VIC-W | aodn:port-fairy (3 km)<br>aodn:cape-bridgewater (12 km)<br>aodn:apollo-bay (16 km) | ECMWF WAM ⇐ | 1980 | 0.28 | +10 % | 0.10 | 0.1 | 17 | GFS-Wave 0,25° | 0.47 | — | alta |
| AU-TAS | cmems:55026 (19 km) | ECMWF WAM ⇐ | 485 | 0.27 | -1 % | 0.09 | -0.1 | 12 | GFS-Wave 0,25° | 0.40 | MFWAM 0.25 | alta |
| AU-SA | aodn:victor-harbouroffshore (9 km)<br>cmems:55040 (52 km) | ECMWF WAM | 1329 | 0.27 | -8 % | 0.12 | 0.2 | 15 | ECMWF WAM | 0.27 | MFWAM 0.19 | baja |
| AU-SA-ADL | aodn:brighton (14 km)<br>aodn:north-kangaroo-island (140 km) | GFS-Wave 0,25° | 1413 | 0.24 | -9 % | 0.25 | -0.2ᵖ | 29 | ECMWF WAM | 0.23 | MFWAM 0.17 | baja |
| AU-SA-EYR | aodn:ceduna (69 km) | ECMWF WAM ⇐ | 726 | 0.21 | -11 % | 0.11 | 0.4 | 9 | GFS-Wave 0,25° | 1.13 | — | alta |
| AU-WA-MR | aodn:bunbury (43 km)<br>aodn:augusta-offshore (44 km) | GFS-Wave 0,25° | 1155 | 0.63 | +12 % | 0.41 | -0.5ᵖ | 7 | GFS-Wave 0,25° | 0.63 | — | baja |
| AU-WA-PER | cmems:Cottesloe (7 km)<br>aodn:hillarys (10 km)<br>aodn:woodmans-point-f-a-d-0-5 (36 km) | ECMWF WAM ⇐ | 1310 | 0.18 | +6 % | 0.09 | 0.2 | 17 | GFS-Wave 0,25° | 0.35 | MFWAM 0.18 | alta |
| AU-WA-NW | aodn:dongara-inshore (49 km)<br>aodn:dongara-offshore (50 km) | ninguno | 209 | 0.48 | +22 % | 0.17 | -0.2ᵖ | 14 | GFS-Wave 0,25° | 0.48 | — | baja |
| AU-WA-GAS | aodn:coral-bay-0-2 (85 km) | ECMWF WAM ⇐ | 727 | 0.22 | -5 % | 0.13 | 0.1 | 19 | GFS-Wave 0,25° | 0.45 | MFWAM 0.20 | alta |
| KR-ALL | cmems:2200310 (29 km)<br>cmems:2200107 (40 km)<br>cmems:2200187 (57 km) | ECMWF WAM ⇐ | 2088 | 0.22 | -2 % | 0.16 | -0.5 | 29 | GFS-Wave 0,16° | 0.34 | — | alta |
| RE-ALL | cmems:1400014 (13 km) | ECMWF WAM ⇐ | 242 | 0.20 | +10 % | 0.14 | 0.1 | 20 | GFS-Wave 0,25° | 0.41 | — | media |
| FR-PBA | cmems:6200079 (1 km)<br>cmems:6200066 (6 km)<br>cmems:PasaiaII-coast-buoy (9 km) | ECMWF WAM ⇐ | 1870 | 0.23 | +5 % | 0.15 | -0.2 | 8 | GFS-Wave 0,16° | 0.33 | — | alta |
| FR-HOS | cmems:6200066 (12 km)<br>cmems:6200079 (25 km)<br>cmems:Donostia-buoy (43 km) | ECMWF WAM ⇐ | 1871 | 0.26 | +5 % | 0.15 | 0.1 | 10 | GFS-Wave 0,16° | 0.53 | — | alta |
| FR-GIR | cmems:6200064 (14 km)<br>cmems:6200066 (33 km)<br>cmems:6200024 (132 km) | ECMWF WAM ⇐ | 1863 | 0.27 | +3 % | 0.14 | 0.2 | 10 | GFS-Wave 0,16° | 0.47 | — | alta |
| FR-VEN | cmems:6200067 (11 km)<br>cmems:6200251 (44 km)<br>cmems:6200078 (66 km) | GFS-Wave 0,25° ⇐ | 1795 | 0.32 | +1 % | 0.20 | —ᵖ | 11 | GFS-Wave 0,16° | 0.37 | — | alta |
| FR-BRE | cmems:6200069 (17 km)<br>cmems:6200074 (32 km)<br>cmems:6200078 (44 km) | GFS-Wave 0,16° | 1869 | 0.41 | -2 % | 0.21 | —ᵖ | 8 | GFS-Wave 0,16° | 0.41 | DWD EWAM 0.36 | baja |
| ES-PV | cmems:Bilbao-station (4 km)<br>cmems:Bilbao-coast-buoy (5 km)<br>cmems:PasaiaII-coast-buoy (8 km) | ECMWF WAM ⇐ | 2173 | 0.36 | -5 % | 0.22 | 0.2 | 11 | GFS-Wave 0,16° | 0.44 | — | alta |
| ES-CAN | cmems:Bilbao-coast-buoy (28 km)<br>cmems:Bilbao-station (32 km)<br>cmems:6201030 (35 km) | ECMWF WAM ⇐ | 1819 | 0.39 | -6 % | 0.19 | 0.3 | 11 | GFS-Wave 0,16° | 0.51 | — | alta |
| ES-AST | cmems:Gijon-coast-buoy (8 km)<br>cmems:6200025 (22 km)<br>cmems:6200082 (84 km) | ECMWF WAM ⇐ | 2121 | 0.28 | -3 % | 0.12 | 0.0 | 16 | GFS-Wave 0,16° | 0.52 | — | alta |
| ES-GAL | cmems:6201070 (4 km)<br>cmems:6200083 (35 km)<br>cmems:6200084 (50 km) | ECMWF WAM ⇐ | 1841 | 0.35 | -6 % | 0.12 | -0.1 | 17 | GFS-Wave 0,16° | 0.52 | — | alta |
| ES-AND | cmems:6200085 (54 km)<br>cmems:Faro-coast-buoy (131 km) | ECMWF WAM ⇐ | 1440 | 0.23 | -7 % | 0.16 | -0.5 | 21 | GFS-Wave 0,16° | 0.26 | — | alta |
| ES-CN-W | cmems:1300130 (12 km) | ECMWF WAM ⇐ | 719 | 0.16 | +2 % | 0.12 | 0.1 | 17 | GFS-Wave 0,16° | 0.31 | — | alta |
| PT-NOR | cmems:Leixoes-coast-buoy (19 km)<br>cmems:6200084 (56 km) | ECMWF WAM ⇐ | 1071 | 0.25 | -2 % | 0.09 | -0.4 | 15 | GFS-Wave 0,16° | 0.45 | — | alta |
| PT-CEN | cmems:6200199 (8 km)<br>cmems:Leixoes-coast-buoy (48 km)<br>cmems:6200084 (144 km) | ECMWF WAM ⇐ | 1798 | 0.26 | -2 % | 0.10 | -0.2 | 13 | GFS-Wave 0,16° | 0.56 | — | alta |
| PT-PEN | cmems:6200199 (14 km)<br>cmems:Sines-coast-buoy (140 km) | ECMWF WAM ⇐ | 1451 | 0.29 | -5 % | 0.11 | -0.1 | 12 | GFS-Wave 0,16° | 0.56 | MFWAM 0.28 | alta |
| PT-ERI | cmems:6200199 (63 km)<br>cmems:Sines-coast-buoy (120 km) | ECMWF WAM ⇐ | 1451 | 0.29 | -5 % | 0.11 | -0.1 | 12 | GFS-Wave 0,16° | 0.56 | MFWAM 0.28 | alta |
| PT-LIS | cmems:Sines-coast-buoy (67 km)<br>cmems:6200199 (80 km) | ECMWF WAM ⇐ | 1451 | 0.29 | -5 % | 0.11 | -0.1 | 12 | GFS-Wave 0,16° | 0.56 | MFWAM 0.28 | alta |
| PT-ALG | cmems:Sines-coast-buoy (11 km)<br>cmems:Faro-coast-buoy (88 km) | ECMWF WAM ⇐ | 1448 | 0.27 | -6 % | 0.14 | -0.4 | 16 | GFS-Wave 0,16° | 0.35 | — | alta |
| PT-AZO | cmems:6202400 (82 km) | GFS-Wave 0,25° | 78 | 0.38 | +8 % | 0.23 | —ᵖ | 94 | GFS-Wave 0,16° | 0.44 | — | baja |
| GB-CON | cmems:6201001 (1 km)<br>cmems:6200107 (29 km)<br>cmems:6201024 (32 km) | GFS-Wave 0,16° | 2178 | 0.37 | +12 % | 0.20 | -0.3ᵖ | 16 | GFS-Wave 0,16° | 0.37 | MFWAM 0.37 | baja |
| GB-DEV | cmems:6201562 (77 km)<br>cmems:6200103 (79 km)<br>cmems:6201001 (91 km) | ECMWF WAM ⇐ | 1845 | 0.26 | +4 % | 0.14 | -0.7 | 28 | GFS-Wave 0,16° | 0.34 | — | alta |
| GB-SOU | cmems:6201008 (1 km)<br>cmems:6200290 (13 km)<br>cmems:6201010 (24 km) | ECMWF WAM ⇐ | 2174 | 0.30 | +9 % | 0.31 | -0.4 | 32 | GFS-Wave 0,16° | 0.38 | DWD EWAM 0.25 | alta |
| GB-WAL | cmems:6201562 (25 km)<br>mi:m5 (99 km)<br>cmems:6201006 (112 km) | ECMWF WAM ⇐ | 1839 | 0.24 | -1 % | 0.13 | -0.9 | 24 | GFS-Wave 0,16° | 0.38 | — | alta |
| GB-SCO | cmems:6204829 (20 km)<br>cmems:6200045 (21 km)<br>cmems:6204816 (28 km) | ECMWF WAM ⇐ | 1658 | 0.19 | -5 % | 0.12 | -0.6 | 19 | GFS-Wave 0,25° | 0.27 | — | alta |
| GB-NE | cmems:6201047 (1 km)<br>cmems:6201046 (2 km)<br>cmems:6201045 (6 km) | ECMWF WAM | 2167 | 0.26 | -4 % | 0.18 | -0.9 | 20 | GFS-Wave 0,25° | 0.26 | MFWAM 0.24 | baja |
| GB-NIR | mi:m2 (86 km)<br>cmems:6200047 (98 km) | ECMWF WAM | 1447 | 0.20 | -2 % | 0.11 | 0.0 | 20 | ECMWF WAM | 0.20 | — | alta |
| IE-SW | mi:m3 (102 km) | ECMWF WAM | 721 | 0.30 | -2 % | 0.09 | -0.5 | 12 | ECMWF WAM | 0.30 | — | media |
| IE-SE | cmems:IL4-Splaugh (60 km)<br>mi:m5 (60 km)<br>mi:m3 (60 km) | ECMWF WAM ⇐ | 2161 | 0.33 | -8 % | 0.12 | -0.6 | 15 | GFS-Wave 0,16° | 0.40 | — | alta |
| DK-ALL | cmems:Fjaltring (12 km)<br>cmems:Nymindegab (64 km)<br>cmems:Fanoebugt (115 km) | GFS-Wave 0,25° | 2157 | 0.19 | -5 % | 0.16 | 0.0ᵖ | 20 | GFS-Wave 0,25° | 0.19 | — | baja |
| NL-ALL | cmems:DomburgerRassen (9 km)<br>cmems:WielingenNoord (15 km)<br>cmems:Deurlo (18 km) | ECMWF WAM ⇐ | 2181 | 0.14 | +8 % | 0.18 | -0.2 | 22 | GFS-Wave 0,16° | 0.33 | — | alta |
| DE-ALL | cmems:6202602 (13 km)<br>cmems:6201067 (34 km)<br>cmems:Fanoebugt (42 km) | GFS-Wave 0,25° | 2175 | 0.22 | +6 % | 0.20 | -0.3ᵖ | 24 | GFS-Wave 0,25° | 0.22 | — | alta |
| IT-ALL | cmems:6100219 (27 km)<br>cmems:6100216 (53 km)<br>cmems:6100214 (111 km) | ECMWF WAM ⇐ | 2062 | 0.24 | -4 % | 0.18 | -0.2 | 22 | GFS-Wave 0,16° | 0.35 | — | alta |
| IS-ALL | cmems:Thorlakshafnardufl (4 km)<br>cmems:Grindavikurdufl (13 km)<br>cmems:Gardskagadufl (23 km) | GFS-Wave 0,25° | 1703 | 0.53 | +3 % | 0.22 | —ᵖ | — | GFS-Wave 0,25° | 0.53 | MFWAM 0.47 | baja |

### Regiones sin boyas (136)

Dispersión entre modelos de la altura de ola en el pico central de la región (desvío / media, promedio de las horas). Más de 0.30 ⇒ confianza baja: los modelos no coinciden y conviene buscar boyas.

| Región | Dispersión | Hs media por modelo (m) | Confianza |
|---|---|---|---|
| ES-CN-E | 0.30 | GFS-Wave 0,16° 1.39, GFS-Wave 0,25° 0.97, MFWAM 1.57, ECMWF WAM 0.73 | media |
| MX-NAY | 0.28 | GFS-Wave 0,16° 0.38, MFWAM 0.76, ECMWF WAM 0.75 | media |
| EC-COS | 0.28 | GFS-Wave 0,16° 0.66, GFS-Wave 0,25° 0.86, MFWAM 1.14, ECMWF WAM 0.56 | media |
| ZA-WC-CPT | 0.26 | GFS-Wave 0,25° 1.82, MFWAM 1.55, ECMWF WAM 0.97 | media |
| UY-MAL | 0.24 | GFS-Wave 0,25° 0.92, MFWAM 0.80, ECMWF WAM 0.54 | media |
| ID-JAV-W | 0.23 | GFS-Wave 0,16° 1.00, MFWAM 1.07, ECMWF WAM 0.62 | media |
| BR-RJ | 0.22 | GFS-Wave 0,25° 0.87, MFWAM 1.31, ECMWF WAM 0.88 | media |
| PF-ISL | 0.22 | GFS-Wave 0,25° 1.84, MFWAM 1.68, ECMWF WAM 1.08 | media |
| BR-SC-NOR | 0.21 | GFS-Wave 0,25° 0.85, MFWAM 0.57, ECMWF WAM 0.95 | media |
| MX-CAR | 0.20 | GFS-Wave 0,16° 0.53, GFS-Wave 0,25° 0.32, MFWAM 0.41, ECMWF WAM 0.48 | media |
| JP-IZU | 0.20 | GFS-Wave 0,16° 1.06, GFS-Wave 0,25° 1.76, MFWAM 1.62, ECMWF WAM 1.63 | media |
| MX-BCS-N | 0.20 | GFS-Wave 0,16° 0.96, GFS-Wave 0,25° 0.96, MFWAM 1.50, ECMWF WAM 1.23 | media |
| TW-E | 0.20 | GFS-Wave 0,16° 1.16, GFS-Wave 0,25° 1.60, MFWAM 1.70, ECMWF WAM 2.02 | media |
| CN-HAI | 0.19 | GFS-Wave 0,16° 1.33, GFS-Wave 0,25° 1.35, MFWAM 0.83, ECMWF WAM 1.43 | media |
| UY-CAN | 0.19 | GFS-Wave 0,25° 0.72, MFWAM 0.54, ECMWF WAM 0.52 | media |
| TT-ALL | 0.19 | GFS-Wave 0,16° 1.20, GFS-Wave 0,25° 1.29, MFWAM 1.24, ECMWF WAM 0.76 | media |
| PT-MAD | 0.18 | GFS-Wave 0,16° 1.52, GFS-Wave 0,25° 1.94, MFWAM 2.05, ECMWF WAM 1.44 | media |
| PF-TAH | 0.18 | GFS-Wave 0,25° 1.55, MFWAM 1.98, ECMWF WAM 1.50 | media |
| VN-ALL | 0.18 | GFS-Wave 0,16° 1.15, MFWAM 1.25, ECMWF WAM 0.82 | media |
| PA-BDT | 0.17 | GFS-Wave 0,16° 0.99, GFS-Wave 0,25° 0.98, MFWAM 0.67, ECMWF WAM 0.72 | media |
| VU-ALL | 0.17 | GFS-Wave 0,25° 0.90, MFWAM 1.36, ECMWF WAM 1.22 | media |
| VE-MAR | 0.17 | GFS-Wave 0,16° 1.04, GFS-Wave 0,25° 0.76, MFWAM 1.18, ECMWF WAM 1.18 | media |
| BR-SP | 0.17 | GFS-Wave 0,25° 0.84, MFWAM 1.23, ECMWF WAM 1.01 | media |
| CV-ALL | 0.16 | GFS-Wave 0,16° 1.40, GFS-Wave 0,25° 1.19, MFWAM 1.15, ECMWF WAM 0.88 | media |
| MX-BCS | 0.16 | GFS-Wave 0,16° 1.16, GFS-Wave 0,25° 1.19, MFWAM 1.70, ECMWF WAM 1.49 | media |
| TO-ALL | 0.16 | GFS-Wave 0,25° 1.74, MFWAM 1.62, ECMWF WAM 1.21 | media |
| JP-KYU | 0.15 | GFS-Wave 0,16° 0.84, GFS-Wave 0,25° 0.92, MFWAM 1.18, ECMWF WAM 0.96 | media |
| MV-SOU | 0.15 | GFS-Wave 0,16° 0.92, GFS-Wave 0,25° 0.78, MFWAM 1.16, ECMWF WAM 1.05 | media |
| PE-NOR | 0.14 | GFS-Wave 0,16° 0.95, GFS-Wave 0,25° 1.33, MFWAM 1.28, ECMWF WAM 1.05 | media |
| CR-NIC | 0.14 | GFS-Wave 0,16° 0.87, GFS-Wave 0,25° 0.92, MFWAM 1.17, ECMWF WAM 1.20 | media |
| CR-PAC | 0.14 | GFS-Wave 0,16° 1.00, GFS-Wave 0,25° 0.89, MFWAM 1.28, ECMWF WAM 1.16 | media |
| JP-CHI | 0.14 | GFS-Wave 0,16° 1.43, GFS-Wave 0,25° 1.64, MFWAM 1.25, ECMWF WAM 1.18 | media |
| PH-SIA | 0.14 | GFS-Wave 0,16° 1.49, GFS-Wave 0,25° 1.44, MFWAM 1.06, ECMWF WAM 1.52 | media |
| LK-E | 0.14 | GFS-Wave 0,16° 0.93, GFS-Wave 0,25° 1.22, MFWAM 0.89, ECMWF WAM 1.03 | media |
| JP-SHO | 0.14 | GFS-Wave 0,16° 1.02, GFS-Wave 0,25° 1.01, MFWAM 1.05, ECMWF WAM 1.17 | media |
| PH-LUZ | 0.14 | GFS-Wave 0,16° 1.03, GFS-Wave 0,25° 1.31, MFWAM 1.46, ECMWF WAM 1.18 | media |
| MV-NMA | 0.14 | GFS-Wave 0,16° 0.80, GFS-Wave 0,25° 0.62, MFWAM 0.83, ECMWF WAM 0.86 | media |
| NZ-GIS | 0.14 | GFS-Wave 0,25° 1.16, MFWAM 1.23, ECMWF WAM 1.54 | media |
| NZ-WEL | 0.13 | GFS-Wave 0,25° 1.21, MFWAM 1.29, ECMWF WAM 1.17 | media |
| IT-SAR | 0.13 | GFS-Wave 0,16° 1.15, GFS-Wave 0,25° 1.23, MFWAM 1.29, ECMWF WAM 1.31, DWD EWAM 1.11 | media |
| IN-W | 0.13 | GFS-Wave 0,16° 0.53, GFS-Wave 0,25° 0.58, MFWAM 0.74, ECMWF WAM 0.65 | media |
| CO-CAR | 0.13 | GFS-Wave 0,16° 1.08, MFWAM 1.28, ECMWF WAM 0.99 | media |
| ID-ROT | 0.13 | GFS-Wave 0,16° 0.83, GFS-Wave 0,25° 0.86, MFWAM 1.02, ECMWF WAM 0.73 | media |
| MV-CEN | 0.13 | GFS-Wave 0,16° 0.82, GFS-Wave 0,25° 0.67, MFWAM 0.78, ECMWF WAM 0.90 | media |
| SV-ORI | 0.13 | GFS-Wave 0,16° 0.95, GFS-Wave 0,25° 0.90, MFWAM 0.90, ECMWF WAM 1.18 | media |
| EC-GAL | 0.13 | GFS-Wave 0,16° 1.05, GFS-Wave 0,25° 1.18, MFWAM 1.39, ECMWF WAM 1.42 | media |
| CO-PAC | 0.12 | GFS-Wave 0,16° 0.59, GFS-Wave 0,25° 0.80, MFWAM 0.72, ECMWF WAM 0.68 | media |
| NI-NW | 0.12 | GFS-Wave 0,16° 0.92, MFWAM 0.94, ECMWF WAM 1.17 | media |
| UY-ROC | 0.12 | GFS-Wave 0,25° 1.22, MFWAM 0.93, ECMWF WAM 1.20 | media |
| ID-BAL-BUK | 0.12 | GFS-Wave 0,16° 1.25, GFS-Wave 0,25° 1.12, MFWAM 1.53, ECMWF WAM 1.43 | media |
| ID-MEN | 0.12 | GFS-Wave 0,16° 1.00, GFS-Wave 0,25° 1.25, MFWAM 1.29, ECMWF WAM 1.02 | media |
| BR-RJL | 0.12 | GFS-Wave 0,25° 1.09, MFWAM 1.37, ECMWF WAM 1.16 | media |
| BB-ALL | 0.12 | GFS-Wave 0,16° 1.46, GFS-Wave 0,25° 1.29, MFWAM 1.08, ECMWF WAM 1.37 | media |
| ID-BAL-E | 0.12 | GFS-Wave 0,16° 0.87, GFS-Wave 0,25° 1.12, MFWAM 0.87, ECMWF WAM 1.01 | media |
| NZ-AKL | 0.12 | GFS-Wave 0,25° 1.57, MFWAM 1.62, ECMWF WAM 1.27 | media |
| NZ-OTA | 0.12 | GFS-Wave 0,25° 1.23, MFWAM 1.38, ECMWF WAM 1.60 | media |
| JP-SHK | 0.12 | GFS-Wave 0,16° 0.90, GFS-Wave 0,25° 1.09, MFWAM 0.94, ECMWF WAM 0.95 | media |
| MU-ALL | 0.12 | GFS-Wave 0,25° 1.18, MFWAM 1.53, ECMWF WAM 1.34 | media |
| ID-SBW | 0.11 | GFS-Wave 0,16° 0.99, MFWAM 1.20, ECMWF WAM 0.94 | media |
| AR-BAN | 0.11 | GFS-Wave 0,25° 0.99, MFWAM 0.93, ECMWF WAM 0.78 | media |
| IN-E | 0.11 | GFS-Wave 0,16° 0.90, GFS-Wave 0,25° 0.97, MFWAM 0.72, ECMWF WAM 0.87 | media |
| ZA-EC-PE | 0.11 | GFS-Wave 0,25° 2.25, MFWAM 1.77, ECMWF WAM 1.91 | media |
| CR-OSA | 0.10 | GFS-Wave 0,16° 1.15, GFS-Wave 0,25° 1.13, MFWAM 1.40, ECMWF WAM 1.39 | media |
| BR-NE-RN | 0.10 | GFS-Wave 0,16° 0.94, GFS-Wave 0,25° 1.24, MFWAM 1.16, ECMWF WAM 1.11 | media |
| FJ-MAM | 0.10 | GFS-Wave 0,25° 1.08, MFWAM 1.36, ECMWF WAM 1.28 | media |
| ID-NIA | 0.10 | GFS-Wave 0,16° 1.15, GFS-Wave 0,25° 1.25, MFWAM 1.44, ECMWF WAM 1.45 | media |
| CL-NOR | 0.10 | GFS-Wave 0,25° 1.34, MFWAM 1.66, ECMWF WAM 1.67 | media |
| CL-SUR | 0.10 | GFS-Wave 0,25° 2.31, MFWAM 1.85, ECMWF WAM 2.08 | media |
| JP-IBA | 0.10 | GFS-Wave 0,16° 1.07, GFS-Wave 0,25° 1.20, MFWAM 1.15, ECMWF WAM 1.09 | media |
| MA-TAG | 0.10 | GFS-Wave 0,16° 1.44, GFS-Wave 0,25° 1.67, MFWAM 1.84, ECMWF WAM 1.78, DWD EWAM 1.81 | media |
| IE-NW | 0.10 | GFS-Wave 0,25° 1.63, MFWAM 1.97, ECMWF WAM 1.97, DWD EWAM 1.89 | media |
| BR-NOR | 0.10 | GFS-Wave 0,16° 1.28, GFS-Wave 0,25° 1.37, MFWAM 1.55, ECMWF WAM 1.21 | media |
| NZ-KAI | 0.09 | GFS-Wave 0,25° 0.91, MFWAM 0.87, ECMWF WAM 0.80 | media |
| GH-ALL | 0.09 | GFS-Wave 0,16° 0.82, MFWAM 0.85, ECMWF WAM 1.00 | media |
| BR-RS-SUL | 0.09 | GFS-Wave 0,25° 1.00, MFWAM 0.89, ECMWF WAM 1.09 | media |
| WS-ALL | 0.09 | GFS-Wave 0,25° 1.97, MFWAM 2.40, ECMWF WAM 2.42 | media |
| MA-S | 0.09 | GFS-Wave 0,16° 1.38, GFS-Wave 0,25° 1.50, MFWAM 1.72, ECMWF WAM 1.57 | media |
| BR-NE-CE | 0.09 | GFS-Wave 0,16° 1.12, GFS-Wave 0,25° 1.12, MFWAM 1.09, ECMWF WAM 0.91 | media |
| MA-N | 0.09 | GFS-Wave 0,16° 1.67, GFS-Wave 0,25° 1.70, MFWAM 1.84, ECMWF WAM 1.71, DWD EWAM 1.50 | media |
| ID-JAV-E | 0.09 | GFS-Wave 0,16° 1.24, GFS-Wave 0,25° 1.32, MFWAM 1.44, ECMWF WAM 1.55 | media |
| PE-LLB | 0.09 | GFS-Wave 0,16° 1.21, GFS-Wave 0,25° 1.33, MFWAM 1.34, ECMWF WAM 1.53 | media |
| PA-PAC | 0.09 | GFS-Wave 0,16° 0.90, GFS-Wave 0,25° 0.95, MFWAM 0.99, ECMWF WAM 0.82 | media |
| DO-ALL | 0.09 | GFS-Wave 0,16° 1.16, GFS-Wave 0,25° 1.05, MFWAM 1.26, ECMWF WAM 1.22 | media |
| NZ-BOP | 0.09 | GFS-Wave 0,25° 0.98, MFWAM 0.99, ECMWF WAM 1.11 | media |
| MZ-S | 0.09 | GFS-Wave 0,25° 1.67, MFWAM 1.52, ECMWF WAM 1.44 | media |
| AR-SUR | 0.08 | GFS-Wave 0,25° 1.09, MFWAM 1.00, ECMWF WAM 0.98 | media |
| CL-CEN | 0.08 | GFS-Wave 0,25° 2.10, MFWAM 2.50, ECMWF WAM 2.55 | media |
| MV-SMA | 0.08 | GFS-Wave 0,16° 0.76, GFS-Wave 0,25° 0.76, MFWAM 0.69, ECMWF WAM 0.80 | media |
| BR-BA | 0.08 | GFS-Wave 0,25° 1.10, MFWAM 1.11, ECMWF WAM 0.95 | media |
| NZ-RAG | 0.08 | GFS-Wave 0,25° 1.37, MFWAM 1.52, ECMWF WAM 1.65 | media |
| NZ-WC | 0.08 | GFS-Wave 0,25° 1.52, MFWAM 1.64, ECMWF WAM 1.78 | media |
| PG-ALL | 0.08 | GFS-Wave 0,16° 0.80, GFS-Wave 0,25° 0.77, MFWAM 0.76, ECMWF WAM 0.72 | media |
| PH-EAS | 0.08 | GFS-Wave 0,16° 1.44, MFWAM 1.68, ECMWF WAM 1.70 | media |
| LR-ALL | 0.08 | GFS-Wave 0,16° 0.79, GFS-Wave 0,25° 0.82, MFWAM 0.93, ECMWF WAM 0.81 | media |
| BR-ES | 0.08 | GFS-Wave 0,25° 1.03, MFWAM 0.97, ECMWF WAM 0.98 | media |
| VE-ALL | 0.08 | GFS-Wave 0,16° 1.07, GFS-Wave 0,25° 1.11, MFWAM 1.10, ECMWF WAM 1.18 | media |
| GT-PAC | 0.08 | GFS-Wave 0,16° 1.07, GFS-Wave 0,25° 1.13, MFWAM 1.26, ECMWF WAM 1.09 | media |
| AR-MDP | 0.07 | GFS-Wave 0,25° 1.20, MFWAM 1.09, ECMWF WAM 1.16 | media |
| ID-BAL-W | 0.07 | GFS-Wave 0,16° 1.03, GFS-Wave 0,25° 1.16, MFWAM 1.23, ECMWF WAM 1.13 | media |
| CL-MAU | 0.07 | GFS-Wave 0,25° 1.32, MFWAM 1.12, ECMWF WAM 1.20 | media |
| MX-OAX | 0.07 | GFS-Wave 0,16° 1.14, GFS-Wave 0,25° 1.25, MFWAM 1.30, ECMWF WAM 1.15 | media |
| NO-S | 0.07 | GFS-Wave 0,25° 2.16, MFWAM 2.48, ECMWF WAM 2.46, DWD EWAM 2.39 | media |
| PE-LIM | 0.07 | GFS-Wave 0,16° 1.68, GFS-Wave 0,25° 1.68, MFWAM 1.96, ECMWF WAM 1.89 | media |
| CR-GUA | 0.07 | GFS-Wave 0,16° 1.13, GFS-Wave 0,25° 1.14, MFWAM 1.27, ECMWF WAM 1.10 | media |
| SN-ALL | 0.07 | GFS-Wave 0,16° 1.49, GFS-Wave 0,25° 1.45, MFWAM 1.30, ECMWF WAM 1.29 | media |
| BR-RS | 0.07 | GFS-Wave 0,25° 1.56, MFWAM 1.43, ECMWF WAM 1.65 | media |
| ID-LOM | 0.07 | GFS-Wave 0,16° 1.41, GFS-Wave 0,25° 1.39, MFWAM 1.30, ECMWF WAM 1.44 | media |
| ZA-KZN-N | 0.07 | GFS-Wave 0,25° 1.67, MFWAM 1.76, ECMWF WAM 1.53 | media |
| ZA-EC-JB | 0.07 | GFS-Wave 0,25° 2.07, MFWAM 2.13, ECMWF WAM 2.37 | media |
| ZA-KZN-DBN | 0.07 | GFS-Wave 0,25° 1.69, MFWAM 1.68, ECMWF WAM 1.52 | media |
| NI-RIV | 0.07 | GFS-Wave 0,16° 0.89, GFS-Wave 0,25° 0.92, MFWAM 1.00, ECMWF WAM 0.93 | media |
| BS-ALL | 0.07 | GFS-Wave 0,16° 1.51, GFS-Wave 0,25° 1.49, MFWAM 1.68, ECMWF WAM 1.70 | media |
| NZ-NTL | 0.07 | GFS-Wave 0,25° 1.84, MFWAM 1.74, ECMWF WAM 1.67 | media |
| PE-SUR | 0.07 | GFS-Wave 0,25° 1.61, MFWAM 1.86, ECMWF WAM 1.85 | media |
| CR-CAR | 0.07 | GFS-Wave 0,16° 0.95, GFS-Wave 0,25° 0.95, MFWAM 1.05, ECMWF WAM 0.98 | media |
| TW-NE | 0.06 | GFS-Wave 0,16° 1.48, GFS-Wave 0,25° 1.48, MFWAM 1.36, ECMWF WAM 1.44 | media |
| CL-PIC | 0.06 | GFS-Wave 0,25° 2.11, MFWAM 2.36, ECMWF WAM 2.40 | media |
| BR-SC-SUL | 0.06 | GFS-Wave 0,25° 1.33, MFWAM 1.19, ECMWF WAM 1.20 | media |
| MZ-INH | 0.06 | GFS-Wave 0,25° 1.56, MFWAM 1.49, ECMWF WAM 1.66 | media |
| US-HI-BIG | 0.06 | GFS-Wave 0,16° 2.13, GFS-Wave 0,25° 2.13, MFWAM 2.41, ECMWF WAM 2.27 | media |
| ID-KRU | 0.06 | GFS-Wave 0,16° 1.38, MFWAM 1.52, ECMWF WAM 1.36 | media |
| LK-S | 0.06 | GFS-Wave 0,16° 1.10, GFS-Wave 0,25° 1.13, MFWAM 1.16, ECMWF WAM 1.09 | media |
| BR-NE-PE | 0.05 | GFS-Wave 0,16° 0.91, GFS-Wave 0,25° 0.97, MFWAM 1.04, ECMWF WAM 0.97 | media |
| MX-PAC | 0.05 | GFS-Wave 0,16° 1.05, MFWAM 1.14, ECMWF WAM 1.13 | media |
| ZA-KZN-S | 0.05 | GFS-Wave 0,25° 1.82, MFWAM 1.80, ECMWF WAM 1.90 | media |
| NO-N | 0.05 | GFS-Wave 0,25° 2.07, MFWAM 2.07, ECMWF WAM 2.03 | media |
| SV-LIB | 0.05 | GFS-Wave 0,16° 1.06, MFWAM 1.17, ECMWF WAM 1.16 | media |
| BR-SC-FLN | 0.05 | GFS-Wave 0,25° 1.45, MFWAM 1.44, ECMWF WAM 1.55 | media |
| FJ-SOU | 0.05 | GFS-Wave 0,25° 1.26, MFWAM 1.37, ECMWF WAM 1.37 | media |
| ZA-EC-WLD | 0.05 | GFS-Wave 0,25° 1.84, MFWAM 1.93, ECMWF WAM 1.89 | media |
| NA-ERO | 0.05 | GFS-Wave 0,25° 1.07, MFWAM 1.05, ECMWF WAM 1.09 | media |
| MG-ALL | 0.05 | GFS-Wave 0,25° 1.79, MFWAM 1.68, ECMWF WAM 1.73 | media |
| ZA-WC-WCO | 0.04 | GFS-Wave 0,25° 1.94, MFWAM 2.04, ECMWF WAM 1.99 | media |
| NZ-TAR | 0.04 | GFS-Wave 0,25° 1.40, MFWAM 1.42, ECMWF WAM 1.41 | media |
| ID-SMB | 0.04 | GFS-Wave 0,16° 1.26, MFWAM 1.30, ECMWF WAM 1.33 | media |
| ZA-WC-GR | 0.04 | GFS-Wave 0,25° 2.02, MFWAM 2.07, ECMWF WAM 2.09 | media |

### Control de convenciones por fuente

Promedios ponderados por horas sobre todas las boyas de cada fuente. `Tp` = modelo − período pico de la boya; `Tm` = `wave_period` del modelo − período medio de la boya (NDBC APD, CDIP Ta, AODN WPFM, MI EnergyPeriod: no son el mismo momento espectral); `dir` = error medio absoluto de dirección (de dónde vienen); `sesgo dir` = media circular de modelo − boya (cerca de ±180° indicaría una boya en convención "hacia").

| Fuente | Modelo | horas | Tp s | Tm s | dir ° | sesgo dir ° |
|---|---|---|---|---|---|---|
| AODN / IMOS | ECMWF WAM | 15733 | 0.2 | 2.4 | 18 | 2 |
| AODN / IMOS | MFWAM | 15733 | -1.9 | 2.2 | 18 | 1 |
| AODN / IMOS | GFS-Wave 0,25° | 15733 | -0.4 | 3.7 | 22 | 2 |
| CDIP | ECMWF WAM | 28840 | 0.1 | 2.4 | 19 | 2 |
| CDIP | MFWAM | 25934 | -1.4 | 2.7 | 20 | 2 |
| CDIP | GFS-Wave 0,16° | 28840 | 0.3 | 4.2 | 24 | -10 |
| CDIP | GFS-Wave 0,25° | 18832 | 0.1 | 3.5 | 24 | -4 |
| Copernicus Marine In Situ | DWD EWAM | 47774 | -1.5 | 1.6 | 19 | -3 |
| Copernicus Marine In Situ | ECMWF WAM | 67995 | -0.3 | 1.6 | 19 | -3 |
| Copernicus Marine In Situ | MFWAM | 67995 | -1.2 | 2.0 | 20 | -2 |
| Copernicus Marine In Situ | GFS-Wave 0,16° | 47307 | 0.3 | 3.5 | 18 | 1 |
| Copernicus Marine In Situ | GFS-Wave 0,25° | 55866 | -0.0 | 3.2 | 20 | -1 |
| Marine Institute | DWD EWAM | 1441 | -1.1 | 1.4 | 18 | 5 |
| Marine Institute | ECMWF WAM | 3604 | -0.4 | 1.5 | 16 | 4 |
| Marine Institute | MFWAM | 3604 | -1.4 | 2.0 | 19 | 7 |
| Marine Institute | GFS-Wave 0,16° | 2163 | 0.2 | 4.0 | 42 | 16 |
| Marine Institute | GFS-Wave 0,25° | 3604 | 0.1 | 3.4 | 38 | 14 |
| NOAA NDBC | ECMWF WAM | 14805 | -0.1 | 2.0 | 19 | -2 |
| NOAA NDBC | MFWAM | 13355 | -1.0 | 2.5 | 21 | -3 |
| NOAA NDBC | GFS-Wave 0,16° | 14805 | 0.1 | 3.8 | 18 | -0 |
| NOAA NDBC | GFS-Wave 0,25° | 14089 | 0.1 | 3.5 | 19 | -1 |

## Viento

Modelos de Open-Meteo (API Forecast, `wind_speed_10m` y `wind_direction_10m` en m/s) y dónde se comparan: GFS (`gfs_seamless`): todas partes (hoy); ECMWF IFS (`ecmwf_ifs`): todas partes; Météo-France (`meteofrance_seamless`): Europa (ARPEGE Europa, AROME); UKMO (`ukmo_seamless`): Islas Británicas (UKV); GEM (`cmc_gem_seamless`): Norteamérica (RDPS, HRDPS); JMA (`jma_seamless`): Japón, Corea y Taiwán (MSM); BOM ACCESS-G (`bom_access_global`): Australia, Nueva Zelanda y Pacífico sudoeste; ICON (`icon_seamless`): Europa (ICON-EU, D2). En las boyas se pide la celda de mar más cercana (`cell_selection=sea`); en las estaciones en tierra, la más cercana (`nearest`).

Observaciones: NDBC (`WSPD` m/s, promedio de 8 min en boyas y 2 min en C-MAN; `WDIR`), Marine Institute (boyas M2–M6, convertido a m/s según la unidad del dataset) y AODN si su parquet trae viento. La velocidad se lleva a 10 m con la ley de potencia U₁₀ = U(z)·(10/z)^0.11 (sobre el mar, casi neutral) cuando la estación publica la altura del anemómetro (NDBC: página de la estación): **39** de **71** estaciones usadas tienen altura (de 2.7 a 38.0 m); sin altura se usa como viene (una boya de ~4 m subestima ~10 % el viento a 10 m). La dirección se compara con viento observado ≥ 3 m/s.

| Región | Estaciones (distancia, altura) | Mejor | n | rmse m/s | sesgo | sesgo m/s | dir ° | rmse hoy | sesgo hoy | Confianza |
|---|---|---|---|---|---|---|---|---|---|---|
| MX-BCN | ndbc:LJAC1 (40 km, 18 m)<br>ndbc:46086 (85 km, 3 m) | GFS | 1454 | 1.47 | -0 % | -0.0 | 15 | 1.47 | -0 % | baja |
| PR-NW | ndbc:41053 (103 km, 4 m) | GEM | 727 | 1.81 | +6 % | 0.3 | 21 | 1.81 | +6 % | baja |
| PR-N | ndbc:41053 (5 km, 4 m) | GEM | 727 | 1.81 | +6 % | 0.3 | 21 | 1.81 | +6 % | baja |
| US-CA-SD | ndbc:LJAC1 (0 km, 18 m)<br>ndbc:46086 (76 km, 3 m) | GFS | 1454 | 1.47 | -0 % | -0.0 | 15 | 1.47 | -0 % | baja |
| US-CA-OC | ndbc:46025 (90 km, 4 m)<br>ndbc:46086 (106 km, 3 m) | GFS | 1452 | 1.25 | -8 % | -0.4 | 12 | 1.25 | -8 % | alta |
| US-CA-LA | ndbc:46025 (34 km, 4 m)<br>ndbc:46069 (127 km, 4 m)<br>ndbc:LJAC1 (134 km, 18 m) | GFS | 2178 | 1.44 | -1 % | -0.1 | 14 | 1.44 | -1 % | media |
| US-CA-SB | ndbc:46025 (34 km, 4 m)<br>ndbc:46011 (66 km, 4 m)<br>ndbc:46069 (89 km, 4 m) | GFS | 2130 | 1.30 | -7 % | -0.4 | 11 | 1.30 | -7 % | alta |
| US-CA-CEN | cmems:46011 (28 km, z ?)<br>ndbc:46011 (34 km, 4 m)<br>ndbc:46092 (38 km, 4 m) | GFS | 1795 | 1.57 | -4 % | -0.3 | 17 | 1.57 | -4 % | alta |
| US-CA-SC | ndbc:46092 (17 km, 4 m)<br>ndbc:46042 (31 km, 4 m)<br>cmems:46012 (61 km, z ?) | GFS | 2085 | 1.65 | -4 % | -0.3 | 23 | 1.65 | -4 % | media |
| US-CA-SF | ndbc:46026 (22 km, 4 m)<br>cmems:46012 (36 km, z ?)<br>ndbc:46013 (44 km, 4 m) | GFS | 2124 | 1.48 | -6 % | -0.4 | 18 | 1.48 | -6 % | baja |
| US-CA-NOR | ndbc:46014 (18 km, 4 m)<br>ndbc:46022 (22 km, 4 m)<br>ndbc:46027 (24 km, 4 m) | GFS | 2173 | 1.62 | -8 % | -0.6 | 13 | 1.62 | -8 % | alta |
| US-PNW | ndbc:NWPO3 (1 km, 16 m)<br>ndbc:46087 (18 km, 4 m)<br>ndbc:46097 (19 km, 4 m) | GFS | 1828 | 1.81 | -4 % | -0.3 | 13 | 1.81 | -4 % | baja |
| US-GULF | ndbc:ANPT2 (1 km, 14 m)<br>ndbc:42033 (4 km, z ?)<br>ndbc:42043 (23 km, 3 m) | GFS | 2045 | 1.68 | -4 % | -0.2 | 29 | 1.68 | -4 % | baja |
| US-FL | ndbc:SIPF1 (0 km, 11 m)<br>ndbc:LKWF1 (0 km, 12 m)<br>ndbc:41068 (17 km, 3 m) | GFS | 2167 | 1.80 | +6 % | 0.3 | 15 | 1.80 | +6 % | media |
| US-FL-PAN | ndbc:PCBF1 (6 km, 16 m)<br>ndbc:42012 (24 km, 4 m)<br>ndbc:BURL1 (64 km, 38 m) | GFS | 2179 | 1.40 | -7 % | -0.4 | 11 | 1.40 | -7 % | alta |
| US-SE | ndbc:DUKN7 (2 km, 16 m)<br>ndbc:41038 (10 km, 3 m)<br>ndbc:41025 (26 km, 4 m) | GEM | 1971 | 1.89 | -9 % | -0.7 | 11 | 1.89 | -3 % | baja |
| US-SC-GA | ndbc:41033 (11 km, 3 m)<br>ndbc:41029 (16 km, 3 m)<br>ndbc:41066 (28 km, 3 m) | GFS ⇐ | 2147 | 1.96 | -14 % | -1.1 | 14 | 2.06 | -15 % | media |
| US-MID | ndbc:44009 (31 km, 4 m)<br>ndbc:DUKN7 (62 km, 16 m)<br>ndbc:44079 (115 km, 5 m) | GEM | 2172 | 1.36 | +1 % | 0.1 | 12 | 1.52 | -2 % | baja |
| US-NE | ndbc:IOSN3 (11 km, 32 m)<br>ndbc:44007 (12 km, 4 m)<br>ndbc:44029 (12 km, 4 m) | GFS | 2167 | 1.52 | -6 % | -0.4 | 12 | 1.52 | -6 % | media |
| US-NY-NJ | ndbc:44065 (23 km, 4 m)<br>ndbc:44009 (56 km, 4 m)<br>ndbc:BUZM3 (78 km, 25 m) | GFS | 2175 | 1.33 | -5 % | -0.4 | 9 | 1.33 | -5 % | baja |
| US-HI-OAN | ndbc:51WH0 (112 km, 3 m) | GFS | 701 | 1.11 | +1 % | 0.1 | 10 | 1.11 | +1 % | media |
| US-HI-OAS | ndbc:51WH0 (100 km, 3 m) | GFS | 701 | 1.11 | +1 % | 0.1 | 10 | 1.11 | +1 % | media |
| US-HI-MAU | ndbc:51WH0 (115 km, 3 m) | GFS | 701 | 1.11 | +1 % | 0.1 | 10 | 1.11 | +1 % | media |
| US-HI-MAS | ndbc:51WH0 (128 km, 3 m) | GFS | 701 | 1.11 | +1 % | 0.1 | 10 | 1.11 | +1 % | media |
| CA-BC-VI | cmems:46206 (30 km, z ?)<br>ndbc:46087 (31 km, 4 m)<br>ndbc:46119 (76 km, 4 m) | GFS | 1996 | 2.07 | -4 % | -0.4 | 12 | 2.07 | -4 % | baja |
| CA-NS | cmems:4400258 (10 km, z ?) | GFS | 719 | 1.29 | +5 % | 0.3 | 10 | 1.29 | +5 % | alta |
| KR-ALL | cmems:2200310 (29 km, z ?)<br>cmems:2200107 (40 km, z ?)<br>cmems:2200187 (57 km, z ?) | JMA | 2091 | 2.09 | +4 % | 0.3 | 19 | 2.11 | -0 % | baja |
| FR-PBA | cmems:Bilbao-station (106 km, z ?)<br>cmems:6200024 (106 km, z ?) | ICON | 1432 | 2.38 | +9 % | 0.4 | 23 | 2.52 | +20 % | baja |
| FR-HOS | cmems:6200024 (125 km, z ?)<br>cmems:Bilbao-station (131 km, z ?) | ICON | 1432 | 2.38 | +9 % | 0.4 | 23 | 2.52 | +20 % | baja |
| FR-GIR | cmems:6200024 (132 km, z ?)<br>cmems:Bilbao-station (142 km, z ?) | ICON | 1432 | 2.38 | +9 % | 0.4 | 23 | 2.52 | +20 % | baja |
| ES-PV | cmems:Bilbao-station (4 km, z ?)<br>cmems:6200024 (26 km, z ?)<br>cmems:6201030 (72 km, z ?) | ICON ⇐ | 1790 | 2.33 | +12 % | 0.6 | 24 | 2.49 | +21 % | media |
| ES-CAN | cmems:Bilbao-station (32 km, z ?)<br>cmems:6201030 (35 km, z ?)<br>cmems:6200024 (40 km, z ?) | ICON ⇐ | 1790 | 2.33 | +12 % | 0.6 | 24 | 2.49 | +21 % | media |
| ES-AST | cmems:6200025 (22 km, z ?)<br>cmems:6200082 (84 km, z ?)<br>cmems:6201030 (100 km, z ?) | ninguno | 1771 | 2.48 | +26 % | 1.6 | 46 | 2.48 | +26 % | baja |
| ES-GAL | cmems:6201070 (4 km, z ?)<br>cmems:6200083 (35 km, z ?)<br>cmems:6200084 (50 km, z ?) | ECMWF IFS ⇐ | 1824 | 2.07 | +12 % | 0.8 | 14 | 2.42 | +21 % | alta |
| ES-AND | cmems:6200085 (54 km, z ?) | ECMWF IFS ⇐ | 699 | 1.40 | +16 % | 0.9 | 10 | 1.79 | +21 % | alta |
| ES-CN-W | cmems:1300130 (12 km, z ?) | Météo-France ⇐ | 719 | 1.48 | +7 % | 0.4 | 12 | 1.69 | +17 % | alta |
| PT-NOR | cmems:6200084 (56 km, z ?) | Météo-France ⇐ | 390 | 2.41 | +18 % | 1.4 | 20 | 2.59 | +24 % | media |
| PT-CEN | cmems:6200199 (8 km, z ?)<br>cmems:6200084 (144 km, z ?) | ECMWF IFS ⇐ | 1117 | 1.73 | +10 % | 0.7 | 15 | 2.14 | +14 % | alta |
| PT-PEN | cmems:6200199 (14 km, z ?) | ECMWF IFS ⇐ | 727 | 1.34 | +1 % | 0.1 | 14 | 1.86 | +8 % | alta |
| PT-ERI | cmems:6200199 (63 km, z ?) | ECMWF IFS ⇐ | 727 | 1.34 | +1 % | 0.1 | 14 | 1.86 | +8 % | alta |
| PT-LIS | cmems:6200199 (80 km, z ?) | ECMWF IFS ⇐ | 727 | 1.34 | +1 % | 0.1 | 14 | 1.86 | +8 % | alta |
| GB-DEV | cmems:6200103 (79 km, z ?) | UKMO ⇐ | 726 | 1.24 | -7 % | -0.7 | 8 | 1.34 | -2 % | media |
| GB-SOU | cmems:6200103 (96 km, z ?)<br>cmems:6200305 (108 km, z ?) | GFS | 1452 | 1.46 | -4 % | -0.3 | 11 | 1.46 | -4 % | baja |
| GB-WAL | mi:m5 (99 km, z ?) | UKMO ⇐ | 721 | 1.44 | +7 % | 0.6 | 12 | 2.12 | +16 % | alta |
| GB-NE | cmems:6200165 (93 km, z ?)<br>cmems:6200149 (107 km, z ?) | UKMO ⇐ | 1447 | 1.40 | +6 % | 0.5 | 20 | 1.66 | +13 % | alta |
| GB-NIR | mi:m2 (86 km, z ?) | ICON | 720 | 1.23 | -3 % | -0.3 | 12 | 1.29 | +1 % | baja |
| IE-SW | mi:m3 (102 km, z ?) | ICON ⇐ | 721 | 1.14 | +0 % | 0.1 | 12 | 1.39 | +2 % | media |
| IE-SE | cmems:IL4-Splaugh (60 km, z ?)<br>mi:m5 (60 km, z ?)<br>mi:m3 (60 km, z ?) | UKMO ⇐ | 2161 | 1.42 | -2 % | -0.2 | 14 | 1.71 | +7 % | alta |
| NL-ALL | cmems:6200170 (109 km, z ?)<br>cmems:6200145 (129 km, z ?) | GFS | 1423 | 1.37 | -2 % | -0.2 | 10 | 1.37 | -2 % | baja |
| IT-ALL | cmems:6100219 (27 km, z ?)<br>cmems:6100216 (53 km, z ?)<br>cmems:6100214 (111 km, z ?) | ECMWF IFS ⇐ | 2062 | 1.92 | +2 % | 0.2 | 51 | 2.37 | -0 % | alta |

Sin estaciones de viento (167 regiones, siguen con `gfs_seamless`): UY-CAN UY-MAL UY-ROC AR-MDP AR-BAN AR-SUR BR-RS BR-RS-SUL BR-SC-FLN BR-SC-SUL BR-SC-NOR BR-SP BR-RJ BR-RJL BR-ES BR-BA BR-NE-CE BR-NE-RN BR-NE-PE BR-NOR CL-NOR CL-CEN CL-PIC CL-MAU CL-SUR PE-NOR PE-LLB PE-LIM PE-SUR EC-COS EC-GAL CO-PAC CO-CAR VE-ALL VE-MAR PA-PAC PA-BDT CR-GUA CR-NIC CR-PAC CR-OSA CR-CAR NI-RIV NI-NW SV-LIB SV-ORI GT-PAC MX-OAX MX-PAC MX-NAY MX-BCS MX-BCS-N MX-CAR BB-ALL DO-ALL GP-ALL MQ-ALL BS-ALL TT-ALL US-HI-KAU US-HI-BIG AU-QLD-SC AU-QLD-GC AU-NSW-NR AU-NSW-MN AU-NSW-NC AU-NSW-SYD AU-NSW-SC AU-VIC-SC AU-VIC-PI AU-VIC-W AU-TAS AU-SA AU-SA-ADL AU-SA-EYR AU-WA-MR AU-WA-PER AU-WA-NW AU-WA-GAS NZ-NTL NZ-AKL NZ-RAG NZ-TAR NZ-BOP NZ-GIS NZ-WEL NZ-KAI NZ-OTA NZ-WC FJ-MAM FJ-SOU PF-TAH PF-ISL WS-ALL TO-ALL VU-ALL PG-ALL ID-BAL-BUK ID-BAL-W ID-BAL-E ID-JAV-E ID-JAV-W ID-LOM ID-SBW ID-SMB ID-ROT ID-MEN ID-NIA ID-KRU PH-SIA PH-LUZ PH-EAS LK-E LK-S MV-NMA MV-SMA MV-SOU MV-CEN JP-CHI JP-SHO JP-IZU JP-IBA JP-SHK JP-KYU TW-E TW-NE IN-W IN-E VN-ALL CN-HAI ZA-WC-CPT ZA-WC-WCO ZA-WC-GR ZA-EC-JB ZA-EC-PE ZA-EC-WLD ZA-KZN-DBN ZA-KZN-N ZA-KZN-S NA-ERO MA-TAG MA-N MA-S SN-ALL LR-ALL GH-ALL MZ-S MZ-INH MG-ALL RE-ALL MU-ALL CV-ALL FR-VEN FR-BRE ES-CN-E PT-ALG PT-AZO PT-MAD GB-CON GB-SCO IE-NW NO-S NO-N DK-ALL DE-ALL IT-SAR IS-ALL.

### Control de unidades y convenciones por fuente

Promedios ponderados por horas sobre todas las estaciones de cada fuente: velocidad media observada (a 10 m), sesgo y rmse de velocidad del modelo, error medio absoluto de dirección y sesgo circular (cerca de ±180° indicaría una convención "hacia"; un sesgo de velocidad cerca de ×1,9 o ×0,5, nudos por m/s).

| Fuente | Modelo | horas | obs m/s | sesgo m/s | rmse m/s | dir ° | sesgo dir ° |
|---|---|---|---|---|---|---|---|
| Copernicus Marine In Situ | UKMO | 4344 | 8.5 | -0.34 | 1.43 | 14 | 3 |
| Copernicus Marine In Situ | GEM | 3082 | 6.8 | 0.32 | 1.54 | 20 | 6 |
| Copernicus Marine In Situ | ECMWF IFS | 29579 | 6.5 | 0.46 | 1.96 | 21 | -1 |
| Copernicus Marine In Situ | ICON | 23687 | 6.4 | 0.24 | 2.00 | 21 | -4 |
| Copernicus Marine In Situ | JMA | 2091 | 7.9 | 0.33 | 2.09 | 19 | 1 |
| Copernicus Marine In Situ | GFS | 29579 | 6.5 | 0.64 | 2.10 | 22 | -1 |
| Copernicus Marine In Situ | Météo-France | 24406 | 6.3 | 0.80 | 2.20 | 21 | -4 |
| Marine Institute | UKMO | 3604 | 8.7 | -0.11 | 1.39 | 12 | 5 |
| Marine Institute | ICON | 3604 | 8.7 | 0.40 | 1.44 | 12 | 3 |
| Marine Institute | ECMWF IFS | 3604 | 8.7 | 0.24 | 1.45 | 11 | 4 |
| Marine Institute | GFS | 3604 | 8.7 | 0.60 | 1.70 | 13 | 5 |
| Marine Institute | Météo-France | 3604 | 8.7 | 0.67 | 1.86 | 14 | 6 |
| NOAA NDBC | GFS | 39587 | 6.7 | -0.32 | 1.60 | 13 | 2 |
| NOAA NDBC | GEM | 39587 | 6.7 | -0.39 | 1.73 | 15 | 3 |
| NOAA NDBC | ECMWF IFS | 39587 | 6.7 | -0.38 | 1.76 | 15 | 3 |

## Próximos pasos

- Fuentes con cuenta o clave que faltan: **Copernicus Marine** (In Situ TAC: boyas de Europa, Brasil, Sudáfrica, Japón, con viento), **CANDHIS** (Francia), **Channel Coastal Observatory** (Inglaterra), **Puertos del Estado** (España), **IH Portugal**, **SIMCOSTA/PNBOIA** directo (Brasil), **CMEMS** para Uruguay y Argentina.
- Los meses cambian el ganador (verano/invierno, swell/viento): mirar varias corridas mensuales antes de pasar una sugerencia a `models.csv` por PR.
- Las boyas lejos de la costa validan el modelo en mar abierto, no el punto de olas del pico: preferir boyas someras (CDIP, AODN, MI) cuando haya.
- Viento: casi todas las estaciones son de EE. UU. (NDBC) e Irlanda; las costeras miden efectos locales (muelles, edificios, brisa) y las que todos los modelos erran por más de 35 % se descartan. Fuera de ahí sigue `gfs_seamless`.
