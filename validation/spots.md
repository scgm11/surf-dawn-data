# Picos: controles por pico

Generado 2026-12-14 21:40 UTC por `tools/check_spots.py` (issue #7, §5.2, §5.4 y §5.8). 219 regiones, 2640 picos.

- **Orientación (§5.2):** olas de los últimos 14 días y los próximos 2 en el punto de olas de cada pico (el modelo de su zona). Se marca un pico al que las olas de al menos 0.3 m casi nunca le llegan a menos de 55° de hacia donde mira, o de su ventana de swell si la tiene (menos del 5 % de las horas) mientras a su zona sí (al menos 25 %).
- **Zona entera:** en una zona donde la mayoría tampoco las recibe de frente (menos del 25 %) los vecinos no dicen nada: ahí se marca el pico con mar (olas de al menos 0.3 m en el 25 % de las horas o más) que casi nunca las recibe de frente.
- **Temporada:** los marcados por la orientación se miran de nuevo con 92 días de olas; 94 dejaron de estarlo (en dos semanas no les tocaba su ventana de swell).
- **Vecinos (§5.4):** se marca un pico sin olas todo ese tiempo, o con más del doble de la altura media de su zona.
- **Celdas:** la celda de la que contesta la API a cada pico, abajo las que no son buenas.
- **Emblemáticos (§5.8, de la corrida anterior):** la posición contra fuentes públicas (el ítem más cercano con su nombre en Wikidata o GeoNames, hasta 6 km; si no, OpenStreetMap; si no, el ítem de otro nombre del que se tomó a mano la posición, en el `src` de la semilla): 324 bien (a menos de 1.5 km; 13 de ellos por la fuente de su semilla), 1 lejos, 14 lejos pero revisados a mano (el ítem es el pueblo, un hotel u otra ola: `checked` en la semilla), 53 sin fuente (revisar a mano; `validation/lookup.md` tiene lo que hay con su nombre alrededor), 0 sin respuesta.
- Open-Meteo: 48 pedidos, ~5339 llamadas de las 10.000 diarias gratuitas.

## Orientación probablemente del lado equivocado (1)

Mira a más de 135° de sus vecinos (a 30 km) y de las olas, y dada vuelta coincide con ellos: casi seguro se calculó del otro lado de una punta, una isla o una laguna. Se corrige con `facing=` en la semilla.

| Región | Pico | Mira a | Vecinos | Olas desde |
|---|---|---|---|---|
| PE-ICA | SAN GALLÁN | 84° | 243° | 234° |

## Zonas enteras que casi nunca reciben las olas de frente (3)

Zonas con 3 picos o más que, en 92 días, casi nunca recibieron las olas de frente aunque había mar, y a las que la comparación con los vecinos no ve porque están todos igual. O la orientación de toda la costa se calculó del lado equivocado, o son reefs y puntas a los que el swell entra dando la vuelta: ahí la orientación de la costa está bien para el viento y lo que falta es la ventana de swell del pico.

| Región | Marcados | Puntas y reefs | Miran a | Olas desde | Picos |
|---|---|---|---|---|---|
| CV-ALL | 6 de 8 | 5 | 177° | 350° | SANTA MARIA, PONTA DO SINÓ, PONTA LEME, MONTE LEÃO, ALIBABA, PALMEIRA |
| ZA-EC-PE | 3 de 19 | 2 | 21° | 191° | HOBIE BEACH, MILLERS, BAKED BEANS |
| ZA-WC-WCO | 3 de 6 | 1 | 317° | 232° | MELKBOS, PATERNOSTER, JACOBSBAAI |

## Celdas de olas para mirar (9)

La celda desde la que contesta la API cuando se le pregunta como las apps (sin `cell_selection`). Se marca el punto de olas que la API corre o que queda detrás de la playa (a más de 75° de hacia donde mira, o de su ventana de swell), el pico que la API corre a una celda detrás de la playa o a más de 35 km, y el que contesta desde su propia celda cuando esa queda detrás de la playa y tiene menos del 70 % de las olas de la de enfrente (una laguna, una bahía detrás de una isla de barrera o de una punta). A veces es con razón: su celda es tierra y la siguiente queda de costado. Se corrige con `wave=` en la semilla, después de mirar la celda; «Enfrente» es la celda que se propone (a menos de 75° y de 25 km, con olas, y desde la que contesta la API), con la altura media de las dos.

| Región | Pico | Punto de olas | Celda | Por qué | Enfrente |
|---|---|---|---|---|---|
| AU-NSW-MN | WOOLGOOLGA | — | -30.00, 153.25 (1.1 m) | la API lo contesta desde su celda, que queda detrás de la playa (a 85° de hacia donde mira, 13 km): 1.1 m de media contra 1.6 m en la de enfrente, a 31 km (ninguna a menos de 25 km) | — |
| AU-NSW-MN | CRESCENT HEAD | — | -31.25, 153.00 (1.1 m) | la API lo contesta desde su celda, que queda detrás de la playa (a 116° de hacia donde mira, 7 km): 1.1 m de media contra 1.7 m en la de enfrente, a 26 km (ninguna a menos de 25 km) | — |
| ES-AND | ROCHE | — | 36.33, -6.17 (0.6 m) | la API lo contesta desde su celda, que queda detrás de la playa (a 98° de hacia donde mira, 4 km): 0.6 m de media contra 0.8 m en la de enfrente | 36.1667;-6.1667 (0.8 m) |
| ES-AND | LA FONTANILLA | — | 36.33, -6.17 (0.6 m) | la API lo contesta desde su celda, que queda detrás de la playa (a 79° de hacia donde mira, 8 km): 0.6 m de media contra 0.8 m en la de enfrente | 36.1667;-6.1667 (0.8 m) |
| GB-NE | HARTLEPOOL | — | 54.75, -1.25 (0.7 m) | la API lo contesta desde su celda, que queda detrás de la playa (a 175° de hacia donde mira, 8 km): 0.7 m de media contra 1.0 m en la de enfrente, a 29 km (ninguna a menos de 25 km) | — |
| ID-SBW | SCAR REEF | — | -8.83, 116.67 (0.8 m) | la API lo contesta desde su celda, que queda detrás de la playa (a 84° de hacia donde mira, 10 km): 0.8 m de media contra 1.2 m en la de enfrente, a 36 km (ninguna a menos de 25 km) | — |
| US-CA-SC | 38TH AVE | — | 36.94, -122.02 (1.6 m) | la API lo contesta desde su celda, que queda detrás de la playa (a 104° de hacia donde mira, 5 km): 1.6 m de media contra 2.3 m en la de enfrente | 36.8717;-121.9737 (2.3 m) |
| US-CA-SC | SEWER PEAK | — | 36.94, -122.02 (1.6 m) | la API lo contesta desde su celda, que queda detrás de la playa (a 93° de hacia donde mira, 4 km): 1.6 m de media contra 2.3 m en la de enfrente | 36.8717;-121.9737 (2.3 m) |
| US-CA-SC | CAPITOLA | — | 36.94, -122.02 (1.6 m) | la API lo contesta desde su celda, que queda detrás de la playa (a 83° de hacia donde mira, 7 km): 1.6 m de media contra 2.3 m en la de enfrente | 36.8717;-121.9737 (2.3 m) |

## Picos marcados (153)

Muchos son puntas y arrecifes donde la ola entra dando la vuelta (la orientación de la playa está bien y el semáforo del swell es conservador ahí); se revisan a mano.

| Región | Pico | Emblemático | Mira a | Olas desde | Vecinos | Por qué |
|---|---|---|---|---|---|---|
| AU-QLD-GC | COOLANGATTA |  | 2° | 133° | 54° | las olas casi nunca le entran de frente (4 % de las horas; la zona 88 %) y en 92 días 4 % |
| AU-TAS | MARRAWAH |  | 344° | 227° | — | 3.1 m de media, más del doble de la zona (1.4 m); las olas casi nunca le entran de frente (0 % de las horas) y a su zona tampoco (20 %) y en 92 días 0 % |
| AU-TAS | GREEN POINT |  | 290° | 227° | — | 3.1 m de media, más del doble de la zona (1.4 m) |
| AU-VIC-SC | BREAMLEA |  | 154° | 223° | 146° | las olas casi nunca le entran de frente (0 % de las horas; la zona 86 %) y en 92 días 1 % |
| AU-VIC-SC | POINT IMPOSSIBLE |  | 127° | 223° | 151° | las olas casi nunca le entran de frente (0 % de las horas; la zona 86 %) y en 92 días 1 % |
| AU-VIC-SC | TORQUAY BACK BEACH |  | 133° | 216° | 154° | las olas casi nunca le entran de frente (0 % de las horas; la zona 86 %) y en 92 días 2 % |
| AU-VIC-SC | POINT ADDIS |  | 71° | 216° | 150° | las olas casi nunca le entran de frente (0 % de las horas; la zona 86 %) y en 92 días 1 % |
| AU-VIC-SC | URQUHART BLUFF |  | 130° | 216° | 142° | las olas casi nunca le entran de frente (0 % de las horas; la zona 86 %) y en 92 días 2 % |
| AU-VIC-W | WYE RIVER |  | 110° | 223° | — | las olas casi nunca le entran de frente (0 % de las horas; la zona 32 %) y en 92 días 1 % |
| AU-VIC-W | KENNETT RIVER |  | 82° | 219° | — | las olas casi nunca le entran de frente (0 % de las horas; la zona 32 %) y en 92 días 1 % |
| AU-VIC-W | PORT FAIRY EAST |  | 140° | 211° | 172° | las olas casi nunca le entran de frente (0 % de las horas; la zona 32 %) y en 92 días 0 % |
| AU-VIC-W | BRIDGEWATER BAY |  | 125° | 216° | — | las olas casi nunca le entran de frente (0 % de las horas; la zona 32 %) y en 92 días 0 % |
| AU-WA-MR | HUZZAWOUIE |  | 7° | 239° | 270° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 1 % |
| AU-WA-MR | SOUTH POINT |  | 331° | 239° | 271° | las olas casi nunca le entran de frente (2 % de las horas; la zona 100 %) y en 92 días 2 % |
| AU-WA-MR | INJIDUP POINT |  | 350° | 252° | 280° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 1 % |
| AU-WA-MR | SMITHS |  | 318° | 252° | 281° | las olas casi nunca le entran de frente (4 % de las horas; la zona 100 %) y en 92 días 3 % |
| BB-ALL | BRANDONS |  | 277° | 42° | — | las olas casi nunca le entran de frente (0 % de las horas) y a su zona tampoco (9 %) y en 92 días 0 % |
| BB-ALL | DRILL HALL |  | 180° | 85° | — | las olas casi nunca le entran de frente (0 % de las horas) y a su zona tampoco (9 %) y en 92 días 3 % |
| BR-NE-PE | CALHETAS |  | 19° | 112° | 86° | las olas casi nunca le entran de frente (0 % de las horas; la zona 88 %) y en 92 días 0 % |
| BR-NE-PE | GAIBU |  | 37° | 112° | 83° | las olas casi nunca le entran de frente (0 % de las horas; la zona 88 %) y en 92 días 3 % |
| BR-RJL | PRAIA GRANDE |  | 272° | 182° | 125° | las olas casi nunca le entran de frente (0 % de las horas; la zona 96 %) y en 92 días 1 % |
| BR-SC-NOR | ENSEADA |  | 357° | 108° | 100° | las olas casi nunca le entran de frente (0 % de las horas; la zona 92 %) y en 92 días 0 % |
| BR-SC-NOR | LAGOINHA |  | 316° | 96° | 79° | las olas casi nunca le entran de frente (0 % de las horas; la zona 92 %) y en 92 días 0 % |
| CA-BC-VI | WYA POINT |  | 90° | 255° | 216° | las olas casi nunca le entran de frente (0 % de las horas; la zona 80 %) y en 92 días 0 % |
| CL-CEN | PAPUDO |  | 19° | 257° | 278° | las olas casi nunca le entran de frente (0 % de las horas; la zona 65 %) y en 92 días 0 % |
| CL-NOR | LA ISLA |  | 309° | 220° | 273° | las olas casi nunca le entran de frente (4 % de las horas; la zona 100 %) y en 92 días 1 % |
| CO-CAR | PUERTO COLOMBIA | sí | 305° | 46° | 328° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 3 % |
| CO-CAR | PRADOMAR |  | 292° | 23° | 334° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 4 % |
| CR-CAR | SALSA BRAVA | sí | 344° | 59° | 16° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 4 % |
| CR-OSA | MATAPALO |  | 131° | 216° | 271° | las olas casi nunca le entran de frente (0 % de las horas; la zona 90 %) y en 92 días 0 % |
| CV-ALL | SANTA MARIA |  | 183° | 10° | 189° | las olas casi nunca le entran de frente (0 % de las horas) y a su zona tampoco (2 %) y en 92 días 0 % |
| CV-ALL | PONTA DO SINÓ |  | 162° | 340° | 194° | las olas casi nunca le entran de frente (0 % de las horas) y a su zona tampoco (2 %) y en 92 días 0 % |
| CV-ALL | PONTA LEME |  | 136° | 10° | 198° | las olas casi nunca le entran de frente (4 % de las horas) y a su zona tampoco (2 %) y en 92 días 3 % |
| CV-ALL | MONTE LEÃO |  | 178° | 340° | 190° | las olas casi nunca le entran de frente (0 % de las horas) y a su zona tampoco (2 %) y en 92 días 0 % |
| CV-ALL | ALIBABA |  | 247° | 340° | 177° | las olas casi nunca le entran de frente (3 % de las horas) y a su zona tampoco (2 %) y en 92 días 1 % |
| CV-ALL | PALMEIRA |  | 167° | 342° | 193° | las olas casi nunca le entran de frente (0 % de las horas) y a su zona tampoco (2 %) y en 92 días 0 % |
| ES-AND | LOS CAÑOS |  | 172° | 257° | 232° | las olas casi nunca le entran de frente (0 % de las horas; la zona 98 %) y en 92 días 2 % |
| ES-AND | BOLONIA |  | 191° | 63° | 221° | las olas casi nunca le entran de frente (0 % de las horas; la zona 98 %) y en 92 días 1 % |
| ES-CAN | OYAMBRE |  | 32° | 311° | 349° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 4 % |
| ES-CAN | LA CONCHA |  | 36° | 320° | 337° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 4 % |
| ES-CN-E | FLAG BEACH |  | 72° | 319° | 292° | las olas casi nunca le entran de frente (2 % de las horas; la zona 98 %) y en 92 días 0 % |
| ES-CN-W | MELENARA |  | 130° | 6° | 331° | las olas casi nunca le entran de frente (1 % de las horas; la zona 76 %) y en 92 días 0 % |
| ES-CN-W | SARDINA |  | 249° | 341° | 328° | las olas casi nunca le entran de frente (2 % de las horas; la zona 76 %) y en 92 días 2 % |
| ES-PV | HONDARRIBIA |  | 15° | 301° | 328° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 3 % |
| ES-PV | MUNDAKA | sí | 64° | 320° | 332° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 1 % |
| FJ-MAM | RESTAURANTS | sí | 354° | 232° | 252° | las olas casi nunca le entran de frente (0 % de las horas; la zona 57 %) y en 92 días 0 % |
| FJ-MAM | WILKES PASSAGE |  | 297° | 212° | 256° | las olas casi nunca le entran de frente (0 % de las horas; la zona 57 %) y en 92 días 1 % |
| FR-VEN | LA TRANCHE |  | 151° | 263° | 242° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 0 % |
| GB-CON | TOWAN |  | 10° | 279° | 307° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 4 % |
| GB-CON | TREVAUNANCE COVE |  | 355° | 279° | 304° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 4 % |
| GB-NIR | BALLYCASTLE |  | 32° | 290° | 332° | las olas casi nunca le entran de frente (0 % de las horas; la zona 65 %) y en 92 días 4 % |
| GB-SCO | SANDSIDE BAY |  | 91° | 299° | 342° | las olas casi nunca le entran de frente (0 % de las horas; la zona 42 %) y en 92 días 4 % |
| GB-WAL | BROAD HAVEN SOUTH |  | 149° | 247° | 250° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 5 % |
| GH-ALL | DIXCOVE |  | 107° | 189° | — | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 0 % |
| GP-ALL | TARARE |  | 300° | 70° | — | las olas casi nunca le entran de frente (0 % de las horas) y a su zona tampoco (0 %) y en 92 días 2 % |
| GP-ALL | PORT LOUIS |  | 270° | 67° | — | las olas casi nunca le entran de frente (0 % de las horas) y a su zona tampoco (0 %) y en 92 días 0 % |
| ID-BAL-BUK | DREAMLAND |  | 286° | 210° | 322° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 0 % |
| ID-BAL-E | SABA |  | 116° | 201° | — | las olas casi nunca le entran de frente (0 % de las horas; la zona 31 %) y en 92 días 0 % |
| ID-BAL-E | LEBIH |  | 139° | 201° | — | las olas casi nunca le entran de frente (3 % de las horas; la zona 31 %) y en 92 días 4 % |
| ID-BAL-E | PADANG GALAK |  | 132° | 201° | — | las olas casi nunca le entran de frente (0 % de las horas; la zona 31 %) y en 92 días 0 % |
| ID-BAL-E | SERANGAN |  | 145° | 214° | — | las olas casi nunca le entran de frente (0 % de las horas; la zona 31 %) y en 92 días 0 % |
| ID-JAV-E | 20-20 |  | 293° | 210° | 249° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 0 % |
| ID-JAV-W | OMBAK TUJUH |  | 327° | 218° | — | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 0 % |
| ID-JAV-W | MADASARI |  | 119° | 200° | 230° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 0 % |
| ID-LOM | KUTA LOMBOK |  | 140° | 215° | 227° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 0 % |
| ID-ROT | T-LAND | sí | 290° | 227° | 246° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 0 % |
| IE-NW | AUGHRIS BEACH |  | 25° | 284° | 318° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 2 % |
| IT-ALL | MONDELLO |  | 54° | 324° | — | 0.7 m de media, más del doble de la zona (0.3 m) |
| LR-ALL | COTTON TREE |  | 307° | 206° | 290° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 0 % |
| MA-N | DAR BOUAZZA |  | 61° | 316° | — | las olas casi nunca le entran de frente (1 % de las horas; la zona 99 %) y en 92 días 1 % |
| MA-S | TIFNIT |  | 230° | 300° | — | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 2 % |
| MA-TAG | IMSOUANE | sí | 193° | 298° | 209° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 0 % |
| MV-CEN | MULI INSIDE |  | 345° | 119° | — | las olas casi nunca le entran de frente (2 % de las horas; la zona 31 %) y en 92 días 0 % |
| MX-NAY | EL ANCLOTE | sí | 149° | 241° | — | las olas casi nunca le entran de frente (0 % de las horas; la zona 95 %) y en 92 días 0 % |
| MX-OAX | LA PUNTA | sí | 301° | 212° | 210° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 4 % |
| MX-OAX | MAZUNTE |  | 123° | 212° | 187° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 0 % |
| MX-PAC | BARRA DE POTOSI |  | 329° | 216° | — | las olas casi nunca le entran de frente (1 % de las horas; la zona 84 %) y en 92 días 1 % |
| MZ-INH | TOFO |  | 15° | 169° | 53° | las olas casi nunca le entran de frente (4 % de las horas) y a su zona tampoco (9 %) y en 92 días 3 % |
| NA-ERO | SKELETON BAY | sí | 321° | 219° | — | las olas casi nunca le entran de frente (0 % de las horas) y a su zona tampoco (0 %) y en 92 días 0 % |
| NA-ERO | THE MOLE |  | 295° | 220° | — | las olas casi nunca le entran de frente (0 % de las horas) y a su zona tampoco (0 %) y en 92 días 0 % |
| NZ-NTL | SHIPWRECK BAY | sí | 225° | 226° | 19° | 2.5 m de media, más del doble de la zona (0.9 m) |
| NZ-NTL | SUPER TUBES | sí | 225° | 226° | 27° | 2.5 m de media, más del doble de la zona (0.9 m) |
| NZ-NTL | MUKIES 2 | sí | 225° | 226° | 20° | 2.5 m de media, más del doble de la zona (0.9 m) |
| NZ-NTL | MUKIES 1 | sí | 225° | 226° | 23° | 2.5 m de media, más del doble de la zona (0.9 m) |
| NZ-NTL | PEAKS | sí | 225° | 226° | 25° | 2.5 m de media, más del doble de la zona (0.9 m) |
| NZ-NTL | BAYLYS BEACH |  | 232° | 228° | — | 2.6 m de media, más del doble de la zona (0.9 m) |
| NZ-OTA | PORPOISE BAY |  | 103° | 219° | — | las olas casi nunca le entran de frente (0 % de las horas) y a su zona tampoco (21 %) y en 92 días 4 % |
| NZ-OTA | COLAC BAY |  | 159° | 260° | — | las olas casi nunca le entran de frente (0 % de las horas) y a su zona tampoco (21 %) y en 92 días 0 % |
| PE-ICA | SAN GALLÁN |  | 84° | 234° | 243° | las olas casi nunca le entran de frente (0 % de las horas; la zona 85 %) y en 92 días 0 % |
| PE-ICA | CALETA POINT |  | 109° | 233° | 252° | las olas casi nunca le entran de frente (0 % de las horas; la zona 85 %) y en 92 días 0 % |
| PE-ICA | PUERTO CABALLAS |  | 321° | 228° | — | las olas casi nunca le entran de frente (4 % de las horas; la zona 85 %) y en 92 días 1 % |
| PE-LIM | PUERTO VIEJO |  | 0° | 220° | 237° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 0 % |
| PE-LIM | ENSENADA |  | 319° | 223° | 243° | las olas casi nunca le entran de frente (3 % de las horas; la zona 100 %) y en 92 días 0 % |
| PE-LIM | LA PLAYITA |  | 325° | 232° | 256° | las olas casi nunca le entran de frente (3 % de las horas; la zona 100 %) y en 92 días 0 % |
| PE-LIN | BERMEJO |  | 333° | 229° | 264° | las olas casi nunca le entran de frente (0 % de las horas; la zona 86 %) y en 92 días 0 % |
| PE-LIN | BARRANCA |  | 303° | 228° | 269° | las olas casi nunca le entran de frente (4 % de las horas; la zona 86 %) y en 92 días 1 % |
| PE-LIN | CENTINELA |  | 315° | 235° | 341° | las olas casi nunca le entran de frente (2 % de las horas; la zona 86 %) y en 92 días 0 % |
| PE-LIN | CARQUÍN |  | 330° | 232° | 336° | las olas casi nunca le entran de frente (0 % de las horas; la zona 86 %) y en 92 días 0 % |
| PE-LIN | EL PARAÍSO |  | 17° | 232° | 337° | las olas casi nunca le entran de frente (0 % de las horas; la zona 86 %) y en 92 días 0 % |
| PE-LIN | SALINAS |  | 8° | 229° | 340° | las olas casi nunca le entran de frente (0 % de las horas; la zona 86 %) y en 92 días 0 % |
| PE-LLB | LA FAROLA |  | 300° | 217° | 246° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 0 % |
| PE-LLB | PUÉMAPE |  | 298° | 220° | 324° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 0 % |
| PE-LLB | PUERTO MORÍN |  | 12° | 225° | — | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 0 % |
| PE-NOR | LOS ÓRGANOS |  | 12° | 288° | 327° | las olas casi nunca le entran de frente (0 % de las horas; la zona 93 %) y en 92 días 0 % |
| PE-NOR | EL ÑURO |  | 354° | 288° | 323° | las olas casi nunca le entran de frente (4 % de las horas; la zona 93 %) y en 92 días 3 % |
| PE-NOR | LA CURVA |  | 5° | 268° | 302° | las olas casi nunca le entran de frente (0 % de las horas; la zona 93 %) y en 92 días 0 % |
| PE-NOR | YACILA |  | 343° | 265° | 277° | las olas casi nunca le entran de frente (0 % de las horas; la zona 93 %) y en 92 días 0 % |
| PH-SIA | ROCK ISLAND |  | 180° | 67° | 42° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 0 % |
| PR-NW | GAS CHAMBERS |  | 234° | 34° | 285° | las olas casi nunca le entran de frente (0 % de las horas; la zona 37 %) y en 92 días 0 % |
| PR-NW | CRASH BOAT |  | 239° | 34° | 285° | las olas casi nunca le entran de frente (0 % de las horas; la zona 37 %) y en 92 días 0 % |
| PR-NW | CÓRCEGA |  | 246° | 18° | 284° | las olas casi nunca le entran de frente (0 % de las horas; la zona 37 %) y en 92 días 0 % |
| PT-ALG | ZAVIAL |  | 173° | 282° | 280° | las olas casi nunca le entran de frente (5 % de las horas; la zona 100 %) y en 92 días 3 % |
| PT-AZO | ALMOXARIFE |  | 68° | 282° | — | las olas casi nunca le entran de frente (0 % de las horas; la zona 58 %) y en 92 días 0 % |
| PT-MAD | RIBEIRA DA JANELA |  | 80° | 311° | 205° | las olas casi nunca le entran de frente (0 % de las horas; la zona 65 %) y en 92 días 3 % |
| RE-ALL | BOUCAN CANOT |  | 311° | 210° | 279° | las olas casi nunca le entran de frente (0 % de las horas; la zona 62 %) y en 92 días 0 % |
| RE-ALL | SAINT-LEU |  | 282° | 211° | 276° | las olas casi nunca le entran de frente (0 % de las horas; la zona 62 %) y en 92 días 0 % |
| RE-ALL | BARACHOIS |  | 325° | 148° | 307° | las olas casi nunca le entran de frente (0 % de las horas; la zona 62 %) y en 92 días 0 % |
| RE-ALL | AIGRETTES |  | 303° | 210° | 280° | las olas casi nunca le entran de frente (0 % de las horas; la zona 62 %) y en 92 días 0 % |
| SN-ALL | NGOR LEFT |  | 68° | 310° | 283° | las olas casi nunca le entran de frente (4 % de las horas; la zona 80 %) y en 92 días 1 % |
| TW-E | DULAN |  | 164° | 88° | 138° | las olas casi nunca le entran de frente (1 % de las horas; la zona 64 %) y en 92 días 3 % |
| US-CA-CEN | PIRATE'S COVE |  | 175° | 289° | 254° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 0 % |
| US-CA-CEN | AVILA BEACH |  | 193° | 289° | 254° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 3 % |
| US-CA-CEN | CAYUCOS PIER |  | 191° | 288° | 276° | las olas casi nunca le entran de frente (0 % de las horas; la zona 100 %) y en 92 días 3 % |
| US-CA-LA | HAGGERTY'S |  | 337° | 266° | 237° | las olas casi nunca le entran de frente (4 % de las horas; la zona 85 %) y en 92 días 1 % |
| US-CA-LA | CABRILLO BEACH |  | 126° | 257° | 262° | las olas casi nunca le entran de frente (0 % de las horas; la zona 85 %) y en 92 días 0 % |
| US-CA-NOR | DORAN BEACH |  | 200° | 290° | 259° | las olas casi nunca le entran de frente (3 % de las horas; la zona 99 %) y en 92 días 4 % |
| US-CA-SB | REFUGIO |  | 160° | 269° | 184° | las olas casi nunca le entran de frente (1 % de las horas) y a su zona tampoco (8 %) y en 92 días 3 % |
| US-CA-SC | FOUR MILE |  | 185° | 289° | 192° | las olas casi nunca le entran de frente (1 % de las horas; la zona 50 %) y en 92 días 2 % |
| US-CA-SC | NATURAL BRIDGES |  | 175° | 280° | 197° | las olas casi nunca le entran de frente (1 % de las horas; la zona 50 %) y en 92 días 3 % |
| US-CA-SC | MITCHELL'S COVE |  | 161° | 280° | 198° | las olas casi nunca le entran de frente (0 % de las horas; la zona 50 %) y en 92 días 0 % |
| US-CA-SC | 38TH AVE |  | 144° | 280° | 196° | las olas casi nunca le entran de frente (0 % de las horas; la zona 50 %) y en 92 días 0 % |
| US-CA-SC | SEWER PEAK |  | 158° | 280° | 195° | las olas casi nunca le entran de frente (0 % de las horas; la zona 50 %) y en 92 días 0 % |
| US-CA-SC | CAPITOLA |  | 157° | 280° | 195° | las olas casi nunca le entran de frente (0 % de las horas; la zona 50 %) y en 92 días 0 % |
| US-HI-BIG | HONOLI'I | sí | 88° | 66° | — | 2.7 m de media, más del doble de la zona (0.9 m) |
| US-HI-BIG | RICHARDSONS |  | 35° | 66° | — | 2.8 m de media, más del doble de la zona (0.9 m) |
| US-HI-BIG | POHOIKI |  | 162° | 81° | — | 2.6 m de media, más del doble de la zona (0.9 m) |
| US-HI-BIG | LAUPAHOEHOE |  | 58° | 56° | — | 2.6 m de media, más del doble de la zona (0.9 m) |
| US-HI-BIG | WAIPIO |  | 15° | 55° | — | 2.5 m de media, más del doble de la zona (0.9 m) |
| US-HI-BIG | POLOLU |  | 57° | 63° | 319° | 2.7 m de media, más del doble de la zona (0.9 m) |
| US-HI-KAU | KALIHIWAI |  | 284° | 15° | 12° | las olas casi nunca le entran de frente (1 % de las horas; la zona 53 %) y en 92 días 4 % |
| US-HI-MAS | MALA WHARF |  | 272° | 37° | 229° | las olas casi nunca le entran de frente (0 % de las horas) y a su zona tampoco (2 %) y en 92 días 1 % |
| VN-ALL | LONG HAI |  | 169° | 102° | — | las olas casi nunca le entran de frente (1 % de las horas; la zona 100 %) y en 92 días 5 % |
| VU-ALL | LENAKEL |  | 266° | 188° | — | las olas casi nunca le entran de frente (0 % de las horas) y a su zona tampoco (0 %) y en 92 días 2 % |
| ZA-EC-PE | HOBIE BEACH |  | 24° | 191° | — | las olas casi nunca le entran de frente (0 % de las horas) y a su zona tampoco (10 %) y en 92 días 0 % |
| ZA-EC-PE | MILLERS |  | 15° | 191° | — | las olas casi nunca le entran de frente (0 % de las horas) y a su zona tampoco (10 %) y en 92 días 0 % |
| ZA-EC-PE | BAKED BEANS |  | 24° | 191° | — | las olas casi nunca le entran de frente (0 % de las horas) y a su zona tampoco (10 %) y en 92 días 0 % |
| ZA-WC-CPT | LLANDUDNO | sí | 311° | 230° | 248° | las olas casi nunca le entran de frente (0 % de las horas; la zona 99 %) y en 92 días 0 % |
| ZA-WC-CPT | LONG BEACH | sí | 344° | 229° | 248° | las olas casi nunca le entran de frente (0 % de las horas; la zona 99 %) y en 92 días 0 % |
| ZA-WC-CPT | FISH HOEK |  | 122° | 219° | 260° | las olas casi nunca le entran de frente (1 % de las horas; la zona 99 %) y en 92 días 4 % |
| ZA-WC-GR | SANTOS |  | 50° | 200° | 142° | las olas casi nunca le entran de frente (0 % de las horas; la zona 90 %) y en 92 días 0 % |
| ZA-WC-WCO | MELKBOS |  | 310° | 233° | — | las olas casi nunca le entran de frente (0 % de las horas) y a su zona tampoco (18 %) y en 92 días 0 % |
| ZA-WC-WCO | PATERNOSTER |  | 322° | 232° | — | las olas casi nunca le entran de frente (0 % de las horas) y a su zona tampoco (18 %) y en 92 días 1 % |
| ZA-WC-WCO | JACOBSBAAI |  | 318° | 232° | — | las olas casi nunca le entran de frente (0 % de las horas) y a su zona tampoco (18 %) y en 92 días 1 % |

## Emblemáticos lejos de su ítem en Wikidata, GeoNames u OpenStreetMap

| Región | Pico | Distancia | Ítem |
|---|---|---|---|
| BR-NE-RN | PRAIA DO AMOR | 1.9 km | [Q10352940](https://www.wikidata.org/wiki/Q10352940) Praia do Amor (-6.23436, -35.05769) |

## Emblemáticos sin fuente en Wikidata, GeoNames ni OpenStreetMap (revisar a mano)

AU-NSW-SYD/OURS, AU-VIC-SC/WINKIPOP, AU-WA-MR/MAIN BREAK, AU-WA-MR/NORTH POINT, BR-BA/TIRIRICA, CL-NOR/EL GRINGO, CR-GUA/WITCH'S ROCK, CR-OSA/PAVONES, ES-CN-E/EL QUEMAO, ES-CN-W/EL FRONTON, ES-CN-W/LA IZQUIERDA, FJ-MAM/CLOUDBREAK, FJ-MAM/RESTAURANTS, FJ-MAM/SWIMMING POOLS, ID-BAL-E/SHIPWRECKS, ID-JAV-E/MONEY TREES, ID-MEN/MACARONIS, ID-MEN/KANDUI LEFT, ID-MEN/RIFLES, ID-ROT/T-LAND, ID-SBW/SUPERSUCK, IE-NW/EASKEY, IE-SW/AILEEN'S, LK-E/WHISKEY POINT, MA-N/SAFI LE JARDIN, MV-NMA/PASTA POINT, MV-NMA/SULTANS, MV-NMA/HONKY'S, MV-NMA/COKES, MV-NMA/CHICKENS, MV-NMA/JAILBREAKS, MV-SOU/TIGER STRIPES, MV-SOU/BEACONS, MX-BCS/ZIPPERS, NA-ERO/SKELETON BAY, NZ-GIS/CENTRES, NZ-GIS/WHALES, NZ-GIS/THE ISLAND, NZ-KAI/MEATWORKS, NZ-NTL/SUPER TUBES, NZ-NTL/MUKIES 2, NZ-NTL/MUKIES 1, NZ-NTL/PEAKS, NZ-RAG/INDICATORS, PH-SIA/JACKING HORSE, SV-ORI/LAS FLORES, US-HI-BIG/BANYANS, US-HI-KAU/PK'S, US-HI-OAN/BACKDOOR, US-NE/RUGGLES, ZA-EC-JB/BRUCE'S BEAUTIES, ZA-WC-CPT/DUNGEONS, ZA-WC-CPT/SUNSET REEF

## Zonas

| Región | Modelo | Altura media (mediana) | Olas de frente (mediana) |
|---|---|---|---|
| AR-BAN | ncep_gfswave025 | 1.2 m | 91 % |
| AR-MDP | ncep_gfswave025 | 1.3 m | 81 % |
| AR-SUR | ncep_gfswave025 | 0.8 m | 88 % |
| AU-NSW-MN | ncep_gfswave025 | 1.4 m | 46 % |
| AU-NSW-NC | ncep_gfswave025 | 1.4 m | 81 % |
| AU-NSW-NR | ncep_gfswave025 | 1.5 m | 48 % |
| AU-NSW-SC | ncep_gfswave025 | 1.6 m | 33 % |
| AU-NSW-SYD | ncep_gfswave025 | 1.6 m | 30 % |
| AU-QLD-GC | ncep_gfswave025 | 1.0 m | 88 % |
| AU-QLD-SC | ncep_gfswave025 | 1.1 m | 91 % |
| AU-SA-ADL | ecmwf_wam | 0.5 m | 75 % |
| AU-SA-EYR | ncep_gfswave025 | 1.2 m | 98 % |
| AU-SA | ecmwf_wam | 1.5 m | 100 % |
| AU-TAS | ncep_gfswave025 | 1.4 m | 20 % |
| AU-VIC-PI | ncep_gfswave025 | 1.5 m | 100 % |
| AU-VIC-SC | ncep_gfswave025 | 1.6 m | 86 % |
| AU-VIC-W | ncep_gfswave025 | 2.5 m | 32 % |
| AU-WA-GAS | ncep_gfswave025 | 1.2 m | 100 % |
| AU-WA-MR | ncep_gfswave025 | 1.9 m | 100 % |
| AU-WA-NW | ncep_gfswave025 | 1.5 m | 100 % |
| AU-WA-PER | ncep_gfswave025 | 1.5 m | 100 % |
| BB-ALL | ncep_gfswave016 | 1.6 m | 9 % |
| BR-BA | ncep_gfswave025 | 0.9 m | 99 % |
| BR-ES | ncep_gfswave025 | 1.1 m | 93 % |
| BR-NE-CE | ncep_gfswave016 | 1.1 m | 79 % |
| BR-NE-PE | ncep_gfswave016 | 1.0 m | 88 % |
| BR-NE-RN | ncep_gfswave016 | 1.2 m | 95 % |
| BR-NOR | ncep_gfswave016 | 1.4 m | 42 % |
| BR-RJ | ncep_gfswave025 | 1.0 m | 100 % |
| BR-RJL | ncep_gfswave025 | 1.3 m | 96 % |
| BR-RS-SUL | ncep_gfswave025 | 1.3 m | 88 % |
| BR-RS | ncep_gfswave025 | 1.6 m | 80 % |
| BR-SC-FLN | ncep_gfswave025 | 1.6 m | 58 % |
| BR-SC-NOR | ncep_gfswave025 | 1.0 m | 92 % |
| BR-SC-SUL | ncep_gfswave025 | 1.6 m | 71 % |
| BR-SP | ncep_gfswave025 | 0.9 m | 96 % |
| BS-ALL | ncep_gfswave016 | 1.4 m | 68 % |
| CA-BC-VI | ecmwf_wam | 2.6 m | 80 % |
| CA-NS | ncep_gfswave016 | 1.3 m | 94 % |
| CL-CEN | ncep_gfswave025 | 1.6 m | 65 % |
| CL-MAU | ncep_gfswave025 | 1.4 m | 62 % |
| CL-NOR | ncep_gfswave025 | 1.3 m | 100 % |
| CL-PIC | ncep_gfswave025 | 1.7 m | 83 % |
| CL-SUR | ncep_gfswave025 | 1.6 m | 94 % |
| CN-HAI | ncep_gfswave016 | 1.1 m | 16 % |
| CO-CAR | ncep_gfswave016 | 1.7 m | 100 % |
| CO-PAC | ncep_gfswave016 | 0.5 m | 100 % |
| CR-CAR | ncep_gfswave016 | 1.7 m | 100 % |
| CR-GUA | ncep_gfswave016 | 0.9 m | 100 % |
| CR-NIC | ncep_gfswave016 | 0.8 m | 100 % |
| CR-OSA | ncep_gfswave016 | 1.0 m | 90 % |
| CR-PAC | ncep_gfswave016 | 0.8 m | 100 % |
| CV-ALL | ncep_gfswave016 | 1.3 m | 2 % |
| DE-ALL | ncep_gfswave025 | 1.3 m | 95 % |
| DK-ALL | ncep_gfswave025 | 1.5 m | 22 % |
| DO-ALL | ncep_gfswave016 | 1.4 m | 50 % |
| EC-COS | ncep_gfswave016 | 0.7 m | 100 % |
| EC-GAL | ncep_gfswave016 | 1.0 m | 90 % |
| ES-AND | ncep_gfswave016 | 0.6 m | 98 % |
| ES-AST | ncep_gfswave016 | 1.1 m | 100 % |
| ES-CAN | ncep_gfswave016 | 1.1 m | 100 % |
| ES-CN-E | ncep_gfswave016 | 1.2 m | 98 % |
| ES-CN-W | ncep_gfswave016 | 1.0 m | 76 % |
| ES-GAL | ncep_gfswave016 | 1.4 m | 100 % |
| ES-PV | ncep_gfswave016 | 0.9 m | 100 % |
| FJ-MAM | ncep_gfswave025 | 1.4 m | 57 % |
| FJ-SOU | ncep_gfswave025 | 1.4 m | 99 % |
| FR-BRE | ncep_gfswave016 | 1.4 m | 100 % |
| FR-GIR | ncep_gfswave016 | 1.3 m | 100 % |
| FR-HOS | ncep_gfswave016 | 1.2 m | 100 % |
| FR-PBA | ncep_gfswave016 | 1.2 m | 100 % |
| FR-VEN | ncep_gfswave016 | 1.0 m | 100 % |
| GB-CON | ncep_gfswave016 | 1.7 m | 100 % |
| GB-DEV | ncep_gfswave016 | 1.4 m | 95 % |
| GB-NE | ncep_gfswave025 | 0.8 m | 51 % |
| GB-NIR | ecmwf_wam | 1.0 m | 65 % |
| GB-SCO | ncep_gfswave025 | 1.8 m | 42 % |
| GB-SOU | ncep_gfswave016 | 1.1 m | 93 % |
| GB-WAL | ncep_gfswave025 | 1.4 m | 100 % |
| GH-ALL | ncep_gfswave016 | 0.9 m | 100 % |
| GP-ALL | ncep_gfswave016 | 1.6 m | 0 % |
| GT-PAC | ncep_gfswave016 | 0.9 m | 100 % |
| ID-BAL-BUK | ncep_gfswave016 | 1.1 m | 100 % |
| ID-BAL-E | ncep_gfswave016 | 0.7 m | 31 % |
| ID-BAL-W | ncep_gfswave016 | 1.1 m | 100 % |
| ID-JAV-E | ncep_gfswave016 | 0.9 m | 100 % |
| ID-JAV-W | ncep_gfswave016 | 1.0 m | 100 % |
| ID-KRU | ncep_gfswave016 | 1.2 m | 100 % |
| ID-LOM | ncep_gfswave016 | 1.1 m | 100 % |
| ID-MEN | ncep_gfswave016 | 1.0 m | 95 % |
| ID-NIA | ncep_gfswave016 | 1.1 m | 100 % |
| ID-ROT | ncep_gfswave016 | 0.8 m | 100 % |
| ID-SBW | ncep_gfswave016 | 0.8 m | 100 % |
| ID-SMB | ncep_gfswave016 | 1.0 m | 100 % |
| IE-NW | ncep_gfswave025 | 1.8 m | 100 % |
| IE-SE | ncep_gfswave016 | 1.5 m | 40 % |
| IE-SW | ecmwf_wam | 1.7 m | 100 % |
| IN-E | ncep_gfswave016 | 0.9 m | 100 % |
| IN-W | ncep_gfswave016 | 0.6 m | 90 % |
| IS-ALL | ncep_gfswave025 | 3.3 m | 43 % |
| IT-ALL | ncep_gfswave016 | 0.3 m | 78 % |
| IT-SAR | ncep_gfswave016 | 1.0 m | 95 % |
| JP-CHI | ncep_gfswave016 | 1.5 m | 71 % |
| JP-IBA | ncep_gfswave016 | 1.4 m | 92 % |
| JP-IZU | ncep_gfswave016 | 1.0 m | 42 % |
| JP-KYU | ncep_gfswave016 | 0.8 m | 82 % |
| JP-SHK | ncep_gfswave016 | 0.9 m | 71 % |
| JP-SHO | ncep_gfswave016 | 0.8 m | 51 % |
| KR-ALL | ncep_gfswave016 | 1.4 m | 43 % |
| LK-E | ncep_gfswave016 | 1.4 m | 34 % |
| LK-S | ncep_gfswave016 | 1.1 m | 100 % |
| LR-ALL | ncep_gfswave016 | 0.9 m | 100 % |
| MA-N | ncep_gfswave016 | 1.1 m | 99 % |
| MA-S | ncep_gfswave016 | 1.0 m | 100 % |
| MA-TAG | ncep_gfswave016 | 0.8 m | 100 % |
| MG-ALL | ncep_gfswave025 | 1.8 m | 44 % |
| MQ-ALL | ncep_gfswave016 | 1.6 m | 55 % |
| MU-ALL | ncep_gfswave025 | 1.3 m | 100 % |
| MV-CEN | ncep_gfswave016 | 1.4 m | 31 % |
| MV-NMA | ncep_gfswave016 | 1.3 m | 55 % |
| MV-SMA | ncep_gfswave016 | 1.2 m | 71 % |
| MV-SOU | ncep_gfswave016 | 1.1 m | 60 % |
| MX-BCN | ecmwf_wam | 1.8 m | 98 % |
| MX-BCS-N | ncep_gfswave016 | 1.0 m | 68 % |
| MX-BCS | ncep_gfswave016 | 0.6 m | 42 % |
| MX-CAR | ncep_gfswave016 | 1.0 m | 90 % |
| MX-NAY | ncep_gfswave016 | 0.7 m | 95 % |
| MX-OAX | ncep_gfswave016 | 0.9 m | 100 % |
| MX-PAC | ncep_gfswave016 | 1.0 m | 84 % |
| MZ-INH | ncep_gfswave025 | 1.7 m | 9 % |
| MZ-S | ncep_gfswave025 | 1.7 m | 26 % |
| NA-ERO | ncep_gfswave025 | 1.8 m | 0 % |
| NI-NW | ncep_gfswave016 | 0.8 m | 100 % |
| NI-RIV | ncep_gfswave016 | 1.0 m | 83 % |
| NL-ALL | ncep_gfswave025 | 1.1 m | 69 % |
| NO-N | ncep_gfswave025 | 2.2 m | 70 % |
| NO-S | ncep_gfswave025 | 2.9 m | 77 % |
| NZ-AKL | ncep_gfswave025 | 2.5 m | 100 % |
| NZ-BOP | ncep_gfswave025 | 0.8 m | 79 % |
| NZ-GIS | ncep_gfswave025 | 0.9 m | 71 % |
| NZ-KAI | ncep_gfswave025 | 0.9 m | 42 % |
| NZ-NTL | ncep_gfswave025 | 0.9 m | 96 % |
| NZ-OTA | ncep_gfswave025 | 1.4 m | 21 % |
| NZ-RAG | ncep_gfswave025 | 2.1 m | 100 % |
| NZ-TAR | ncep_gfswave025 | 2.2 m | 34 % |
| NZ-WC | ncep_gfswave025 | 2.5 m | 69 % |
| NZ-WEL | ncep_gfswave025 | 2.2 m | 30 % |
| PA-BDT | ncep_gfswave016 | 1.7 m | 100 % |
| PA-PAC | ncep_gfswave016 | 0.5 m | 100 % |
| PE-ICA | ncep_gfswave025 | 1.6 m | 85 % |
| PE-LIM | ncep_gfswave025 | 1.4 m | 100 % |
| PE-LIN | ncep_gfswave016 | 1.3 m | 86 % |
| PE-LLB | ncep_gfswave016 | 1.1 m | 100 % |
| PE-NOR | ncep_gfswave016 | 1.0 m | 93 % |
| PE-SUR | ncep_gfswave025 | 1.2 m | 100 % |
| PF-ISL | ncep_gfswave025 | 1.6 m | 72 % |
| PF-TAH | ncep_gfswave025 | 1.6 m | 71 % |
| PG-ALL | ncep_gfswave016 | 0.8 m | 32 % |
| PH-EAS | ncep_gfswave016 | 1.7 m | 100 % |
| PH-LUZ | ncep_gfswave016 | 0.8 m | 87 % |
| PH-SIA | ncep_gfswave016 | 1.7 m | 100 % |
| PR-N | ncep_gfswave016 | 1.3 m | 88 % |
| PR-NW | ncep_gfswave016 | 1.3 m | 37 % |
| PT-ALG | ncep_gfswave016 | 1.4 m | 100 % |
| PT-AZO | ncep_gfswave016 | 1.5 m | 58 % |
| PT-CEN | ncep_gfswave016 | 1.3 m | 100 % |
| PT-ERI | ncep_gfswave016 | 1.4 m | 100 % |
| PT-LIS | ncep_gfswave016 | 1.1 m | 100 % |
| PT-MAD | ncep_gfswave016 | 1.2 m | 65 % |
| PT-NOR | ncep_gfswave016 | 1.4 m | 100 % |
| PT-PEN | ncep_gfswave016 | 1.3 m | 100 % |
| RE-ALL | ncep_gfswave025 | 1.4 m | 62 % |
| SN-ALL | ncep_gfswave016 | 1.5 m | 80 % |
| SV-LIB | ncep_gfswave016 | 1.0 m | 100 % |
| SV-ORI | ncep_gfswave016 | 0.9 m | 100 % |
| TO-ALL | ncep_gfswave025 | 1.6 m | 41 % |
| TT-ALL | ncep_gfswave016 | 1.1 m | 100 % |
| TW-E | ncep_gfswave016 | 1.3 m | 64 % |
| TW-NE | ncep_gfswave016 | 1.5 m | 62 % |
| US-CA-CEN | ecmwf_wam | 2.2 m | 100 % |
| US-CA-LA | ecmwf_wam | 1.1 m | 85 % |
| US-CA-NOR | ecmwf_wam | 3.0 m | 99 % |
| US-CA-OC | ecmwf_wam | 1.2 m | 99 % |
| US-CA-SB | ecmwf_wam | 1.1 m | 8 % |
| US-CA-SC | ecmwf_wam | 2.2 m | 50 % |
| US-CA-SD | ncep_gfswave016 | 0.8 m | 96 % |
| US-CA-SF | ecmwf_wam | 2.5 m | 100 % |
| US-FL-PAN | ecmwf_wam | 0.9 m | 58 % |
| US-FL | ncep_gfswave016 | 0.8 m | 89 % |
| US-GULF | ecmwf_wam | 0.9 m | 66 % |
| US-HI-BIG | ecmwf_wam | 0.9 m | 86 % |
| US-HI-KAU | ecmwf_wam | 2.5 m | 53 % |
| US-HI-MAS | ecmwf_wam | 0.7 m | 2 % |
| US-HI-MAU | ecmwf_wam | 2.9 m | 33 % |
| US-HI-OAN | ncep_gfswave016 | 2.0 m | 97 % |
| US-HI-OAS | ecmwf_wam | 1.4 m | 0 % |
| US-MID | ncep_gfswave025 | 0.8 m | 64 % |
| US-NE | ecmwf_wam | 0.9 m | 66 % |
| US-NY-NJ | ecmwf_wam | 0.9 m | 77 % |
| US-PNW | ecmwf_wam | 3.1 m | 98 % |
| US-SC-GA | ncep_gfswave016 | 0.8 m | 82 % |
| US-SE | ncep_gfswave025 | 1.1 m | 74 % |
| UY-CAN | ncep_gfswave025 | 1.0 m | 67 % |
| UY-MAL | ncep_gfswave025 | 1.4 m | 68 % |
| UY-ROC | ncep_gfswave025 | 1.6 m | 64 % |
| VE-ALL | ncep_gfswave016 | 1.4 m | 100 % |
| VE-MAR | ncep_gfswave016 | 1.2 m | 100 % |
| VN-ALL | ncep_gfswave016 | 0.7 m | 100 % |
| VU-ALL | ncep_gfswave025 | 1.5 m | 0 % |
| WS-ALL | ncep_gfswave025 | 1.8 m | 37 % |
| ZA-EC-JB | ncep_gfswave025 | 2.3 m | 91 % |
| ZA-EC-PE | ncep_gfswave025 | 2.4 m | 10 % |
| ZA-EC-WLD | ncep_gfswave025 | 2.0 m | 9 % |
| ZA-KZN-DBN | ncep_gfswave025 | 1.8 m | 29 % |
| ZA-KZN-N | ncep_gfswave025 | 1.8 m | 37 % |
| ZA-KZN-S | ncep_gfswave025 | 2.0 m | 23 % |
| ZA-WC-CPT | ncep_gfswave025 | 2.0 m | 99 % |
| ZA-WC-GR | ncep_gfswave025 | 2.1 m | 90 % |
| ZA-WC-WCO | ncep_gfswave025 | 1.6 m | 18 % |
