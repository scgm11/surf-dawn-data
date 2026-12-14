# Qué le falta a cada pico

2026-12-14, 2640 picos en 219 zonas (`tools/completo.py`, todos los días en completo.yml). Lo que se agrega llega solo en uno o dos días; lo que sigue acá después de eso necesita una mano.

| | Zonas | Faltas | Qué lo arregla |
|---|---|---|---|
| Escala | 0 | 0 | `tools/build_scale.py REGIÓN` y subir `seeds/scale.csv` |
| Mareas | 0 | 0 | tides.yml (corre sola con los picos nuevos y vuelve a pedir las zonas) |
| Nivel del mar | 5 | 9 | armada.yml (cada día) y nivel.yml (cada noche, o a mano) |
| Celda de olas | 5 | 9 | `wave=` en la semilla: la celda de enfrente (`tools/check_spots.py --cells`) |
| Bocas de ríos | 0 | 0 | zones.yml (con `outlets.json` del release «bocas»: `docs/formatos.md`) |
| Salinidad | 8 | 113 | viento.yml (cada día; la historia el 5, o a mano con salinidad = mes) |
| ERA5 | 11 | 11 | era5.yml (cada noche) |
| Lo normal | 2 | 2 | `watchos/tools/normals.sh ~/surf-dawn-data` en la Mac y subir `normals/normals.json` |

## Nivel del mar

- **PE-ICA** (2): got-c21c3f sin referencia; got-035c18 sin referencia
- **PE-LIM** (1): got-4d4b1f sin referencia
- **PE-LIN** (3): ticon-50523e sin referencia; got-69c450 sin referencia; got-19a303 sin referencia
- **PE-LLB** (2): got-bf340c sin referencia; got-cbc131 sin referencia
- **PE-NOR** (1): got-a403a4 sin referencia

## Celda de olas

- **AU-NSW-MN** (2): WOOLGOOLGA: celda detrás, sin otra enfrente; CRESCENT HEAD: celda detrás, sin otra enfrente
- **ES-AND** (2): ROCHE: celda detrás (enfrente 36.1667;-6.1667); LA FONTANILLA: celda detrás (enfrente 36.1667;-6.1667)
- **GB-NE** (1): HARTLEPOOL: celda detrás, sin otra enfrente
- **ID-SBW** (1): SCAR REEF: celda detrás, sin otra enfrente
- **US-CA-SC** (3): 38TH AVE: celda detrás (enfrente 36.8717;-121.9737); SEWER PEAK: celda detrás (enfrente 36.8717;-121.9737); CAPITOLA: celda detrás (enfrente 36.8717;-121.9737)

## Salinidad

