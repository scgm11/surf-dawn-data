# Qué le falta a cada pico

2026-12-14, 2640 picos en 219 zonas (`tools/completo.py`, todos los días en completo.yml). Lo que se agrega llega solo en uno o dos días; lo que sigue acá después de eso necesita una mano.

| | Zonas | Faltas | Qué lo arregla |
|---|---|---|---|
| Escala | 4 | 4 | `tools/build_scale.py REGIÓN` y subir `seeds/scale.csv` |
| Mareas | 2 | 2 | tides.yml (corre sola con los picos nuevos y vuelve a pedir las zonas) |
| Nivel del mar | 0 | 0 | armada.yml (cada día) y nivel.yml (cada noche, o a mano) |
| Celda de olas | 37 | 56 | `wave=` en la semilla: la celda de enfrente (`tools/check_spots.py --cells`) |
| Bocas de ríos | 0 | 0 | zones.yml (con `outlets.json` del release «bocas»: `docs/formatos.md`) |
| Salinidad | 9 | 118 | viento.yml (cada día; la historia el 5, o a mano con salinidad = mes) |
| ERA5 | 3 | 3 | era5.yml (cada noche) |
| Lo normal | 2 | 2 | `watchos/tools/normals.sh ~/surf-dawn-data` en la Mac y subir `normals/normals.json` |

## Escala

- **AU-WA-NW** (1): medida a 45 km de POINT MOORE, el pico que toca
- **BR-NE-PE** (1): medida a 168 km de PRAIA DO FRANCÊS, el pico que toca
- **GB-SCO** (1): medida a 85 km de GOTT BAY, el pico que toca
- **PH-LUZ** (1): medida a 166 km de SABANG, el pico que toca

## Mareas

- **PE-ICA** (1): la región no está en tide/regions.json
- **PE-LIN** (1): la región no está en tide/regions.json

## Celda de olas

