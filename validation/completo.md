# Qué le falta a cada pico

2026-12-24, 2663 picos en 220 zonas (`tools/completo.py`, todos los días en completo.yml). Lo que se agrega llega solo en uno o dos días; lo que sigue acá después de eso necesita una mano.

| | Zonas | Faltas | Qué lo arregla |
|---|---|---|---|
| Escala | 1 | 1 | `tools/build_scale.py REGIÓN` y subir `seeds/scale.csv` |
| Mareas | 0 | 0 | tides.yml (corre sola con los picos nuevos y vuelve a pedir las zonas) |
| Nivel del mar | 2 | 2 | armada.yml (cada día) y nivel.yml (cada noche, o a mano) |
| Celda de olas | 0 | 0 | `wave=` en la semilla: la celda de enfrente (`tools/check_spots.py --cells`) |
| Bocas de ríos | 0 | 0 | zones.yml (con `outlets.json` del release «bocas»: `docs/formatos.md`) |
| Salinidad | 1 | 1 | viento.yml (cada día; la historia el 5, o a mano con salinidad = mes) |
| ERA5 | 0 | 0 | era5.yml (cada noche) |
| Lo normal | 0 | 0 | `watchos/tools/normals.sh ~/surf-dawn-data` en la Mac y subir `normals/normals.json` |

## Escala

- **PT-MAD** (1): medida en JARDIM DO MAR, hoy toca LUGAR DE BAIXO

## Nivel del mar

- **BR-SC-LAG** (1): got-4129a5 sin rayas
- **NZ-NTL** (1): linz-omaha-bridge sin rayas

## Salinidad

- **UY-ROC** (1): LA MULA: sin celda (estado.json)
