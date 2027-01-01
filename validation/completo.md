# Qué le falta a cada pico

2027-01-01, 2686 picos en 223 zonas (`tools/completo.py`, todos los días en completo.yml). Lo que se agrega llega solo en uno o dos días; lo que sigue acá después de eso necesita una mano.

| | Zonas | Faltas | Qué lo arregla |
|---|---|---|---|
| Escala | 1 | 1 | `tools/build_scale.py REGIÓN` y subir `seeds/scale.csv` |
| Mareas | 0 | 0 | tides.yml (corre sola con los picos nuevos y vuelve a pedir las zonas) |
| Nivel del mar | 8 | 11 | armada.yml (cada día) y nivel.yml (cada noche, o a mano) |
| Celda de olas | 0 | 0 | `wave=` en la semilla: la celda de enfrente (`tools/check_spots.py --cells`) |
| Bocas de ríos | 0 | 0 | zones.yml (con `outlets.json` del release «bocas»: `docs/formatos.md`) |
| Salinidad | 5 | 24 | viento.yml (cada día; la historia el 5, o a mano con salinidad = mes) |
| ERA5 | 1 | 1 | era5.yml (cada noche) |
| Lo normal | 3 | 3 | `watchos/tools/normals.sh ~/surf-dawn-data` en la Mac y subir `normals/normals.json` |

## Escala

- **PT-MAD** (1): medida en JARDIM DO MAR, hoy toca LUGAR DE BAIXO

## Nivel del mar

- **BR-SC-LAG** (1): got-4129a5 sin rayas
- **MY-E** (3): ticon-932e9c sin rayas; ticon-872cf4 sin rayas; ticon-adea98 sin rayas
- **NZ-NTL** (1): linz-omaha-bridge sin rayas
- **PA-BDT** (1): got-4ea59f sin rayas
- **PA-CHI** (1): got-dc458f sin rayas
- **PE-LLB** (1): got-96134a sin rayas
- **TH-PHU** (2): ticon-2052ca sin rayas; got-904fe6 sin rayas
- **TW-E** (1): got-bf5bb2 sin rayas

## Salinidad

- **MY-E** (8): CHERATING: sin la historia; BALOK: sin la historia; TELUK CEMPEDAK: sin la historia; KEMASIK: sin la historia; BATU BURUK: sin la historia; JUARA: sin la historia; TANJUNG BALAU: sin la historia; DESARU: sin la historia
- **PA-BDT** (3): WIZARD BEACH: sin la historia; SILVERBACKS: sin la historia; RED FROG: sin la historia
- **PA-CHI** (4): LOS OLIVOS: sin celda (estado.json); SUPER BOQUITA: sin celda (estado.json); LA BARQUETA: sin celda (estado.json); ROCA CHICA: sin celda (estado.json)
- **TH-PHU** (8): KATA: sin la historia; KATA NOI: sin la historia; KALIM: sin la historia; KAMALA: sin la historia; SURIN: sin la historia; NAI HARN: sin la historia; MEMORIES: sin la historia; PAKARANG: sin la historia
- **UY-ROC** (1): LA MULA: sin la historia

## ERA5

- **PA-CHI** (1): sin bajar

## Lo normal

- **MY-E** (1): sin lo normal
- **PA-CHI** (1): sin lo normal
- **TH-PHU** (1): sin lo normal