- **AU-NSW-SC** (1): SURF BEACH: celda detrás, sin otra enfrente
- **AU-TAS** (1): CLIFTON BEACH: celda detrás, sin otra enfrente
- **AU-VIC-SC** (2): POINT LONSDALE: celda detrás, sin otra enfrente; COLLENDINA: celda detrás, sin otra enfrente
- **BR-NE-CE** (1): LAGOINHA: celda detrás (enfrente -3.1667;-39.1667)
- **BR-NE-PE** (1): PORTO DE GALINHAS: celda detrás (enfrente -8.5;-34.8333)
- **BR-RJ** (1): POSTO 6: celda detrás, sin otra enfrente
- **BR-SC-NOR** (1): MARISCAL: celda detrás, sin otra enfrente
- **CL-CEN** (2): PAPUDO: celda detrás, sin otra enfrente; EL QUISCO: celda detrás, sin otra enfrente
- **CL-MAU** (2): COCHOLGÜE: celda detrás, sin otra enfrente; PUNTA LAVAPIÉ: celda detrás (enfrente -37.0;-73.75)
- **CR-OSA** (1): MATAPALO: celda detrás (enfrente 8.1667;-83.3333)
- **ES-CN-W** (1): PUNTA BLANCA: celda detrás (enfrente 28.1667;-17.0)
- **ES-GAL** (1): ORZAN: celda detrás (enfrente 43.5;-8.5)
- **FR-PBA** (1): LA BARRE: celda detrás (enfrente 43.5;-1.6667)
- **FR-VEN** (1): PONTAILLAC: celda detrás (enfrente 45.6667;-1.3333)
- **GB-CON** (1): TREVAUNANCE COVE: celda detrás (enfrente 50.5;-5.1667)
- **GB-WAL** (1): RHOSNEIGR: celda detrás, sin otra enfrente
- **ID-LOM** (1): SELONG BELANAK: celda detrás, sin otra enfrente
- **ID-MEN** (1): PITSTOPS: celda detrás, sin otra enfrente
- **ID-ROT** (2): SQUEALERS: celda detrás (enfrente -11.0;122.6667); SUCKY MAMAS: celda detrás (enfrente -11.0;122.6667)
- **LK-E** (3): ARUGAM BAY: celda detrás, sin otra enfrente; BABY POINT: celda detrás, sin otra enfrente; CROCODILE ROCK: celda detrás (enfrente 6.8333;82.0)
- **MV-NMA** (1): JAILBREAKS: celda detrás (enfrente 4.3333;73.6667)
- **MX-CAR** (1): PLAYA DEL CARMEN: celda detrás (enfrente 20.6667;-86.8333)
- **MX-OAX** (2): SAN AGUSTINILLO: celda detrás (enfrente 15.5;-96.5); ZIPOLITE: celda detrás (enfrente 15.5;-96.5)
- **NA-ERO** (1): THE MOLE: celda detrás, sin otra enfrente
- **NZ-BOP** (1): MAKETU: celda detrás, sin otra enfrente
- **NZ-OTA** (1): ORETI BEACH: celda detrás, sin otra enfrente
- **NZ-WEL** (1): MAKARA BEACH: celda detrás (enfrente -41.0;174.75)
- **PR-NW** (9): JOBOS: celda detrás (enfrente 18.6667;-67.0); TABLE TOPS: celda detrás (enfrente 18.6667;-67.1667); INDICATORS: celda detrás (enfrente 18.5;-67.3333); DOMES: celda detrás (enfrente 18.5;-67.3333); SANDY BEACH: celda detrás (enfrente 18.5;-67.3333); DOGMAN'S: celda detrás (enfrente 18.5;-67.3333); STEPS: celda detrás (enfrente 18.5;-67.3333); TRES PALMAS: celda detrás (enfrente 18.5;-67.3333); MARIA'S: celda detrás (enfrente 18.5;-67.3333)
- **PT-ALG** (1): AMOREIRA: celda detrás (enfrente 37.3333;-9.0)
- **PT-MAD** (2): JARDIM DO MAR: celda detrás (enfrente 32.6667;-17.3333); PAUL DO MAR: celda detrás (enfrente 32.8333;-17.3333)
- **US-CA-NOR** (1): MANCHESTER: celda detrás (enfrente 38.9807;-123.7808)
- **US-CA-SF** (3): FORT POINT: celda detrás (enfrente 37.7856;-122.6506); PACIFICA PIER: celda detrás (enfrente 37.645;-122.5634); MUIR BEACH: celda detrás (enfrente 37.8559;-122.6944)
- **US-HI-KAU** (1): PAKALA: celda detrás (enfrente 21.8981;-159.7431)
- **US-NE** (1): NARRAGANSETT: celda detrás (enfrente 41.4411;-71.3525)
- **US-PNW** (2): OTTER ROCK: celda detrás (enfrente 44.7452;-124.1667); BEVERLY BEACH: celda detrás (enfrente 44.7452;-124.1667)
- **ZA-EC-PE** (1): CANNON ROCKS: celda detrás, sin otra enfrente
- **ZA-KZN-S** (1): SCOTTBURGH: celda detrás (enfrente -30.25;31.0)

## Salinidad

