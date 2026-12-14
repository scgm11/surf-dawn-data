# Qué le falta a cada pico

2026-12-14, 2640 picos en 219 zonas (`tools/completo.py`, todos los días en completo.yml). Lo que se agrega llega solo en uno o dos días; lo que sigue acá después de eso necesita una mano.

| | Zonas | Faltas | Qué lo arregla |
|---|---|---|---|
| Escala | 0 | 0 | `tools/build_scale.py REGIÓN` y subir `seeds/scale.csv` |
| Mareas | 0 | 0 | tides.yml (corre sola con los picos nuevos y vuelve a pedir las zonas) |
| Nivel del mar | 5 | 9 | armada.yml (cada día) y nivel.yml (cada noche, o a mano) |
| Celda de olas | 0 | 0 | `wave=` en la semilla: la celda de enfrente (`tools/check_spots.py --cells`) |
| Bocas de ríos | 0 | 0 | zones.yml (con `outlets.json` del release «bocas»: `docs/formatos.md`) |
| Salinidad | 3 | 6 | viento.yml (cada día; la historia el 5, o a mano con salinidad = mes) |
| ERA5 | 12 | 12 | era5.yml (cada noche) |
| Lo normal | 2 | 2 | `watchos/tools/normals.sh ~/surf-dawn-data` en la Mac y subir `normals/normals.json` |

## Nivel del mar

- **PE-ICA** (2): got-c21c3f sin referencia; got-035c18 sin referencia
- **PE-LIM** (1): got-4d4b1f sin referencia
- **PE-LIN** (3): ticon-50523e sin referencia; got-69c450 sin referencia; got-19a303 sin referencia
- **PE-LLB** (2): got-bf340c sin referencia; got-cbc131 sin referencia
- **PE-NOR** (1): got-a403a4 sin referencia

## Salinidad

- **AU-QLD-SC** (3): FIRST POINT: sin celda (estado.json); LITTLE COVE: sin celda (estado.json); TEA TREE BAY: sin celda (estado.json)
- **ID-LOM** (2): SEGER: sin celda (estado.json); KIDS CORNER: sin celda (estado.json)
- **PE-LIN** (1): EL PARAÍSO: sin celda (estado.json)

## ERA5

- **BR-NE-CE** (1): bajada en PARACURU, hoy la referencia es CALHAU
- **BR-NE-PE** (1): bajada en CALHETAS, hoy la referencia es PORTO DE GALINHAS
- **CR-OSA** (1): bajada en PAVONES, hoy la referencia es ZANCUDO
- **ES-AND** (1): bajada en REGLA, hoy la referencia es ROCHE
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
