# Mínimo camino eléctrico: resumen

Estado al 2026-11-30. Ruta PowerFactory: [`POWERFACTORY.md`](POWERFACTORY.md). Bitácora detallada: `docs/HANDOFF.md`.

## 1. El problema

- La norma (numeral 2.2 de los decretos de precio de nudo) pide asociar cada barra a la subestación a "mínima
  distancia eléctrica", sin decir cómo se calcula.
- Hoy se suman Ω de distintas tensiones sin referir, y los caminos rodean los trafos.
- El código actual ya difiere de la asignación vigente (PN2604) en 422 barras, casi siempre hacia troncales más
  lejanas.
- Además, 668 tramos del ENT tienen una X distinta a la de CNE o Infotécnica.

## 2. Tabla clave: métodos contra PN2604

| Método (datos actuales → corregidos) | Barras distintas a PN2604 | Barras que cambian al corregir los datos (mismo método) | MM$/mes | Más cerca / más lejos que PN2604 | Barras a >100 km |
|---|---|---|---|---|---|
| PN2604 (vigente) | 0 | — | 0 | — | 83 |
| Actual, sin referir | 422 → 524 | 216 | 946 → 1.257 | 56/318 → 62/408 | 174 → 169 |
| Referido, X | 341 → 399 | 168 | 662 → 839 | 98/202 → 105/232 | 96 → 95 |
| Referido, R | 341 → 379 | 183 | 612 → 932 | 100/200 → 103/214 | 93 → 98 |
| **Referido + subestación troncal, X** | 248–262 → 277–279 | 183 | 488–554 → 632–633 | 59–67/140–146 → 104–106/112 | 80–86 → 83 |
| Referido + subestación troncal, R | 245–257 → 275–279 | 167 | 508–555 → 670–672 | 85–93/132–136 → 104–108/108 | 82–86 → 84 |

- Rango de "subestación troncal": de anular solo el trafo que toca la barra troncal a anular toda la subestación.
- MM$/mes = Σ |Δ precio| × MW de inyección y retiro de las barras distintas a PN2604.
- "Más cerca / más lejos" se cuenta solo entre las barras distintas a PN2604.

**Tabla de trabajo: todas las metodologías × fuente de datos, contra PN2604** (1376 barras con resultado en las
tres fuentes; desde `datos/resultados_por_barra.csv`; hoja "Tabla de trabajo" de `datos/minimo_camino_powerfactory.xlsx`).
Cada celda: barras distintas a PN2604 / MM$/mes (neto, + sube) / barras con Δ ≥50 km más cerca · más lejos.

| Método | ENT actual: distintas / MM$ (neto) / Δ≥50 cerca·lejos | ENT corregido | PowerFactory |
|---|---|---|---|
| Actual, sin referir | 407 / 908 (+467) / 15·120 | 502 / 1218 (+468) / 28·160 | 206 / 379 (+194) / 16·27 |
| Referido, X | 319 / 623 (-9) / 26·29 | 374 / 800 (-334) / 29·52 | 270 / 557 (-162) / 26·15 |
| Referido, R | 319 / 573 (-59) / 26·26 | 356 / 854 (-291) / 29·53 | 270 / 557 (-162) / 26·15 |
| Ref + trafo troncal, X | 246 / 515 (+14) / 27·18 | 259 / 613 (-96) / 31·20 | 237 / 487 (-86) / 15·17 |
| Ref + trafo troncal, R | 234 / 516 (-40) / 27·19 | 260 / 613 (-101) / 31·17 | 273 / 524 (-125) / 27·15 |
| **Ref + subestación, X** | 235 / 468 (-22) / 19·15 | 257 / 612 (-96) / 31·20 | **239 / 487 (-86) / 15·17** |
| Ref + subestación, R | 225 / 488 (-57) / 19·18 | 256 / 610 (-99) / 31·17 | 275 / 525 (-124) / 27·15 |

- **Método actual con datos de PowerFactory: solo 206 barras distintas a PN2604** (contra 407 con el ENT). Buena parte de
  la diferencia del código actual con PN2604 viene de los datos del ENT, no del método.
- Con PowerFactory, Referido + subestación con X queda en 239, cerca del ENT actual (235), y el ENT corregido sube a 257.
- Corregir el ENT con los valores sugeridos aleja todos los métodos de PN2604 (PN2604 se calculó con datos viejos).
- Trafo troncal y misma subestación dan casi lo mismo; con PowerFactory, R sale peor que X.
- Las barras con Δ de 50 km o más se revisan una por una: hoja "Revisar ≥50 km".

**Qué decir:**
- Referir y unir la subestación troncal es lo que más acerca el resultado a lo vigente: unas 250 barras distintas,
  contra 422 del código actual.
- Con el método actual, corregir los datos aleja el resultado de PN2604 (+102 barras). Con el método nuevo, apenas
  lo mueve (+20 a 30): el método nuevo es más estable frente a los datos.
- X o R da casi lo mismo. Con R hay que confirmar un dato más por tramo, y es menos confiable: la R de CNE e
  Infotécnica coincide en solo 18 de los 48 imprescindibles.
- PN2604 se calculó con datos viejos, así que perder algo de coincidencia al corregir es esperable.

## 3. Tabla clave: qué mueve corregir cada zona