- **AU-QLD-SC** (3): FIRST POINT: sin celda (estado.json); LITTLE COVE: sin celda (estado.json); TEA TREE BAY: sin celda (estado.json)
- **ID-LOM** (2): SEGER: sin celda (estado.json); KIDS CORNER: sin celda (estado.json)
- **PE-ICA** (9): JAHUAY: sin la historia; SAN GALLÁN: sin la historia; PUNTA YUMAQUE: sin la historia; PUNTA LOBOS: sin la historia; PUNTA ZÁRATE: sin la historia; SACASEMITA: sin la historia; PUNTA SACASEMITA: sin la historia; CALETA POINT: sin la historia; PUERTO CABALLAS: sin la historia
- **PE-LIM** (38): LOS DELFINES: sin la historia; TRES PICOS: sin la historia; PUNTA ROQUITAS: sin la historia; LA PAMPILLA: sin la historia; BARRANQUITO: sin la historia; LOS PAVOS: sin la historia; LAS SOMBRILLAS: sin la historia; ALA MOANA: sin la historia; TRIÁNGULO: sin la historia; VILLA: sin la historia; CONCHÁN: sin la historia; SAN PEDRO: sin la historia; ARICA: sin la historia; EL SILENCIO: sin la historia; ULUWATER: sin la historia; PACHARACAS: sin la historia; PLAYA NORTE: sin la historia; EL PASO: sin la historia; LA ISLA: sin la historia; KONTIKI: sin la historia; EXPLOSIVOS: sin la historia; SANTA ROSA: sin la historia; EL HUAICO: sin la historia; PEÑA ROSA: sin la historia; PEÑASCAL: sin la historia; PUERTO NUEVO: sin la historia; PUERTO VIEJO: sin la historia; ENSENADA: sin la historia; LA COSTA: sin la historia; TOTORITAS: sin la historia; ASIA: sin la historia; PASAMAYITO: sin la historia; PUERTO FIEL: sin la historia; LA PLAYITA: sin la historia; PEPINOS: sin la historia; LA ESTRELLA: sin la historia; SAN BARTOLO SUR: sin la historia; CHILCA: sin la historia
- **PE-LIN** (15): PLAYA GRANDE: sin la historia; BERMEJO: sin la historia; BARRANCA: sin la historia; EL FARAÓN: sin la historia; CENTINELA: sin la historia; CARQUÍN: sin la historia; EL PARAÍSO: sin celda (estado.json); SALINAS: sin la historia; PASAMAYO: sin la historia; BAHÍA BLANCA: sin la historia; CONCHITAS: sin la historia; CHANCAYLLO: sin la historia; CHORRILLOS: sin la historia; CALETA VIDAL: sin la historia; MARACANÁ: sin la historia
- **PE-LLB** (5): BOCA DE RÍO: sin la historia; PUÉMAPE: sin la historia; EL BRUJO: sin la historia; SALAVERRY: sin la historia; PUERTO MORÍN: sin la historia
- **PE-NOR** (30): PUNTA MERO: sin la historia; CANOAS: sin la historia; PEÑA REDONDA: sin la historia; PUNTA SAL NORTE: sin la historia; PUNTA BALLENAS: sin la historia; CASA BLANCA: sin la historia; EL ÑURO: sin la historia; PIEDRA FILUDA: sin la historia; PICO POINT: sin la historia; PUNTA LOBO: sin la historia; RESTÍN: sin la historia; LOS AMARILLOS: sin la historia; TRES CRUCES: sin la historia; DOS MUELLES: sin la historia; LAS BOLAS: sin la historia; PISCINAS: sin la historia; LOS MUELLES: sin la historia; EL HUECO: sin la historia; BATERÍAS: sin la historia; PUNTA ARENAS: sin la historia; EL GOLF: sin la historia; TONDERO: sin la historia; BOMBEROS: sin la historia; LA CURVA: sin la historia; PUNTA BALCONES: sin la historia; LA ISLILLA: sin la historia; YACILA: sin la historia; NUNURA: sin la historia; BAYÓVAR: sin la historia; PUNTA TUR: sin la historia
- **PE-SUR** (11): PUNTA DE BOMBÓN: sin la historia; EL OLÓN: sin la historia; PIEDRAS NEGRAS: sin la historia; LA CRUZ: sin la historia; BOCA DEL RÍO: sin la historia; LOS PALOS: sin la historia; EL CHORRO: sin la historia; CERRILLOS: sin la historia; MOLLENDO: sin la historia; POCOMA: sin la historia; LOS HORNOS: sin la historia

## ERA5

- **BR-NE-CE** (1): bajada en PARACURU, hoy la referencia es CALHAU
- **BR-NE-PE** (1): bajada en CALHETAS, hoy la referencia es PORTO DE GALINHAS
- **CR-OSA** (1): bajada en PAVONES, hoy la referencia es ZANCUDO
- **ID-ROT** (1): bajada en T-LAND, hoy la referencia es SQUEALERS
- **LK-E** (1): bajada en ARUGAM BAY, que se movió
- **MX-OAX** (1): bajada en CHACAHUA, hoy la referencia es SAN AGUSTINILLO
- **NZ-WEL** (1): bajada en LYALL BAY, hoy la referencia es MAKARA BEACH
- **PE-ICA** (1): sin bajar
- **PE-LIN** (1): sin bajar
- **PE-NOR** (1): bajada en ZORRITOS, que se movió
- **PR-NW** (1): bajada en GAS CHAMBERS, hoy la referencia es INDICATORS

## Lo normal

- **PE-ICA** (1): sin lo normal
- **PE-LIN** (1): sin lo normal
