# Picos: controles por pico

Generado 2026-12-05 09:05 UTC por `tools/check_spots.py` (issue #7, §5.2, §5.4 y §5.8). 217 regiones, 2527 picos.

- **Orientación (§5.2):** olas de los últimos 14 días y los próximos 2 en el punto de olas de cada pico (el modelo de su zona). Se marca un pico al que las olas de al menos 0.3 m casi nunca le llegan a menos de 55° de hacia donde mira, o de su ventana de swell si la tiene (menos del 5 % de las horas) mientras a su zona sí (al menos 25 %).
- **Zona entera:** en una zona donde la mayoría tampoco las recibe de frente (menos del 25 %) los vecinos no dicen nada: ahí se marca el pico con mar (olas de al menos 0.3 m en el 25 % de las horas o más) que casi nunca las recibe de frente.
- **Temporada:** los marcados por la orientación se miran de nuevo con 92 días de olas; 92 dejaron de estarlo (en dos semanas no les tocaba su ventana de swell).
- **Vecinos (§5.4):** se marca un pico sin olas todo ese tiempo, o con más del doble de la altura media de su zona.
- **Celdas:** la celda de la que contesta la API a cada pico, abajo las que no son buenas.
- **Emblemáticos (§5.8):** la posición contra fuentes públicas (el ítem más cercano con su nombre en Wikidata o GeoNames, hasta 6 km; si no, OpenStreetMap; si no, el ítem de otro nombre del que se tomó a mano la posición, en el `src` de la semilla): 324 bien (a menos de 1.5 km; 13 de ellos por la fuente de su semilla), 1 lejos, 14 lejos pero revisados a mano (el ítem es el pueblo, un hotel u otra ola: `checked` en la semilla), 53 sin fuente (revisar a mano; `validation/lookup.md` tiene lo que hay con su nombre alrededor), 0 sin respuesta.
- Open-Meteo: 46 pedidos, ~5097 llamadas de las 10.000 diarias gratuitas.

## Orientación probablemente del lado equivocado (1)

Mira a más de 135° de sus vecinos (a 30 km) y de las olas, y dada vuelta coincide con ellos: casi seguro se calculó del otro lado de una punta, una isla o una laguna. Se corrige con `facing=` en la semilla.

| Región | Pico | Mira a | Vecinos | Olas desde |
|---|---|---|---|---|
| ES-CN-W | MELENARA | 130° | 331° | 352° |

## Zonas enteras que casi nunca reciben las olas de frente (4)

Zonas con 3 picos o más que, en 92 días, casi nunca recibieron las olas de frente aunque había mar, y a las que la comparación con los vecinos no ve porque están todos igual. O la orientación de toda la costa se calculó del lado equivocado, o son reefs y puntas a los que el swell entra dando la vuelta: ahí la orientación de la costa está bien para el viento y lo que falta es la ventana de swell del pico.

| Región | Marcados | Puntas y reefs | Miran a | Olas desde | Picos |
|---|---|---|---|---|---|
| AU-VIC-W | 4 de 9 | 0 | 114° | 225° | WYE RIVER, KENNETT RIVER, PORT FAIRY EAST, BRIDGEWATER BAY |
| TO-ALL | 3 de 6 | 3 | 313° | 118° | MOTELS, KAMIKAZE'S, LIGHTHOUSE |
| ZA-EC-PE | 3 de 19 | 2 | 21° | 200° | HOBIE BEACH, MILLERS, BAKED BEANS |
| ZA-WC-WCO | 3 de 6 | 1 | 317° | 225° | MELKBOS, PATERNOSTER, JACOBSBAAI |

## Celdas de olas para mirar (56)

La celda desde la que contesta la API cuando se le pregunta como las apps (sin `cell_selection`). Se marca el punto de olas que la API corre o que queda detrás de la playa (a más de 75° de hacia donde mira, o de su ventana de swell), el pico que la API corre a una celda detrás de la playa o a más de 35 km, y el que contesta desde su propia celda cuando esa queda detrás de la playa y tiene menos del 70 % de las olas de la de enfrente (una laguna, una bahía detrás de una isla de barrera o de una punta). A veces es con razón: su celda es tierra y la siguiente queda de costado. Se corrige con `wave=` en la semilla, después de mirar la celda; «Enfrente» es la celda que se propone (a menos de 75° y de 25 km, con olas, y desde la que contesta la API), con la altura media de las dos.

| Región | Pico | Punto de olas | Celda | Por qué | Enfrente |
|---|---|---|---|---|---|
| AU-NSW-SC | SURF BEACH | — | -36.00, 150.25 (1.3 m) | la API lo contesta desde una celda detrás de la playa (a 89° de hacia donde mira, 27 km) | — |
| AU-TAS | CLIFTON BEACH | — | -43.00, 147.50 (0.4 m) | la API lo contesta desde su celda, que queda detrás de la playa (a 129° de hacia donde mira, 2 km): 0.4 m de media contra 1.0 m en la de enfrente, a 29 km (ninguna a menos de 25 km) | — |
| AU-VIC-SC | POINT LONSDALE | — | -38.25, 144.75 (0.7 m) | la API lo contesta desde su celda, que queda detrás de la playa (a 135° de hacia donde mira, 13 km): 0.7 m de media contra 1.5 m en la de enfrente, a 25 km (ninguna a menos de 25 km) | — |
| AU-VIC-SC | COLLENDINA | — | -38.25, 144.75 (0.7 m) | la API lo contesta desde una celda detrás de la playa (a 105° de hacia donde mira, 18 km) | — |
| BR-NE-CE | LAGOINHA | -3.33, -39.00 | -3.33, -39.00 (1.1 m) | punto de olas detrás de la playa (a 88° de hacia donde mira, 15 km) | -3.1667;-39.1667 (1.2 m) |
| BR-NE-PE | PORTO DE GALINHAS | — | -8.67, -35.00 (1.2 m) | la API lo contesta desde una celda detrás de la playa (a 92° de hacia donde mira, 18 km) | -8.5000;-34.8333 (1.2 m) |
| BR-RJ | POSTO 6 | — | -23.00, -43.25 (1.0 m) | la API lo contesta desde su celda, que queda detrás de la playa (a 169° de hacia donde mira, 7 km): 1.0 m de media contra 1.4 m en la de enfrente, a 35 km (ninguna a menos de 25 km) | — |
| BR-SC-NOR | MARISCAL | — | -27.25, -48.50 (0.6 m) | la API lo contesta desde su celda, que queda detrás de la playa (a 75° de hacia donde mira, 9 km): 0.6 m de media contra 1.4 m en la de enfrente, a 26 km (ninguna a menos de 25 km) | — |
| CL-CEN | PAPUDO | — | -32.50, -71.50 (1.4 m) | la API lo contesta desde su celda, que queda detrás de la playa (a 101° de hacia donde mira, 5 km): 1.4 m de media contra 2.1 m en la de enfrente, a 40 km (ninguna a menos de 25 km) | — |
| CL-CEN | EL QUISCO | — | -33.50, -71.75 (1.6 m) | la API lo contesta desde su celda, que queda detrás de la playa (a 132° de hacia donde mira, 13 km): 1.6 m de media contra 2.2 m en la de enfrente, a 32 km (ninguna a menos de 25 km) | — |
| CL-MAU | COCHOLGÜE | — | -36.50, -73.00 (1.3 m) | la API lo contesta desde su celda, que queda detrás de la playa (a 82° de hacia donde mira, 11 km): 1.3 m de media contra 1.8 m en la de enfrente, a 27 km (ninguna a menos de 25 km) | — |
| CL-MAU | PUNTA LAVAPIÉ | — | -37.00, -73.50 (1.6 m) | la API lo contesta desde su celda, que queda detrás de la playa (a 126° de hacia donde mira, 18 km): 1.6 m de media contra 2.4 m en la de enfrente | -37.0000;-73.7500 (2.4 m) |
| CR-OSA | MATAPALO | 8.33, -83.33 | 8.33, -83.33 (1.2 m) | punto de olas detrás de la playa (a 94° de hacia donde mira, 7 km) | 8.1667;-83.3333 (1.2 m) |
| ES-CN-W | PUNTA BLANCA | — | 28.17, -16.83 (0.6 m) | la API lo contesta desde su celda, que queda detrás de la playa (a 90° de hacia donde mira, 5 km): 0.6 m de media contra 1.0 m en la de enfrente | 28.1667;-17.0000 (1.0 m) |
| ES-GAL | ORZAN | — | 43.50, -8.33 (2.0 m) | la API lo contesta desde una celda detrás de la playa (a 79° de hacia donde mira, 15 km) | 43.5000;-8.5000 (2.1 m) |
| FR-PBA | LA BARRE | — | 43.67, -1.50 (1.9 m) | la API lo contesta desde una celda detrás de la playa (a 79° de hacia donde mira, 16 km) | 43.5000;-1.6667 (1.8 m) |
| FR-VEN | PONTAILLAC | — | 45.67, -1.17 (0.3 m) | la API lo contesta desde su celda, que queda detrás de la playa (a 79° de hacia donde mira, 10 km): 0.3 m de media contra 1.7 m en la de enfrente | 45.6667;-1.3333 (1.6 m) |
| GB-CON | TREVAUNANCE COVE | — | 50.33, -5.33 (1.6 m) | la API lo contesta desde una celda detrás de la playa (a 76° de hacia donde mira, 9 km) | 50.5000;-5.1667 (1.7 m) |
| GB-WAL | RHOSNEIGR | — | 53.25, -4.75 (1.2 m) | la API lo contesta desde una celda detrás de la playa (a 78° de hacia donde mira, 16 km) | — |
| ID-LOM | SELONG BELANAK | — | -9.00, 116.17 (1.5 m) | la API lo contesta desde una celda detrás de la playa (a 87° de hacia donde mira, 14 km) | — |
| ID-MEN | PITSTOPS | — | -1.83, 99.33 (0.7 m) | la API lo contesta desde su celda, que queda detrás de la playa (a 161° de hacia donde mira, 9 km): 0.7 m de media contra 1.2 m en la de enfrente, a 34 km (ninguna a menos de 25 km) | — |
| ID-ROT | SQUEALERS | — | -11.00, 122.83 (0.8 m) | la API lo contesta desde una celda detrás de la playa (a 85° de hacia donde mira, 16 km) | -11.0000;122.6667 (0.9 m) |
| ID-ROT | SUCKY MAMAS | — | -11.00, 122.83 (0.8 m) | la API lo contesta desde una celda detrás de la playa (a 80° de hacia donde mira, 18 km) | -11.0000;122.6667 (0.9 m) |
| LK-E | ARUGAM BAY | — | 6.83, 82.00 (1.2 m) | la API lo contesta desde una celda detrás de la playa (a 92° de hacia donde mira, 18 km) | — |
| LK-E | BABY POINT | — | 6.83, 82.00 (1.2 m) | la API lo contesta desde una celda detrás de la playa (a 77° de hacia donde mira, 18 km) | — |
| LK-E | CROCODILE ROCK | — | 6.67, 81.83 (1.2 m) | la API lo contesta desde una celda detrás de la playa (a 100° de hacia donde mira, 16 km) | 6.8333;82.0000 (1.2 m) |
| MV-NMA | JAILBREAKS | — | 4.33, 73.50 (0.7 m) | la API lo contesta desde su celda, que queda detrás de la playa (a 155° de hacia donde mira, 9 km): 0.6 m de media contra 0.9 m en la de enfrente | 4.3333;73.6667 (0.9 m) |
| MX-CAR | PLAYA DEL CARMEN | — | 20.67, -87.00 (0.6 m) | la API lo contesta desde su celda, que queda detrás de la playa (a 84° de hacia donde mira, 8 km): 0.6 m de media contra 0.8 m en la de enfrente | 20.6667;-86.8333 (0.8 m) |
| MX-OAX | SAN AGUSTINILLO | — | 15.67, -96.67 (1.1 m) | la API lo contesta desde una celda detrás de la playa (a 82° de hacia donde mira, 13 km) | 15.5000;-96.5000 (1.3 m) |
| MX-OAX | ZIPOLITE | — | 15.67, -96.67 (1.1 m) | la API lo contesta desde una celda detrás de la playa (a 86° de hacia donde mira, 16 km) | 15.5000;-96.5000 (1.3 m) |
| NA-ERO | THE MOLE | — | -22.75, 14.50 (1.1 m) | la API lo contesta desde su celda, que queda detrás de la playa (a 101° de hacia donde mira, 9 km): 1.1 m de media contra 1.9 m en la de enfrente, a 29 km (ninguna a menos de 25 km) | — |
| NZ-BOP | MAKETU | — | -37.75, 176.50 (0.6 m) | la API lo contesta desde su celda, que queda detrás de la playa (a 121° de hacia donde mira, 4 km): 0.6 m de media contra 0.9 m en la de enfrente, a 28 km (ninguna a menos de 25 km) | — |
| NZ-OTA | ORETI BEACH | — | -46.50, 168.25 (0.5 m) | la API lo contesta desde su celda, que queda detrás de la playa (a 88° de hacia donde mira, 7 km): 0.4 m de media contra 2.5 m en la de enfrente, a 56 km (ninguna a menos de 25 km) | — |
| NZ-WEL | MAKARA BEACH | — | -41.25, 174.50 (1.7 m) | la API lo contesta desde una celda detrás de la playa (a 80° de hacia donde mira, 18 km) | -41.0000;174.7500 (1.6 m) |
| PR-NW | JOBOS | — | 18.50, -67.17 (0.9 m) | la API lo contesta desde su celda, que queda detrás de la playa (a 84° de hacia donde mira, 10 km): 0.9 m de media contra 1.4 m en la de enfrente | 18.6667;-67.0000 (1.4 m) |
| PR-NW | TABLE TOPS | — | 18.50, -67.17 (0.9 m) | la API lo contesta desde su celda, que queda detrás de la playa (a 85° de hacia donde mira, 3 km): 0.9 m de media contra 1.4 m en la de enfrente | 18.6667;-67.1667 (1.4 m) |
| PR-NW | INDICATORS | — | 18.33, -67.33 (0.8 m) | la API lo contesta desde su celda, que queda detrás de la playa (a 95° de hacia donde mira, 7 km): 0.8 m de media contra 1.2 m en la de enfrente | 18.5000;-67.3333 (1.2 m) |
| PR-NW | DOMES | — | 18.33, -67.33 (0.8 m) | la API lo contesta desde su celda, que queda detrás de la playa (a 98° de hacia donde mira, 8 km): 0.8 m de media contra 1.2 m en la de enfrente | 18.5000;-67.3333 (1.2 m) |
| PR-NW | SANDY BEACH | — | 18.33, -67.33 (0.8 m) | la API lo contesta desde su celda, que queda detrás de la playa (a 98° de hacia donde mira, 9 km): 0.8 m de media contra 1.2 m en la de enfrente | 18.5000;-67.3333 (1.2 m) |
| PR-NW | DOGMAN'S | — | 18.33, -67.33 (0.8 m) | la API lo contesta desde su celda, que queda detrás de la playa (a 90° de hacia donde mira, 7 km): 0.8 m de media contra 1.2 m en la de enfrente | 18.5000;-67.3333 (1.2 m) |
| PR-NW | STEPS | — | 18.33, -67.33 (0.8 m) | la API lo contesta desde su celda, que queda detrás de la playa (a 84° de hacia donde mira, 7 km): 0.8 m de media contra 1.2 m en la de enfrente | 18.5000;-67.3333 (1.2 m) |
| PR-NW | TRES PALMAS | — | 18.33, -67.33 (0.8 m) | la API lo contesta desde su celda, que queda detrás de la playa (a 86° de hacia donde mira, 7 km): 0.8 m de media contra 1.2 m en la de enfrente | 18.5000;-67.3333 (1.2 m) |
| PR-NW | MARIA'S | — | 18.33, -67.33 (0.8 m) | la API lo contesta desde su celda, que queda detrás de la playa (a 92° de hacia donde mira, 7 km): 0.8 m de media contra 1.2 m en la de enfrente | 18.5000;-67.3333 (1.2 m) |
| PT-ALG | AMOREIRA | — | 37.50, -8.83 (1.8 m) | la API lo contesta desde una celda detrás de la playa (a 85° de hacia donde mira, 17 km) | 37.3333;-9.0000 (1.9 m) |
| PT-MAD | JARDIM DO MAR | — | 32.67, -17.17 (1.1 m) | la API lo contesta desde su celda, que queda detrás de la playa (a 98° de hacia donde mira, 9 km): 1.2 m de media contra 1.7 m en la de enfrente | 32.6667;-17.3333 (1.8 m) |
| PT-MAD | PAUL DO MAR | — | 32.67, -17.17 (1.1 m) | la API lo contesta desde su celda, que queda detrás de la playa (a 156° de hacia donde mira, 11 km): 1.2 m de media contra 1.8 m en la de enfrente | 32.8333;-17.3333 (1.8 m) |
| US-CA-NOR | MANCHESTER | — | 38.91, -123.73 (3.0 m) | la API lo contesta desde una celda detrás de la playa (a 108° de hacia donde mira, 7 km) | 38.9807;-123.7808 (3.1 m) |
| US-CA-SF | FORT POINT | — | 37.86, -122.45 (0.3 m) | la API lo contesta desde su celda, que queda detrás de la playa (a 113° de hacia donde mira, 5 km): 0.3 m de media contra 2.4 m en la de enfrente | 37.7856;-122.6506 (2.4 m) |
| US-CA-SF | PACIFICA PIER | — | 37.57, -122.52 (2.5 m) | la API lo contesta desde una celda detrás de la playa (a 75° de hacia donde mira, 7 km) | 37.6450;-122.5634 (2.5 m) |
| US-CA-SF | MUIR BEACH | — | 37.79, -122.53 (2.0 m) | la API lo contesta desde una celda detrás de la playa (a 77° de hacia donde mira, 9 km) | 37.8559;-122.6944 (2.2 m) |
| US-HI-KAU | PAKALA | — | 21.90, -159.65 (1.0 m) | la API lo contesta desde su celda, que queda detrás de la playa (a 87° de hacia donde mira, 4 km): 1.0 m de media contra 1.4 m en la de enfrente | 21.8981;-159.7431 (1.4 m) |
| US-NE | NARRAGANSETT | — | 41.37, -71.51 (1.0 m) | la API lo contesta desde una celda detrás de la playa (a 117° de hacia donde mira, 8 km) | 41.4411;-71.3525 (1.0 m) |
| US-PNW | OTTER ROCK | — | 44.82, -124.08 (2.9 m) | la API lo contesta desde una celda detrás de la playa (a 114° de hacia donde mira, 8 km) | 44.7452;-124.1667 (3.1 m) |
| US-PNW | BEVERLY BEACH | — | 44.82, -124.08 (2.9 m) | la API lo contesta desde una celda detrás de la playa (a 78° de hacia donde mira, 9 km) | 44.7452;-124.1667 (3.1 m) |
| ZA-EC-PE | CANNON ROCKS | — | -33.75, 26.75 (1.9 m) | la API lo contesta desde una celda detrás de la playa (a 85° de hacia donde mira, 20 km) | — |
| ZA-KZN-S | SCOTTBURGH | — | -30.50, 30.75 (2.1 m) | la API lo contesta desde una celda detrás de la playa (a 100° de hacia donde mira, 24 km) | -30.2500;31.0000 (2.1 m) |

## Picos marcados (120)

Muchos son puntas y arrecifes donde la ola entra dando la vuelta (la orientación de la playa está bien y el semáforo del swell es conservador ahí); se revisan a mano.

| Región | Pico | Emblemático | Mira a | Olas desde | Vecinos | Por qué |
|---|---|---|---|---|---|---|
| AU-QLD-GC | COOLANGATTA |  | 2° | 107° | 54° | las olas casi nunca le entran de frente (0 % de las horas; la zona 98 %) y en 92 días 3 % |
| AU-QLD-SC | DOUBLE ISLAND PT | sí | 17° | 98° | — | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 4 % |
| AU-TAS | CLIFTON BEACH | sí | 119° | 229° | — | las olas casi nunca le entran de frente (3 % de las horas; la zona 46 %) y en 92 días 4 % |
| AU-TAS | MARRAWAH |  | 344° | 235° | — | 3.0 m de media, más del doble de la zona (1.5 m); las olas casi nunca le entran de frente (0 % de las horas; la zona 46 %) y en 92 días 0 % |
| AU-TAS | GREEN POINT |  | 290° | 235° | — | 3.0 m de media, más del doble de la zona (1.5 m) |
| AU-VIC-SC | POINT IMPOSSIBLE |  | 127° | 203° | 151° | las olas casi nunca le entran de frente (0 % de las horas; la zona 93 %) y en 92 días 1 % |
| AU-VIC-SC | TORQUAY BACK BEACH |  | 133° | 221° | 154° | las olas casi nunca le entran de frente (0 % de las horas; la zona 93 %) y en 92 días 2 % |
| AU-VIC-SC | POINT ADDIS |  | 71° | 221° | 150° | las olas casi nunca le entran de frente (0 % de las horas; la zona 93 %) y en 92 días 1 % |
| AU-VIC-SC | URQUHART BLUFF |  | 130° | 221° | 142° | las olas casi nunca le entran de frente (0 % de las horas; la zona 93 %) y en 92 días 2 % |
| AU-VIC-SC | SPLIT POINT |  | 160° | 229° | 138° | las olas casi nunca le entran de frente (0 % de las horas; la zona 93 %) y en 92 días 2 % |
| AU-VIC-W | WYE RIVER |  | 110° | 229° | — | las olas casi nunca le entran de frente (0 % de las horas) y a su zona tampoco (5 %) y en 92 días 1 % |
| AU-VIC-W | KENNETT RIVER |  | 82° | 226° | — | las olas casi nunca le entran de frente (0 % de las horas) y a su zona tampoco (5 %) y en 92 días 1 % |
| AU-VIC-W | PORT FAIRY EAST |  | 140° | 219° | 172° | las olas casi nunca le entran de frente (0 % de las horas) y a su zona tampoco (5 %) y en 92 días 0 % |
| AU-VIC-W | BRIDGEWATER BAY |  | 125° | 226° | — | las olas casi nunca le entran de frente (0 % de las horas) y a su zona tampoco (5 %) y en 92 días 0 % |
| AU-WA-MR | HUZZAWOUIE |  | 7° | 233° | 270° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 1 % |
| AU-WA-MR | SOUTH POINT |  | 331° | 233° | 271° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 2 % |
| AU-WA-MR | PEA BREAK |  | 313° | 246° | 281° | las olas casi nunca le entran de frente (1 % de las horas; la zona 100 %) y en 92 días 3 % |
| AU-WA-MR | INJIDUP POINT |  | 350° | 246° | 280° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 1 % |
| AU-WA-MR | SMITHS |  | 318° | 246° | 281° | las olas casi nunca le entran de frente (1 % de las horas; la zona 100 %) y en 92 días 3 % |
| BB-ALL | BRANDONS |  | 277° | 42° | — | las olas casi nunca le entran de frente (0 % de las horas) y a su zona tampoco (6 %) y en 92 días 0 % |
| BB-ALL | DRILL HALL |  | 180° | 88° | — | las olas casi nunca le entran de frente (0 % de las horas) y a su zona tampoco (6 %) y en 92 días 3 % |
| BR-BA | ITAPUÃ |  | 224° | 107° | 138° | las olas casi nunca le entran de frente (4 % de las horas; la zona 96 %) y en 92 días 3 % |
| BR-NE-PE | CALHETAS |  | 19° | 103° | 86° | las olas casi nunca le entran de frente (0 % de las horas; la zona 93 %) y en 92 días 0 % |
| BR-NE-PE | GAIBU |  | 37° | 103° | 83° | las olas casi nunca le entran de frente (0 % de las horas; la zona 93 %) y en 92 días 3 % |
| BR-RJL | PRAIA GRANDE |  | 272° | 160° | 125° | las olas casi nunca le entran de frente (0 % de las horas; la zona 86 %) y en 92 días 1 % |
| BR-SC-NOR | ENSEADA |  | 357° | 110° | 100° | las olas casi nunca le entran de frente (0 % de las horas; la zona 96 %) y en 92 días 0 % |
| BR-SC-NOR | LAGOINHA |  | 316° | 100° | 79° | las olas casi nunca le entran de frente (0 % de las horas; la zona 96 %) y en 92 días 0 % |
| CA-BC-VI | WYA POINT |  | 90° | 229° | 216° | las olas casi nunca le entran de frente (0 % de las horas; la zona 74 %) y en 92 días 0 % |
| CL-CEN | PAPUDO |  | 19° | 247° | 278° | las olas casi nunca le entran de frente (0 % de las horas; la zona 61 %) y en 92 días 0 % |
| CL-NOR | LA ISLA |  | 309° | 213° | 273° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 0 % |
| CO-CAR | PUERTO COLOMBIA | sí | 305° | 47° | 328° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 3 % |
| CO-CAR | PRADOMAR |  | 292° | 23° | 334° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 4 % |
| CR-CAR | SALSA BRAVA | sí | 344° | 56° | 16° | las olas casi nunca le entran de frente (2 % de las horas; la zona 100 %) y en 92 días 4 % |
| CR-OSA | MATAPALO |  | 131° | 210° | 271° | las olas casi nunca le entran de frente (0 % de las horas; la zona 74 %) y en 92 días 0 % |
| CV-ALL | SANTA MARIA |  | 183° | 3° | — | las olas casi nunca le entran de frente (0 % de las horas; la zona 91 %) y en 92 días 0 % |
| ES-AND | LOS CAÑOS |  | 172° | 261° | 232° | las olas casi nunca le entran de frente (0 % de las horas; la zona 99 %) y en 92 días 3 % |
| ES-AND | BOLONIA |  | 191° | 307° | 221° | las olas casi nunca le entran de frente (0 % de las horas; la zona 99 %) y en 92 días 1 % |
| ES-CAN | OYAMBRE |  | 32° | 312° | 349° | las olas casi nunca le entran de frente (0 % de las horas; la zona 99 %) y en 92 días 4 % |
| ES-CAN | LA CONCHA |  | 36° | 321° | 337° | las olas casi nunca le entran de frente (0 % de las horas; la zona 99 %) y en 92 días 4 % |
| ES-CN-E | FLAG BEACH |  | 72° | 329° | 292° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 0 % |
| ES-CN-W | MELENARA |  | 130° | 352° | 331° | las olas casi nunca le entran de frente (5 % de las horas; la zona 76 %) y en 92 días 1 % |
| ES-CN-W | SARDINA |  | 249° | 336° | 328° | las olas casi nunca le entran de frente (0 % de las horas; la zona 76 %) y en 92 días 1 % |
| ES-PV | HONDARRIBIA |  | 15° | 302° | 328° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 3 % |
| ES-PV | MUNDAKA | sí | 64° | 321° | 332° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 1 % |
| FJ-MAM | RESTAURANTS | sí | 354° | 231° | 252° | las olas casi nunca le entran de frente (0 % de las horas; la zona 47 %) y en 92 días 0 % |
| FJ-MAM | WILKES PASSAGE |  | 297° | 204° | 256° | las olas casi nunca le entran de frente (0 % de las horas; la zona 47 %) y en 92 días 1 % |
| FR-VEN | LA TRANCHE |  | 151° | 262° | 242° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 0 % |
| GB-CON | TOWAN |  | 10° | 279° | 307° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 4 % |
| GB-NIR | BALLYCASTLE |  | 32° | 285° | 332° | las olas casi nunca le entran de frente (0 % de las horas; la zona 57 %) y en 92 días 4 % |
| GH-ALL | DIXCOVE |  | 107° | 187° | — | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 0 % |
| GP-ALL | TARARE |  | 300° | 66° | — | las olas casi nunca le entran de frente (0 % de las horas) y a su zona tampoco (0 %) y en 92 días 2 % |
| GP-ALL | PORT LOUIS |  | 270° | 65° | — | las olas casi nunca le entran de frente (0 % de las horas) y a su zona tampoco (0 %) y en 92 días 0 % |
| ID-BAL-BUK | DREAMLAND |  | 286° | 205° | 322° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 0 % |
| ID-BAL-E | SABA |  | 116° | 199° | — | las olas casi nunca le entran de frente (0 % de las horas; la zona 48 %) y en 92 días 0 % |
| ID-BAL-E | LEBIH |  | 139° | 199° | — | las olas casi nunca le entran de frente (3 % de las horas; la zona 48 %) y en 92 días 4 % |
| ID-BAL-E | PADANG GALAK |  | 132° | 199° | — | las olas casi nunca le entran de frente (0 % de las horas; la zona 48 %) y en 92 días 0 % |
| ID-BAL-E | SERANGAN |  | 145° | 210° | — | las olas casi nunca le entran de frente (0 % de las horas; la zona 48 %) y en 92 días 0 % |
| ID-JAV-E | 20-20 |  | 293° | 206° | 249° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 0 % |
| ID-JAV-W | OMBAK TUJUH |  | 327° | 210° | — | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 0 % |
| ID-JAV-W | MADASARI |  | 119° | 196° | 230° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 0 % |
| ID-LOM | KUTA LOMBOK |  | 140° | 211° | 227° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 0 % |
| ID-MEN | PITSTOPS |  | 290° | 196° | — | las olas casi nunca le entran de frente (0 % de las horas; la zona 99 %) y en 92 días 0 % |
| ID-ROT | T-LAND | sí | 290° | 225° | 246° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 0 % |
| IE-NW | AUGHRIS BEACH |  | 25° | 287° | 318° | las olas casi nunca le entran de frente (0 % de las horas; la zona 96 %) y en 92 días 2 % |
| LR-ALL | COTTON TREE |  | 307° | 203° | 290° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 0 % |
| MA-N | DAR BOUAZZA |  | 61° | 320° | — | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 2 % |
| MA-S | TIFNIT |  | 230° | 307° | — | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 2 % |
| MA-TAG | IMSOUANE | sí | 193° | 304° | 209° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 0 % |
| MV-CEN | MULI INSIDE |  | 345° | 100° | — | las olas casi nunca le entran de frente (2 % de las horas; la zona 31 %) y en 92 días 1 % |
| MX-NAY | EL ANCLOTE | sí | 149° | 239° | — | las olas casi nunca le entran de frente (0 % de las horas; la zona 98 %) y en 92 días 0 % |
| MX-OAX | LA PUNTA | sí | 301° | 210° | 210° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 4 % |
| MX-OAX | MAZUNTE |  | 123° | 210° | 187° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 0 % |
| MX-OAX | BARRA DE LA CRUZ | sí | 122° | 197° | — | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 0 % |
| MX-PAC | BARRA DE POTOSI |  | 329° | 211° | — | las olas casi nunca le entran de frente (0 % de las horas; la zona 90 %) y en 92 días 0 % |
| NA-ERO | SKELETON BAY | sí | 321° | 212° | — | las olas casi nunca le entran de frente (0 % de las horas) y a su zona tampoco (10 %) y en 92 días 0 % |
| NZ-OTA | PORPOISE BAY |  | 103° | 210° | — | las olas casi nunca le entran de frente (0 % de las horas) y a su zona tampoco (24 %) y en 92 días 4 % |
| NZ-OTA | COLAC BAY |  | 159° | 259° | — | las olas casi nunca le entran de frente (0 % de las horas) y a su zona tampoco (24 %) y en 92 días 0 % |
| PE-LIM | LOS YUYOS |  | 288° | 216° | 244° | las olas casi nunca le entran de frente (2 % de las horas; la zona 100 %) y en 92 días 4 % |
| PE-LLB | LA FAROLA |  | 300° | 215° | 256° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 0 % |
| PE-NOR | LOS ÓRGANOS |  | 12° | 280° | 325° | las olas casi nunca le entran de frente (0 % de las horas; la zona 76 %) y en 92 días 0 % |
| PH-SIA | ROCK ISLAND |  | 180° | 60° | 42° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 4 % |
| PR-NW | GAS CHAMBERS |  | 234° | 38° | 285° | las olas casi nunca le entran de frente (0 % de las horas; la zona 70 %) y en 92 días 0 % |
| PR-NW | CRASH BOAT |  | 239° | 38° | 285° | las olas casi nunca le entran de frente (0 % de las horas; la zona 70 %) y en 92 días 0 % |
| PR-NW | CÓRCEGA |  | 246° | 23° | 284° | las olas casi nunca le entran de frente (0 % de las horas; la zona 70 %) y en 92 días 0 % |
| PT-ALG | ZAVIAL |  | 173° | 288° | 280° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 2 % |
| PT-AZO | ALMOXARIFE |  | 68° | 298° | — | las olas casi nunca le entran de frente (0 % de las horas; la zona 44 %) y en 92 días 0 % |
| PT-MAD | MACHICO |  | 122° | 328° | — | las olas casi nunca le entran de frente (0 % de las horas; la zona 64 %) y en 92 días 0 % |
| PT-MAD | RIBEIRA DA JANELA |  | 80° | 322° | 205° | las olas casi nunca le entran de frente (0 % de las horas; la zona 64 %) y en 92 días 4 % |
| RE-ALL | BOUCAN CANOT |  | 311° | 211° | 279° | las olas casi nunca le entran de frente (0 % de las horas; la zona 75 %) y en 92 días 0 % |
| RE-ALL | SAINT-LEU |  | 282° | 213° | 276° | las olas casi nunca le entran de frente (0 % de las horas; la zona 75 %) y en 92 días 0 % |
| RE-ALL | BARACHOIS |  | 325° | 100° | 307° | las olas casi nunca le entran de frente (0 % de las horas; la zona 75 %) y en 92 días 0 % |
| RE-ALL | AIGRETTES |  | 303° | 211° | 280° | las olas casi nunca le entran de frente (0 % de las horas; la zona 75 %) y en 92 días 0 % |
| SN-ALL | NGOR LEFT |  | 68° | 321° | 283° | las olas casi nunca le entran de frente (0 % de las horas; la zona 87 %) y en 92 días 0 % |
| TO-ALL | MOTELS |  | 311° | 118° | 301° | las olas casi nunca le entran de frente (4 % de las horas) y a su zona tampoco (18 %) y en 92 días 1 % |
| TO-ALL | KAMIKAZE'S |  | 308° | 118° | 301° | las olas casi nunca le entran de frente (4 % de las horas) y a su zona tampoco (18 %) y en 92 días 1 % |
| TO-ALL | LIGHTHOUSE |  | 319° | 118° | 299° | las olas casi nunca le entran de frente (4 % de las horas) y a su zona tampoco (18 %) y en 92 días 1 % |
| US-CA-CEN | PIRATE'S COVE |  | 175° | 283° | 254° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 3 % |
| US-CA-LA | HAGGERTY'S |  | 337° | 263° | 237° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 0 % |
| US-CA-LA | CABRILLO BEACH |  | 126° | 252° | 262° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 2 % |
| US-CA-SC | MITCHELL'S COVE |  | 161° | 271° | 198° | las olas casi nunca le entran de frente (0 % de las horas; la zona 75 %) y en 92 días 3 % |
| US-CA-SC | 38TH AVE |  | 144° | 271° | 196° | las olas casi nunca le entran de frente (0 % de las horas; la zona 75 %) y en 92 días 0 % |
| US-CA-SC | SEWER PEAK |  | 158° | 271° | 195° | las olas casi nunca le entran de frente (0 % de las horas; la zona 75 %) y en 92 días 3 % |
| US-CA-SC | CAPITOLA |  | 157° | 271° | 195° | las olas casi nunca le entran de frente (0 % de las horas; la zona 75 %) y en 92 días 3 % |
| US-HI-BIG | HONOLI'I | sí | 88° | 40° | — | 2.3 m de media, más del doble de la zona (0.9 m) |
| US-HI-BIG | RICHARDSONS |  | 35° | 39° | — | 2.4 m de media, más del doble de la zona (0.9 m) |
| US-HI-BIG | POHOIKI |  | 162° | 66° | — | 2.0 m de media, más del doble de la zona (0.9 m) |
| US-HI-BIG | LAUPAHOEHOE |  | 58° | 28° | — | 2.3 m de media, más del doble de la zona (0.9 m) |
| US-HI-BIG | WAIPIO |  | 15° | 28° | — | 2.3 m de media, más del doble de la zona (0.9 m) |
| US-HI-BIG | POLOLU |  | 57° | 37° | 319° | 2.3 m de media, más del doble de la zona (0.9 m) |
| US-HI-MAS | MALA WHARF |  | 272° | 23° | 229° | las olas casi nunca le entran de frente (0 % de las horas) y a su zona tampoco (11 %) y en 92 días 1 % |
| VU-ALL | LENAKEL |  | 266° | 156° | — | las olas casi nunca le entran de frente (0 % de las horas) y a su zona tampoco (9 %) y en 92 días 2 % |
| ZA-EC-PE | HOBIE BEACH |  | 24° | 200° | — | las olas casi nunca le entran de frente (0 % de las horas) y a su zona tampoco (8 %) y en 92 días 0 % |
| ZA-EC-PE | MILLERS |  | 15° | 200° | — | las olas casi nunca le entran de frente (0 % de las horas) y a su zona tampoco (8 %) y en 92 días 0 % |
| ZA-EC-PE | BAKED BEANS |  | 24° | 200° | — | las olas casi nunca le entran de frente (0 % de las horas) y a su zona tampoco (8 %) y en 92 días 0 % |
| ZA-WC-CPT | LLANDUDNO | sí | 311° | 224° | 248° | las olas casi nunca le entran de frente (0 % de las horas; la zona 96 %) y en 92 días 0 % |
| ZA-WC-CPT | LONG BEACH | sí | 344° | 221° | 248° | las olas casi nunca le entran de frente (0 % de las horas; la zona 96 %) y en 92 días 0 % |
| ZA-WC-GR | SANTOS |  | 50° | 205° | 142° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 0 % |
| ZA-WC-WCO | MELKBOS |  | 310° | 226° | — | las olas casi nunca le entran de frente (0 % de las horas) y a su zona tampoco (10 %) y en 92 días 0 % |
| ZA-WC-WCO | PATERNOSTER |  | 322° | 224° | — | las olas casi nunca le entran de frente (0 % de las horas) y a su zona tampoco (10 %) y en 92 días 1 % |
| ZA-WC-WCO | JACOBSBAAI |  | 318° | 224° | — | las olas casi nunca le entran de frente (0 % de las horas) y a su zona tampoco (10 %) y en 92 días 1 % |

## Emblemáticos lejos de su ítem en Wikidata, GeoNames u OpenStreetMap

| Región | Pico | Distancia | Ítem |
|---|---|---|---|
| BR-NE-RN | PRAIA DO AMOR | 1.9 km | [Q10352940](https://www.wikidata.org/wiki/Q10352940) Praia do Amor (-6.23436, -35.05769) |

## Emblemáticos sin fuente en Wikidata, GeoNames ni OpenStreetMap (revisar a mano)

AU-NSW-SYD/OURS, AU-VIC-SC/WINKIPOP, AU-WA-MR/MAIN BREAK, AU-WA-MR/NORTH POINT, BR-BA/TIRIRICA, CL-NOR/EL GRINGO, CR-GUA/WITCH'S ROCK, CR-OSA/PAVONES, ES-CN-E/EL QUEMAO, ES-CN-W/EL FRONTON, ES-CN-W/LA IZQUIERDA, FJ-MAM/CLOUDBREAK, FJ-MAM/RESTAURANTS, FJ-MAM/SWIMMING POOLS, ID-BAL-E/SHIPWRECKS, ID-JAV-E/MONEY TREES, ID-MEN/MACARONIS, ID-MEN/KANDUI LEFT, ID-MEN/RIFLES, ID-ROT/T-LAND, ID-SBW/SUPERSUCK, IE-NW/EASKEY, IE-SW/AILEEN'S, LK-E/WHISKEY POINT, MA-N/SAFI LE JARDIN, MV-NMA/PASTA POINT, MV-NMA/SULTANS, MV-NMA/HONKY'S, MV-NMA/COKES, MV-NMA/CHICKENS, MV-NMA/JAILBREAKS, MV-SOU/TIGER STRIPES, MV-SOU/BEACONS, MX-BCS/ZIPPERS, NA-ERO/SKELETON BAY, NZ-GIS/CENTRES, NZ-GIS/WHALES, NZ-GIS/THE ISLAND, NZ-KAI/MEATWORKS, NZ-NTL/SUPER TUBES, NZ-NTL/MUKIES 2, NZ-NTL/MUKIES 1, NZ-NTL/PEAKS, NZ-RAG/INDICATORS, PH-SIA/JACKING HORSE, SV-ORI/LAS FLORES, US-HI-BIG/BANYANS, US-HI-KAU/PK'S, US-HI-OAN/BACKDOOR, US-NE/RUGGLES, ZA-EC-JB/BRUCE'S BEAUTIES, ZA-WC-CPT/DUNGEONS, ZA-WC-CPT/SUNSET REEF

## Zonas

| Región | Modelo | Altura media (mediana) | Olas de frente (mediana) |
|---|---|---|---|
| AR-BAN | ncep_gfswave025 | 0.9 m | 89 % |
| AR-MDP | ncep_gfswave025 | 1.1 m | 90 % |
| AR-SUR | ncep_gfswave025 | 0.8 m | 82 % |
| AU-NSW-MN | ncep_gfswave025 | 1.5 m | 67 % |
| AU-NSW-NC | ncep_gfswave025 | 1.4 m | 54 % |
| AU-NSW-NR | ncep_gfswave025 | 1.5 m | 76 % |
| AU-NSW-SC | ncep_gfswave025 | 1.5 m | 69 % |
| AU-NSW-SYD | ncep_gfswave025 | 1.6 m | 58 % |
| AU-QLD-GC | ncep_gfswave025 | 1.1 m | 98 % |
| AU-QLD-SC | ncep_gfswave025 | 1.2 m | 100 % |
| AU-SA-ADL | ecmwf_wam | 0.8 m | 95 % |
| AU-SA-EYR | ncep_gfswave025 | 1.2 m | 98 % |
| AU-SA | ecmwf_wam | 1.7 m | 96 % |
| AU-TAS | ncep_gfswave025 | 1.5 m | 46 % |
| AU-VIC-PI | ncep_gfswave025 | 1.5 m | 100 % |
| AU-VIC-SC | ncep_gfswave025 | 1.2 m | 93 % |
| AU-VIC-W | ncep_gfswave025 | 2.5 m | 5 % |
| AU-WA-GAS | ncep_gfswave025 | 1.3 m | 100 % |
| AU-WA-MR | ncep_gfswave025 | 2.5 m | 100 % |
| AU-WA-NW | ncep_gfswave025 | 1.8 m | 100 % |
| AU-WA-PER | ncep_gfswave025 | 1.8 m | 100 % |
| BB-ALL | ncep_gfswave016 | 1.4 m | 6 % |
| BR-BA | ncep_gfswave025 | 1.0 m | 96 % |
| BR-ES | ncep_gfswave025 | 1.1 m | 90 % |
| BR-NE-CE | ncep_gfswave016 | 1.1 m | 79 % |
| BR-NE-PE | ncep_gfswave016 | 1.0 m | 93 % |
| BR-NE-RN | ncep_gfswave016 | 1.2 m | 93 % |
| BR-NOR | ncep_gfswave016 | 1.4 m | 41 % |
| BR-RJ | ncep_gfswave025 | 1.0 m | 99 % |
| BR-RJL | ncep_gfswave025 | 1.3 m | 86 % |
| BR-RS-SUL | ncep_gfswave025 | 1.1 m | 93 % |
| BR-RS | ncep_gfswave025 | 1.4 m | 74 % |
| BR-SC-FLN | ncep_gfswave025 | 1.5 m | 56 % |
| BR-SC-NOR | ncep_gfswave025 | 1.0 m | 96 % |
| BR-SC-SUL | ncep_gfswave025 | 1.5 m | 84 % |
| BR-SP | ncep_gfswave025 | 1.0 m | 95 % |
| BS-ALL | ncep_gfswave016 | 1.3 m | 90 % |
| CA-BC-VI | ecmwf_wam | 2.6 m | 74 % |
| CA-NS | ncep_gfswave016 | 1.2 m | 98 % |
| CL-CEN | ncep_gfswave025 | 1.9 m | 61 % |
| CL-MAU | ncep_gfswave025 | 1.6 m | 48 % |
| CL-NOR | ncep_gfswave025 | 1.6 m | 100 % |
| CL-PIC | ncep_gfswave025 | 2.1 m | 82 % |
| CL-SUR | ncep_gfswave025 | 1.7 m | 100 % |
| CN-HAI | ncep_gfswave016 | 1.4 m | 2 % |
| CO-CAR | ncep_gfswave016 | 1.4 m | 100 % |
| CO-PAC | ncep_gfswave016 | 0.6 m | 100 % |
| CR-CAR | ncep_gfswave016 | 1.3 m | 100 % |
| CR-GUA | ncep_gfswave016 | 1.0 m | 98 % |
| CR-NIC | ncep_gfswave016 | 0.9 m | 100 % |
| CR-OSA | ncep_gfswave016 | 1.2 m | 74 % |
| CR-PAC | ncep_gfswave016 | 0.8 m | 100 % |
| CV-ALL | ncep_gfswave016 | 1.2 m | 91 % |
| DE-ALL | ncep_gfswave025 | 1.1 m | 61 % |
| DK-ALL | ncep_gfswave025 | 1.4 m | 46 % |
| DO-ALL | ncep_gfswave016 | 1.3 m | 68 % |
| EC-COS | ncep_gfswave016 | 0.8 m | 100 % |
| EC-GAL | ncep_gfswave016 | 1.1 m | 93 % |
| ES-AND | ncep_gfswave016 | 0.7 m | 99 % |
| ES-AST | ncep_gfswave016 | 1.7 m | 100 % |
| ES-CAN | ncep_gfswave016 | 1.8 m | 99 % |
| ES-CN-E | ncep_gfswave016 | 1.5 m | 100 % |
| ES-CN-W | ncep_gfswave016 | 1.1 m | 76 % |
| ES-GAL | ncep_gfswave016 | 2.0 m | 97 % |
| ES-PV | ncep_gfswave016 | 1.5 m | 100 % |
| FJ-MAM | ncep_gfswave025 | 1.2 m | 47 % |
| FJ-SOU | ncep_gfswave025 | 1.3 m | 85 % |
| FR-BRE | ncep_gfswave016 | 1.6 m | 99 % |
| FR-GIR | ncep_gfswave016 | 1.9 m | 100 % |
| FR-HOS | ncep_gfswave016 | 1.9 m | 100 % |
| FR-PBA | ncep_gfswave016 | 1.9 m | 100 % |
| FR-VEN | ncep_gfswave016 | 1.3 m | 100 % |
| GB-CON | ncep_gfswave016 | 1.7 m | 100 % |
| GB-DEV | ncep_gfswave016 | 1.4 m | 77 % |
| GB-NE | ncep_gfswave025 | 1.2 m | 62 % |
| GB-NIR | ecmwf_wam | 1.2 m | 57 % |
| GB-SCO | ncep_gfswave025 | 1.8 m | 66 % |
| GB-SOU | ncep_gfswave016 | 1.3 m | 66 % |
| GB-WAL | ncep_gfswave025 | 1.4 m | 92 % |
| GH-ALL | ncep_gfswave016 | 0.9 m | 100 % |
| GP-ALL | ncep_gfswave016 | 1.4 m | 0 % |
| GT-PAC | ncep_gfswave016 | 1.0 m | 100 % |
| ID-BAL-BUK | ncep_gfswave016 | 1.2 m | 100 % |
| ID-BAL-E | ncep_gfswave016 | 0.9 m | 48 % |
| ID-BAL-W | ncep_gfswave016 | 1.2 m | 100 % |
| ID-JAV-E | ncep_gfswave016 | 1.1 m | 100 % |
| ID-JAV-W | ncep_gfswave016 | 1.2 m | 100 % |
| ID-KRU | ncep_gfswave016 | 1.3 m | 100 % |
| ID-LOM | ncep_gfswave016 | 1.4 m | 100 % |
| ID-MEN | ncep_gfswave016 | 0.9 m | 99 % |
| ID-NIA | ncep_gfswave016 | 1.0 m | 100 % |
| ID-ROT | ncep_gfswave016 | 0.8 m | 100 % |
| ID-SBW | ncep_gfswave016 | 1.0 m | 100 % |
| ID-SMB | ncep_gfswave016 | 1.2 m | 100 % |
| IE-NW | ncep_gfswave025 | 1.7 m | 96 % |
| IE-SE | ncep_gfswave016 | 1.7 m | 63 % |
| IE-SW | ecmwf_wam | 1.9 m | 95 % |
| IN-E | ncep_gfswave016 | 0.9 m | 100 % |
| IN-W | ncep_gfswave016 | 0.5 m | 78 % |
| IS-ALL | ncep_gfswave025 | 4.0 m | 42 % |
| IT-ALL | ncep_gfswave016 | 0.7 m | 62 % |
| IT-SAR | ncep_gfswave016 | 1.0 m | 96 % |
| JP-CHI | ncep_gfswave016 | 1.2 m | 39 % |
| JP-IBA | ncep_gfswave016 | 0.9 m | 81 % |
| JP-IZU | ncep_gfswave016 | 1.0 m | 20 % |
| JP-KYU | ncep_gfswave016 | 0.6 m | 84 % |
| JP-SHK | ncep_gfswave016 | 0.7 m | 68 % |
| JP-SHO | ncep_gfswave016 | 0.8 m | 87 % |
| KR-ALL | ncep_gfswave016 | 0.9 m | 45 % |
| LK-E | ncep_gfswave016 | 1.2 m | 27 % |
| LK-S | ncep_gfswave016 | 0.8 m | 100 % |
| LR-ALL | ncep_gfswave016 | 0.9 m | 100 % |
| MA-N | ncep_gfswave016 | 1.5 m | 100 % |
| MA-S | ncep_gfswave016 | 1.5 m | 100 % |
| MA-TAG | ncep_gfswave016 | 1.1 m | 100 % |
| MG-ALL | ncep_gfswave025 | 1.8 m | 30 % |
| MQ-ALL | ncep_gfswave016 | 1.4 m | 50 % |
| MU-ALL | ncep_gfswave025 | 1.0 m | 100 % |
| MV-CEN | ncep_gfswave016 | 0.9 m | 31 % |
| MV-NMA | ncep_gfswave016 | 0.9 m | 57 % |
| MV-SMA | ncep_gfswave016 | 0.8 m | 97 % |
| MV-SOU | ncep_gfswave016 | 0.8 m | 46 % |
| MX-BCN | ecmwf_wam | 1.8 m | 98 % |
| MX-BCS-N | ncep_gfswave016 | 1.0 m | 73 % |
| MX-BCS | ncep_gfswave016 | 0.6 m | 55 % |
| MX-CAR | ncep_gfswave016 | 0.7 m | 82 % |
| MX-NAY | ncep_gfswave016 | 0.7 m | 98 % |
| MX-OAX | ncep_gfswave016 | 1.0 m | 100 % |
| MX-PAC | ncep_gfswave016 | 1.1 m | 90 % |
| MZ-INH | ncep_gfswave025 | 1.5 m | 12 % |
| MZ-S | ncep_gfswave025 | 1.8 m | 33 % |
| NA-ERO | ncep_gfswave025 | 1.6 m | 10 % |
| NI-NW | ncep_gfswave016 | 0.8 m | 100 % |
| NI-RIV | ncep_gfswave016 | 1.0 m | 100 % |
| NL-ALL | ncep_gfswave025 | 0.7 m | 37 % |
| NO-N | ncep_gfswave025 | 2.1 m | 74 % |
| NO-S | ncep_gfswave025 | 2.4 m | 64 % |
| NZ-AKL | ncep_gfswave025 | 1.8 m | 100 % |
| NZ-BOP | ncep_gfswave025 | 0.7 m | 90 % |
| NZ-GIS | ncep_gfswave025 | 1.0 m | 69 % |
| NZ-KAI | ncep_gfswave025 | 0.9 m | 47 % |
| NZ-NTL | ncep_gfswave025 | 1.0 m | 98 % |
| NZ-OTA | ncep_gfswave025 | 1.1 m | 24 % |
| NZ-RAG | ncep_gfswave025 | 1.5 m | 100 % |
| NZ-TAR | ncep_gfswave025 | 1.6 m | 29 % |
| NZ-WC | ncep_gfswave025 | 1.8 m | 69 % |
| NZ-WEL | ncep_gfswave025 | 1.6 m | 42 % |
| PA-BDT | ncep_gfswave016 | 1.4 m | 100 % |
| PA-PAC | ncep_gfswave016 | 0.7 m | 100 % |
| PE-LIM | ncep_gfswave025 | 1.7 m | 100 % |
| PE-LLB | ncep_gfswave016 | 1.2 m | 100 % |
| PE-NOR | ncep_gfswave016 | 0.9 m | 76 % |
| PE-SUR | ncep_gfswave025 | 1.6 m | 100 % |
| PF-ISL | ncep_gfswave025 | 1.6 m | 63 % |
| PF-TAH | ncep_gfswave025 | 1.6 m | 61 % |
| PG-ALL | ncep_gfswave016 | 0.8 m | 28 % |
| PH-EAS | ncep_gfswave016 | 1.7 m | 100 % |
| PH-LUZ | ncep_gfswave016 | 1.0 m | 91 % |
| PH-SIA | ncep_gfswave016 | 1.7 m | 100 % |
| PR-N | ncep_gfswave016 | 1.2 m | 87 % |
| PR-NW | ncep_gfswave016 | 0.8 m | 70 % |
| PT-ALG | ncep_gfswave016 | 1.8 m | 100 % |
| PT-AZO | ncep_gfswave016 | 1.8 m | 44 % |
| PT-CEN | ncep_gfswave016 | 2.0 m | 100 % |
| PT-ERI | ncep_gfswave016 | 2.0 m | 100 % |
| PT-LIS | ncep_gfswave016 | 1.5 m | 97 % |
| PT-MAD | ncep_gfswave016 | 1.1 m | 64 % |
| PT-NOR | ncep_gfswave016 | 2.1 m | 100 % |
| PT-PEN | ncep_gfswave016 | 2.0 m | 100 % |
| RE-ALL | ncep_gfswave025 | 1.0 m | 75 % |
| SN-ALL | ncep_gfswave016 | 1.4 m | 87 % |
| SV-LIB | ncep_gfswave016 | 1.0 m | 100 % |
| SV-ORI | ncep_gfswave016 | 0.9 m | 100 % |
| TO-ALL | ncep_gfswave025 | 1.6 m | 18 % |
| TT-ALL | ncep_gfswave016 | 1.0 m | 100 % |
| TW-E | ncep_gfswave016 | 1.3 m | 62 % |
| TW-NE | ncep_gfswave016 | 1.3 m | 74 % |
| US-CA-CEN | ecmwf_wam | 2.2 m | 100 % |
| US-CA-LA | ecmwf_wam | 1.2 m | 100 % |
| US-CA-NOR | ecmwf_wam | 3.0 m | 88 % |
| US-CA-OC | ecmwf_wam | 1.3 m | 100 % |
| US-CA-SB | ecmwf_wam | 1.3 m | 21 % |
| US-CA-SC | ecmwf_wam | 2.0 m | 75 % |
| US-CA-SD | ncep_gfswave016 | 0.9 m | 92 % |
| US-CA-SF | ecmwf_wam | 2.5 m | 99 % |
| US-FL-PAN | ecmwf_wam | 0.7 m | 42 % |
| US-FL | ncep_gfswave016 | 0.8 m | 99 % |
| US-GULF | ecmwf_wam | 0.8 m | 66 % |
| US-HI-BIG | ecmwf_wam | 0.9 m | 66 % |
| US-HI-KAU | ecmwf_wam | 2.5 m | 59 % |
| US-HI-MAS | ecmwf_wam | 0.7 m | 11 % |
| US-HI-MAU | ecmwf_wam | 2.6 m | 54 % |
| US-HI-OAN | ncep_gfswave016 | 2.1 m | 91 % |
| US-HI-OAS | ecmwf_wam | 1.4 m | 20 % |
| US-MID | ncep_gfswave025 | 1.0 m | 78 % |
| US-NE | ecmwf_wam | 1.0 m | 71 % |
| US-NY-NJ | ecmwf_wam | 1.1 m | 76 % |
| US-PNW | ecmwf_wam | 2.9 m | 95 % |
| US-SC-GA | ncep_gfswave016 | 0.9 m | 86 % |
| US-SE | ncep_gfswave025 | 1.4 m | 76 % |
| UY-CAN | ncep_gfswave025 | 0.8 m | 77 % |
| UY-MAL | ncep_gfswave025 | 1.1 m | 88 % |
| UY-ROC | ncep_gfswave025 | 1.3 m | 78 % |
| VE-ALL | ncep_gfswave016 | 1.2 m | 100 % |
| VE-MAR | ncep_gfswave016 | 1.1 m | 100 % |
| VN-ALL | ncep_gfswave016 | 1.0 m | 100 % |
| VU-ALL | ncep_gfswave025 | 1.5 m | 9 % |
| WS-ALL | ncep_gfswave025 | 1.8 m | 53 % |
| ZA-EC-JB | ncep_gfswave025 | 2.3 m | 98 % |
| ZA-EC-PE | ncep_gfswave025 | 2.5 m | 8 % |
| ZA-EC-WLD | ncep_gfswave025 | 2.0 m | 14 % |
| ZA-KZN-DBN | ncep_gfswave025 | 1.9 m | 36 % |
| ZA-KZN-N | ncep_gfswave025 | 1.9 m | 40 % |
| ZA-KZN-S | ncep_gfswave025 | 2.1 m | 25 % |
| ZA-WC-CPT | ncep_gfswave025 | 2.0 m | 96 % |
| ZA-WC-GR | ncep_gfswave025 | 2.0 m | 100 % |
| ZA-WC-WCO | ncep_gfswave025 | 1.6 m | 10 % |