Método nuevo, antes contra después de corregir. Rango de las 4 variantes. Las filas que juntan varias zonas suman
sus efectos (las zonas son independientes entre sí).

| Etapa | Zona | Tramos | Barras que cambian | Más cerca | Más lejos | MM$/mes | Lectura |
|---|---|---|---|---|---|---|---|
| 1 | Ventanas | 2 | 37 | 33 | 1 | 87 | Acerca |
| 2 | Maule–Itahue–Teno–Linares | 13 | 8–10 | 8–10 | 0 | 6–62 | Acerca mucho |
| 3 | Santiago oriente | 8 | 19–43 | 0–1 | 19–24 | 139–144 | Aleja: revisar bien |
| 3 | Mulchén | 4 | 4 | 0 | 4 | 36 | Aleja; solo con los 4 juntos |
| 4 | Aconcagua (Calera–S.Rafael) | 20 | 14 | 3–13 | 1–9 | 6–22 | Con X aleja, con R acerca |
| 4 | Melipilla, Atacama, Dichas 220, Fopaco y Turibe | 26 | 20–22 | 13–20 | 0–3 | 19–57 | Acerca; con R pesa Fopaco (aleja 3 barras) |
| 5 | Kimal | 19 | 17 | 1 | 2 | 34 | Casi neutro |
| 6 | El Laurel, Codegua e independientes chicos | 24 | 20–65 | 7–44 | 5–8 | 5–11 | Poca plata |
| | **Lista completa** | 116 | 162–187 | 79–114 | 39–42 | 342–422 | Acerca |

## 4. Qué corregir del ENT

- **De 668 a 48.** De los 668 tramos que difieren, 116 mueven alguna barra. De esos, 48 son imprescindibles:
  corregir solo esos da el mismo resultado que corregir los 116, y ninguno sobra.
- **27 grupos.** Un tramo corregido fuera de su grupo puede dar un efecto falso (Maule 154/66 solo deja 21 barras
  en una troncal equivocada). Cada grupo corregido completo da su efecto real, en cualquier orden.
- **Plata por etapa:** después de las etapas 1–3 (13 imprescindibles) ya está el 70–83 % de la plata; después de
  la 5, el 97–99 %.
- **Confianza del valor sugerido:** de los 48, 19 alta, 19 media y 10 baja.
- **No corregir solo los de confianza alta:** deja grupos a medias y sesga el resultado hacia alejar, porque lo que
  acerca suele tener confianza media o baja.

## 5. Recomendación

1. **Método:** referido + misma subestación troncal, **con X**. Es lo que más se acerca a lo vigente, con el ENT y con
   PowerFactory. R casi no cambia el resultado con el ENT, pide un dato menos confiable y con PowerFactory sale peor.
2. **Datos:** pasar a **PowerFactory** como fuente (el modelo del propio Balance), con el ENT en paralelo durante una
   marcha blanca. Da un resultado igual o mejor que el ENT (239 contra 235 barras distintas a PN2604; 88 % de las
   barras igual o a menos de 10 km) y evita revisar los 668 tramos del ENT uno por uno. Detalle en
   [`POWERFACTORY.md`](POWERFACTORY.md).
3. **Revisar una por una las barras con 50 km o más de diferencia** contra PN2604 (hoja "Revisar ≥50 km", 60 barras).
4. **Mientras la fuente siga siendo el ENT:** fichas para los 48 imprescindibles, aplicadas por grupos completos y
   recalculando después de cada etapa. Con PowerFactory, ese plan pasa a ser solo una validación.
5. **Auditabilidad:** en cada proceso, publicar los datos exportados del modelo, la ubicación de cada barra y el camino
   de cada barra.

## 6. Pendientes

- **Decisiones del dueño:**
  - variante (trafo troncal o toda la subestación; X o R) y fuente de datos (ENT o PowerFactory);
  - si se usa radio geográfico como resguardo (requiere coordenadas buenas);
  - confirmar el patrón ×3 de los trafos del ENT;
  - casos #287, #288 y Tap Pulelfu;
  - cuál es Esperanza 23 (probable: La Esperanza 23 de Charrúa).
- **Minuta por completar** (#308): metodología propuesta, tabla de trabajo, revisión de datos y recomendación de fuente.
- **PowerFactory** (#307): revisar la lista ≥50 km; guardar la ubicación de barras como tabla mantenida; separar el
  efecto de la topología del efecto del dato.
- **Coordenadas erróneas** en el conversor (#309).
- **Tramos del ENT a revisar** (#306) y **casos raros** (#305).

## 7. Archivos

- `datos/minimo_camino_powerfactory.xlsx`: tabla de trabajo, lista "Revisar ≥50 km", distancias y PF contra ENT.
- `datos/listado_tramos.xlsx`: el plan de revisión de datos del ENT (Etapas, Grupos, Tramos y Resto).
- `datos/resultados.xlsx`: hoja 13 (métodos contra PN2604 con todas las barras), 14 (plata y distancia) y 16 (zonas).
- `datos/registro_pruebas.sqlite.gz`: las pruebas auditables de corrección del ENT.
- `scripts/powerfactory/correr_todo.sh`: reproduce toda la ruta PowerFactory.
- `presentacion/`: la presentación de 10 láminas.
