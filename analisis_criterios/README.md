# Análisis complementario: criterios de mínimo camino eléctrico

Material de apoyo a la minuta (`docs/Minuta_Minimo_Camino_Electrico.docx`). No forma parte del código ni de los
entregables del repo del Balance. Vive solo en la rama `claude/relaxed-ptolemy-70ek36`, que no se mezcla con `main`.

**Fuentes y versiones de todos los datos, y cómo recalcular todo:** [`FUENTES.md`](FUENTES.md).

## Por dónde empezar

| Documento | Qué tiene |
|---|---|
| **[`LOGICA.md`](LOGICA.md)** | Resumen en punteo: el problema, la **tabla de trabajo** contra PN2604 (ENT actual → corregido y PowerFactory), qué corregir del ENT, recomendación y pendientes |
| **[`POWERFACTORY.md`](POWERFACTORY.md)** | La ruta PowerFactory completa: exportación DPL, armado de la red, ubicación de barras, cálculo, resultados y cómo reproducirlo |
| [`../docs/HANDOFF.md`](../docs/HANDOFF.md) | Bitácora detallada por sesión (§3–§4m), decisiones y números de cada paso |

## Nombres de los métodos

| Nombre | Qué hace |
|---|---|
| Actual (módulo) | Dijkstra sobre la X del ENT, sumando Ω de distintas tensiones sin referir |
| **Referido** | Cada Ω × (220 / V)²: equivale a trabajar en por unidad |
| **Referido + subestación troncal** | Además, X = 0 en los trafos de la subestación troncal. Dos variantes: solo el trafo que toca la barra troncal (TT) o toda la subestación (MS) |
| X o \|Z\| | Con la reactancia sola o con la impedancia (R y X) |
| ENT o PowerFactory | Fuente de los datos de la red: la planilla ENT del módulo o el modelo PowerFactory del Balance |

## Issues relacionados (`AlonsoFU/Balance-de-Potencia-Anual`)

#287 y #288 (errores del ENT), #305 (casos raros), #306 (tramos del ENT a revisar), #307 (PowerFactory como fuente),
#308 (completar la minuta), #309 (coordenadas erróneas en el conversor).

## Contenido

| Carpeta / archivo | Qué hay |
|---|---|
| `datos/minimo_camino_powerfactory.xlsx` | **Resultados con PowerFactory:** tabla de trabajo, comparación, lista "Revisar ≥50 km", distancias, PF vs ENT |
| `datos/listado_tramos.xlsx` | Plan de revisión de datos del ENT: etapas, grupos, 48 tramos imprescindibles y resto (detalle en `listado_tramos_respaldo.xlsx`) |
| `datos/homologacion_powerfactory.xlsx` | Primera homologación por nombre de barras y líneas ENT ↔ PowerFactory (superada por la ubicación por topología) |
| `datos/resultados.xlsx` | Resultados del análisis de datos del ENT, hojas 1–16 (13: métodos contra PN2604; 16: zonas) |
| `datos/registro_pruebas.sqlite.gz` | Las 52.446 pruebas de corrección de datos del ENT (ver `REGISTRO_PRUEBAS.md`) |
| `datos/criterios_*.csv`, `criterios_ev.pkl` | Asignación por barra con los métodos sobre el ENT (base de las comparaciones) |
| `datos/` (otros) | `comparacion_criterios.xlsx`, `tramos_decisivos.xlsx`, `precio_por_barra_criterios.xlsx`, `lista_revision.xlsx`, etc. |
| `scripts/powerfactory/` | Ruta PowerFactory (`correr_todo.sh` la corre entera; ver `POWERFACTORY.md`) |
| `scripts/referido/` | Métodos sobre el ENT, pruebas de datos, listado de tramos y figuras |
| `scripts/anular_trafos/` | Escenarios C1/C2 iniciales y mapas |
| `figuras/`, `presentacion/` | Figuras y la presentación de 10 láminas |

### Figuras de «Referido»

| Archivo | Para qué sirve |
|---|---|
| `simple_rahue.png` | **El ejemplo más simple**: una línea y un trafo, con el factor (V_ref / V)² |
| `simple_llanquihue.png` | Dos salidas de Llanquihue 66 kV; referir cambia la troncal |
| `concepto_que_es_referir.png` | Qué significa referir (66 / 154 kV, mismo circuito) |
| `concepto_referido.png`, `concepto_referido_subestacion.png` | Las dos propuestas explicadas |
| `concepto_donde_se_separan.png` | Por qué solo algunas barras cambian |
| `didactico_referir_lapalma.png`, `nodos_lapalma.png`, `nodos_linares.png`, `tramos_linares.png`, `con_sin_transformacion_linares.png` | Caminos reales, sin y con referir |
| `tres_criterios_*.png` | Barras donde hoy, «Referido» y «Referido + Subestación» dan troncales distintas |
| `v2_*.png`, `v3_*.png`, `referido_ejemplos_*.png` | Mapas de ejemplos (corrige, cambio nuevo, tercera troncal) |
| `r_que_agrega.png` | Qué suma la R: \|Z\| = √(R² + X²) en un trafo, una línea de 220 kV y una de 66 kV |
| `r_andalien.png`, `r_san_rafael.png`, `r_la_reina.png` | «Referido + Subestación»: dos rutas casi empatadas donde la R cambia la troncal |
| `referido_sin_sentido_*.png`, `caso_peq.png` | Casos borde y diferencias con PN2604 |

## Notas para reproducir

- **Fuente de verdad:** el módulo `minimo_camino` de `AlonsoFU/Balance-de-Potencia-Anual` (insumos
  `data/minimo_camino/inputs/2025/pre/`). La asociación de referencia es PN2604 de
  `Balance_2609_def.xlsm`, que no está en el repo.
- **Rutas:** los scripts tienen rutas absolutas al clon del módulo y a un scratchpad. Hay que
  ajustarlas al reproducir; los de `anular_trafos/` todavía apuntan al scratchpad original.
- **Orden de ejecución en `scripts/referido/`:**
  1. `banco.py` genera `banco.pkl`.
  2. `det.py` genera `grafos.pkl`.
  3. Después corren las métricas y las figuras.