- **AU-QLD-SC** (3): FIRST POINT: sin celda (estado.json); LITTLE COVE: sin celda (estado.json); TEA TREE BAY: sin celda (estado.json)
- **CV-ALL** (5): PONTA DO SINÓ: sin la historia; PONTA LEME: sin la historia; MONTE LEÃO: sin la historia; ALIBABA: sin la historia; PALMEIRA: sin la historia
- **ID-LOM** (2): SEGER: sin celda (estado.json); KIDS CORNER: sin celda (estado.json)
- **PE-ICA** (9): JAHUAY: sin la historia; SAN GALLÁN: sin la historia; PUNTA YUMAQUE: sin la historia; PUNTA LOBOS: sin la historia; PUNTA ZÁRATE: sin la historia; SACASEMITA: sin la historia; PUNTA SACASEMITA: sin la historia; CALETA POINT: sin la historia; PUERTO CABALLAS: sin la historia
- **PE-LIM** (38): LOS DELFINES: sin la historia; TRES PICOS: sin la historia; PUNTA ROQUITAS: sin la historia; LA PAMPILLA: sin la historia; BARRANQUITO: sin la historia; LOS PAVOS: sin la historia; LAS SOMBRILLAS: sin la historia; ALA MOANA: sin la historia; TRIÁNGULO: sin la historia; VILLA: sin la historia; CONCHÁN: sin la historia; SAN PEDRO: sin la historia; ARICA: sin la historia; EL SILENCIO: sin la historia; ULUWATER: sin la historia; PACHARACAS: sin la historia; PLAYA NORTE: sin la historia; EL PASO: sin la historia; LA ISLA: sin la historia; KONTIKI: sin la historia; EXPLOSIVOS: sin la historia; SANTA ROSA: sin la historia; EL HUAICO: sin la historia; PEÑA ROSA: sin la historia; PEÑASCAL: sin la historia; PUERTO NUEVO: sin la historia; PUERTO VIEJO: sin la historia; ENSENADA: sin la historia; LA COSTA: sin la historia; TOTORITAS: sin la historia; ASIA: sin la historia; PASAMAYITO: sin la historia; PUERTO FIEL: sin la historia; LA PLAYITA: sin la historia; PEPINOS: sin la historia; LA ESTRELLA: sin la historia; SAN BARTOLO SUR: sin la historia; CHILCA: sin la historia
- **PE-LIN** (15): PLAYA GRANDE: sin la historia; BERMEJO: sin la historia; BARRANCA: sin la historia; EL FARAÓN: sin la historia; CENTINELA: sin la historia; CARQUÍN: sin la historia; EL PARAÍSO: sin celda (estado.json); SALINAS: sin la historia; PASAMAYO: sin la historia; BAHÍA BLANCA: sin la historia; CONCHITAS: sin la historia; CHANCAYLLO: sin la historia; CHORRILLOS: sin la historia; CALETA VIDAL: sin la historia; MARACANÁ: sin la historia
- **PE-LLB** (5): BOCA DE RÍO: sin la historia; PUÉMAPE: sin la historia; EL BRUJO: sin la historia; SALAVERRY: sin la historia; PUERTO MORÍN: sin la historia
- **PE-NOR** (30): PUNTA MERO: sin la historia; CANOAS: sin la historia; PEÑA REDONDA: sin la historia; PUNTA SAL NORTE: sin la historia; PUNTA BALLENAS: sin la historia; CASA BLANCA: sin la historia; EL ÑURO: sin la historia; PIEDRA FILUDA: sin la historia; PICO POINT: sin la historia; PUNTA LOBO: sin la historia; RESTÍN: sin la historia; LOS AMARILLOS: sin la historia; TRES CRUCES: sin la historia; DOS MUELLES: sin la historia; LAS BOLAS: sin la historia; PISCINAS: sin la historia; LOS MUELLES: sin la historia; EL HUECO: sin la historia; BATERÍAS: sin la historia; PUNTA ARENAS: sin la historia; EL GOLF: sin la historia; TONDERO: sin la historia; BOMBEROS: sin la historia; LA CURVA: sin la historia; PUNTA BALCONES: sin la historia; LA ISLILLA: sin la historia; YACILA: sin la historia; NUNURA: sin la historia; BAYÓVAR: sin la historia; PUNTA TUR: sin la historia
- **PE-SUR** (11): PUNTA DE BOMBÓN: sin la historia; EL OLÓN: sin la historia; PIEDRAS NEGRAS: sin la historia; LA CRUZ: sin la historia; BOCA DEL RÍO: sin la historia; LOS PALOS: sin la historia; EL CHORRO: sin la historia; CERRILLOS: sin la historia; MOLLENDO: sin la historia; POCOMA: sin la historia; LOS HORNOS: sin la historia

## ERA5

- **PE-ICA** (1): sin bajar
- **PE-LIN** (1): sin bajar
- **PE-NOR** (1): bajada en ZORRITOS, que se movió

## Lo normal

- **PE-ICA** (1): sin lo normal
- **PE-LIN** (1): sin lo normal
