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

**Tabla de trabajo: todas las metodologías, con ENT (actual → corregido) y con PowerFactory, contra PN2604**
(1376 barras con resultado en las tres fuentes; desde `datos/resultados_por_barra.csv`; hoja "Tabla de trabajo" de
`datos/minimo_camino_powerfactory.xlsx`). Δ = km a la troncal del método − km a la de PN2604.

| Método | Datos | Distintas a PN2604 | Cambian al corregir (mismo método) | MM$/mes | Más cerca / más lejos | >100 km | Δ 50–100 km cerca / lejos | Δ >100 km cerca / lejos |
|---|---|---|---|---|---|---|---|---|
| PN2604 | — | 0 | — | 0 | — | 75 | — | — |
| Actual, sin referir | ENT actual → corregido | 407 → 502 | 206 | 908 → 1218 | 53/307 → 58/392 | 159 → 152 | 9/52 → 22/100 | 6/68 → 6/60 |
| Referido, X | ENT actual → corregido | 319 → 374 | 164 | 623 → 800 | 90/188 → 96/218 | 82 → 81 | 20/21 → 23/43 | 6/8 → 6/9 |
| Referido, R | ENT actual → corregido | 319 → 356 | 173 | 573 → 854 | 92/186 → 94/202 | 79 → 83 | 20/18 → 23/45 | 6/8 → 6/8 |
| Ref + trafo troncal, X | ENT actual → corregido | 246 → 259 | 170 | 515 → 613 | 62/136 → 98/101 | 74 → 72 | 21/10 → 25/12 | 6/8 → 6/8 |
| Ref + trafo troncal, R | ENT actual → corregido | 234 → 260 | 155 | 516 → 613 | 85/121 → 100/98 | 72 → 72 | 21/11 → 25/9 | 6/8 → 6/8 |
| Ref + subestación, X | ENT actual → corregido | 235 → 257 | 173 | 468 → 612 | 54/133 → 96/101 | 71 → 72 | 13/7 → 25/12 | 6/8 → 6/8 |
| Ref + subestación, R | ENT actual → corregido | 225 → 256 | 158 | 488 → 610 | 77/120 → 96/98 | 71 → 72 | 13/10 → 25/9 | 6/8 → 6/8 |
| Actual, sin referir | PowerFactory | 206 | — | 379 | 64/114 | 79 | 11/27 | 5/0 |
| Referido, X | PowerFactory | 270 | — | 557 | 116/103 | 72 | 21/11 | 5/4 |
| Referido, R | PowerFactory | 270 | — | 557 | 116/103 | 72 | 21/11 | 5/4 |
| Ref + trafo troncal, X | PowerFactory | 237 | — | 487 | 80/109 | 73 | 10/13 | 5/4 |
| Ref + trafo troncal, R | PowerFactory | 273 | — | 524 | 112/106 | 72 | 22/11 | 5/4 |
| **Ref + subestación, X** | **PowerFactory** | **239** | **—** | **487** | **80/109** | **73** | **10/13** | **5/4** |
| Ref + subestación, R | PowerFactory | 275 | — | 525 | 112/106 | 72 | 22/11 | 5/4 |

- **Método actual con datos de PowerFactory: solo 206 barras distintas a PN2604** (407 con el ENT). Buena parte de la
  diferencia del código actual con PN2604 viene de los datos del ENT, no del método.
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
