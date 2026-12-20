# Qué le falta a cada pico

2026-12-20, 2646 picos en 219 zonas (`tools/completo.py`, todos los días en completo.yml). Lo que se agrega llega solo en uno o dos días; lo que sigue acá después de eso necesita una mano.

| | Zonas | Faltas | Qué lo arregla |
|---|---|---|---|
| Escala | 0 | 0 | `tools/build_scale.py REGIÓN` y subir `seeds/scale.csv` |
| Mareas | 0 | 0 | tides.yml (corre sola con los picos nuevos y vuelve a pedir las zonas) |
| Nivel del mar | 1 | 1 | armada.yml (cada día) y nivel.yml (cada noche, o a mano) |
| Celda de olas | 0 | 0 | `wave=` en la semilla: la celda de enfrente (`tools/check_spots.py --cells`) |
| Bocas de ríos | 0 | 0 | zones.yml (con `outlets.json` del release «bocas»: `docs/formatos.md`) |
| Salinidad | 2 | 6 | viento.yml (cada día; la historia el 5, o a mano con salinidad = mes) |
| ERA5 | 1 | 1 | era5.yml (cada noche) |
| Lo normal | 0 | 0 | `watchos/tools/normals.sh ~/surf-dawn-data` en la Mac y subir `normals/normals.json` |

## Nivel del mar

- **NZ-NTL** (1): linz-omaha-bridge sin rayas

## Salinidad

- **NZ-AKL** (1): MAORI BAY: sin la historia
- **NZ-NTL** (5): TE ARAI: sin la historia; FORESTRY: sin la historia; TAWHARANUI: sin la historia; RED BEACH: sin la historia; TAKAPUNA: sin celda (estado.json)

## ERA5

- **NZ-NTL** (1): bajada en SHIPWRECK BAY, hoy la referencia es RED BEACH
