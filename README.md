# Closet Awards 2026 — premios impresos en resina

Estatuillas de oro para los Closet Awards: una base común (bloque negro con placa dorada) y una
figura distinta para cada premio. Cada premio sale como un único STL listo para imprimir
(Elegoo Saturn 4 Ultra 16K).

## ¿Solo quieres imprimir los premios?
Los STL finales (premio completo, listos para imprimir) están en
**[Releases](https://github.com/mrbudew-blip/Premios---Closet-awards-2026/releases/tag/stl-v1)**: baja el
archivo del premio que quieras. Lee **[MANUAL_DESCARGA.md](MANUAL_DESCARGA.md)** para el paso a paso y, si has
cambiado algo, cómo generarlos de nuevo con un solo comando. (Los `figura_vN.stl` del repositorio son solo la
figura, sin base: no se imprimen tal cual.)

## Dónde está cada cosa
- `lib/base_premio.scad` — la base común (no se toca desde las figuras).
- `figuras/<premio>/` — la figura de cada premio:
  - `figura_vN.py` esculpe la figura y genera `figura_vN.stl`.
  - `figura_vN.scad` la carga y `premio.scad` la une a la base.
- `figuras/INDICE.md` — lista de premios, medidas y versión final.
- `salida/stl/` — `base_sola_prueba.stl`: la base sola (el componente común está en `lib/base_premio.scad`).
- `salida/previews/` — fotos y vistas de cada versión.
- `lib/escultura.py` — herramientas comunes para esculpir las figuras en Python.
- `herramientas/` — scripts para exportar, revisar el STL y hacer las fotos en oro.
- `CLAUDE.md` — normas del proyecto y estilo de las figuras.

## Premios
| Premio | STL | Estado |
|---|---|---|
| MVP del Año | `figuras/mvp/figura_v5.stl` (solo la figura) | aprobado |
| El más suertudo | `figuras/suertudo/figura_v1.stl` (solo la figura) | aprobado |
| El más gracioso | `figuras/gracioso/figura_v2.stl` (solo la figura) | pendiente de aprobación |
| Dormid@ en llamada | `figuras/dormilon/figura_v4.stl` (solo la figura) | aprobado |
| Deja en visto | `figuras/deja_en_visto/figura_v1.stl` (solo la figura) | aprobado |
| Desaparecid@ | sin figura: solo la base (`figuras/desaparecido/premio.scad`) | aprobado |
| Siempre tarde | `figuras/siempre_tarde/figura_v1.stl` (solo la figura) | aprobado |
| Boca suelta | `figuras/boca_suelta/figura_v1.stl` (solo la figura) | aprobado |
| El más sabio | `figuras/sabio/figura_v1.stl` (solo la figura) | aprobado |
| Correa del año | `figuras/correa/figura_v1.stl` (solo la figura) | aprobado |

