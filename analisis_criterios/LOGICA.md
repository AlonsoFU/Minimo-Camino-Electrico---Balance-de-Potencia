# Mínimo camino eléctrico: resumen

Estado al 2026-11-30. Ruta PowerFactory: [`POWERFACTORY.md`](POWERFACTORY.md). Bitácora detallada: `docs/HANDOFF.md`.

> **Cifras vigentes:** las de la tabla de trabajo de §2, los CSV de `datos/` y la presentación (recalculadas el 2026-12-03
> con el Balance 2610 def, 1.557 barras; ver [`FUENTES.md`](FUENTES.md)). Las cifras citadas en el texto de las demás
> secciones vienen de corridas anteriores (1.445 barras) y pueden diferir en algunas unidades.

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
| Referido, \|Z\| (R y X) | 341 → 379 | 183 | 612 → 932 | 100/200 → 103/214 | 93 → 98 |
| **Referido + subestación troncal, X** | 248–262 → 277–279 | 183 | 488–554 → 632–633 | 59–67/140–146 → 104–106/112 | 80–86 → 83 |
| Referido + subestación troncal, \|Z\| (R y X) | 245–257 → 275–279 | 167 | 508–555 → 670–672 | 85–93/132–136 → 104–108/108 | 82–86 → 84 |

- Rango de "subestación troncal": de anular solo el trafo que toca la barra troncal a anular toda la subestación.
- MM$/mes = Σ |Δ precio| × MW de inyección y retiro de las barras distintas a PN2604.
- "Más cerca / más lejos" se cuenta solo entre las barras distintas a PN2604.

**Tabla de trabajo: todos los métodos, con ENT (actual → corregido) y con PowerFactory, contra PN2604**
(1.393 barras con resultado en las tres fuentes, de las 1.557 del Balance 2610 def; desde
`datos/resultados_por_barra.csv`; hoja "Tabla de trabajo" de `datos/minimo_camino_powerfactory.xlsx`). Recalculada el
2026-12-03 con todo desde el Balance vigente: ver [`FUENTES.md`](FUENTES.md).

| Fuente de datos | Método | Magnitud | Barras con troncal distinta a PN2604 | MM$/mes movidos (Σ \|Δ precio\| × MW, sin signo) | Troncal más cerca / más lejos que la de PN2604, por más de 5 km | Troncal más cerca / más lejos que la de PN2604, por más de 50 km | Barras a >100 km de su troncal |
|---|---|---|---|---|---|---|---|
| PN2604 (vigente) | — | — | — | — | — | — | 79 |
| ENT (actual → corregido) | Actual, sin referir | X | 412 → 509 | 895 → 1204 | 55/304 → 60/390 | 17/117 → 30/158 | 160 → 153 |
| ENT (actual → corregido) | Referido | X | 322 → 380 | 613 → 789 | 92/184 → 98/216 | 28/26 → 31/50 | 83 → 82 |
| ENT (actual → corregido) | Referido | \|Z\| | 322 → 362 | 563 → 843 | 94/182 → 96/200 | 28/23 → 31/51 | 80 → 84 |
| ENT (actual → corregido) | Ref + trafo troncal | X | 249 → 261 | 506 → 602 | 64/132 → 100/96 | 29/15 → 33/17 | 75 → 73 |
| ENT (actual → corregido) | Ref + trafo troncal | \|Z\| | 236 → 262 | 507 → 602 | 87/116 → 102/93 | 29/16 → 33/14 | 73 → 73 |
| ENT (actual → corregido) | Ref + subestación | X | 238 → 259 | 459 → 602 | 56/129 → 98/96 | 21/12 → 33/17 | 72 → 73 |
| ENT (actual → corregido) | Ref + subestación | \|Z\| | 227 → 258 | 479 → 600 | 79/115 → 98/93 | 21/15 → 33/14 | 72 → 73 |
| PowerFactory | Actual, sin referir | X | 206 | 379 | 67/110 | 19/25 | 81 |
| PowerFactory | Referido | X | 270 | 535 | 120/98 | 30/13 | 75 |
| PowerFactory | Referido | \|Z\| | 270 | 535 | 120/98 | 30/13 | 75 |
| PowerFactory | Ref + trafo troncal | X | 236 | 466 | 84/104 | 19/14 | 75 |
| PowerFactory | Ref + trafo troncal | \|Z\| | 273 | 503 | 116/102 | 31/13 | 75 |
| **PowerFactory** | **Ref + subestación** | **X** | **238** | **467** | **84/104** | **19/14** | **75** |
| PowerFactory | Ref + subestación | \|Z\| | 275 | 504 | 116/102 | 31/13 | 75 |

Cómo leerla:
- **Filas del ENT, "a → b":** resultado con los datos actuales del ENT → con los datos corregidos (los tramos que difieren
  de CNE o Infotécnica, al valor sugerido de la validación).
- **X** = solo reactancia; **|Z|** = impedancia, con R y X.
- **MM$/mes movidos:** Σ |Δ precio de nudo| × MW de inyección y retiro (hoja 05 del Balance 2610 def, sin Tx; precios PN2604)
  de las barras con troncal distinta a PN2604. Es en valor
  absoluto: mide cuánta plata cambia de precio, no si sube o baja.
- **Más cerca / más lejos:** entre las barras distintas, cuántas quedan con una troncal más cerca (o más lejos) de la barra que
  la de PN2604, por más de 5 km; la columna siguiente cuenta solo las de más de 50 km.
- **Barras a >100 km de su troncal:** distancia en línea recta entre la barra y la troncal que le asigna el método, sobre
  todas las barras (también PN2604 tiene 75).

Lo que muestra:
- **Método actual con datos de PowerFactory: solo 206 barras distintas a PN2604** (407 con el ENT). Buena parte de la
  diferencia del código actual con PN2604 viene de los datos del ENT, no del método.
- Corregir el ENT con los valores sugeridos aleja todos los métodos de PN2604 (PN2604 se calculó con datos viejos).
- Trafo troncal y misma subestación dan casi lo mismo.
- Con PowerFactory, |Z| da igual que X en Referido (mandan los trafos, con R/X ≈ 0,02) y peor en TT y Sub (al anular los
  trafos pesan las líneas, con R/X ≈ 0,26).
- Las barras con Δ de 50 km o más se revisan una por una: hoja "Revisar ≥50 km".

**Qué decir:**
- Referir y unir la subestación troncal es lo que más acerca el resultado a lo vigente: unas 250 barras distintas,
  contra 422 del código actual.
- Con el método actual, corregir los datos aleja el resultado de PN2604 (+102 barras). Con el método nuevo, apenas
  lo mueve (+20 a 30): el método nuevo es más estable frente a los datos.
- X o |Z| da casi lo mismo. Con |Z| hay que confirmar también la R de cada tramo, que es menos confiable: la R de CNE e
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
| 4 | Aconcagua (Calera–S.Rafael) | 20 | 14 | 3–13 | 1–9 | 6–22 | Con X aleja, con \|Z\| acerca |
| 4 | Melipilla, Atacama, Dichas 220, Fopaco y Turibe | 26 | 20–22 | 13–20 | 0–3 | 19–57 | Acerca; con \|Z\| pesa Fopaco (aleja 3 barras) |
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
   PowerFactory. |Z| casi no cambia el resultado con el ENT, pide la R (un dato menos confiable) y con PowerFactory sale peor.
2. **Datos:** pasar a **PowerFactory** como fuente (el modelo del propio Balance), con el ENT en paralelo durante una
   marcha blanca. Da un resultado igual o mejor que el ENT (239 contra 235 barras distintas a PN2604; 88 % de las
   barras igual o a menos de 10 km) y evita revisar los 668 tramos del ENT uno por uno. Detalle en
   [`POWERFACTORY.md`](POWERFACTORY.md).
3. **Revisar una por una las barras con 50 km o más de diferencia** contra PN2604 (hoja "Revisar ≥50 km", 63 barras).
4. **Mientras la fuente siga siendo el ENT:** fichas para los 48 imprescindibles, aplicadas por grupos completos y
   recalculando después de cada etapa. Con PowerFactory, ese plan pasa a ser solo una validación.
5. **Auditabilidad:** en cada proceso, publicar los datos exportados del modelo, la ubicación de cada barra y el camino
   de cada barra.

## 6. Pendientes

- **Decisiones del dueño:**
  - variante (trafo troncal o toda la subestación; X o |Z|) y fuente de datos (ENT o PowerFactory);
  - si se usa radio geográfico como resguardo (requiere coordenadas buenas);
  - confirmar el patrón ×3 de los trafos del ENT;
  - casos #287, #288 y Tap Pulelfu;
  - cuál es Esperanza 23 (probable: La Esperanza 23 de Charrúa).
- **Minuta por completar** (#308): metodología propuesta, tabla de trabajo, revisión de datos y recomendación de fuente.
- **PowerFactory** (#307): revisar las 24 barras ≥50 km sin motivo; guardar la ubicación de barras como tabla mantenida.
  - Confirmar la ubicación de las 104 barras sin resultado con PowerFactory (28 con MW, 703 MW; lista con candidato por
    nombre en `datos/barras_sin_ubicar_powerfactory.xlsx`). Mientras tanto, para esas barras vale el resultado del ENT.
  - PowerFactory contra ENT (mismo método, 257 barras, 428 MM$/mes): 49 % de la plata es dato del ENT (al corregirlo
    coincide con PowerFactory; caso mayor: trafo Los Almendros 220/110, ×3 en el ENT), 5 % son casi empates entre las dos
    troncales en disputa (< 5 % de margen), 14 % ubicación de la barra (22 sin confirmar por topología en PowerFactory, 13
    que el ENT no tiene) y 32 % (63 barras, 138 MM$/mes) queda sin explicar: ahí puede haber diferencias de topología.
    Detalle en `POWERFACTORY.md` §6 y `datos/pf_vs_ent.csv`.
  - Casi empates: 30 % de las barras con PowerFactory y 47 % con el ENT (`datos/margen_pf.csv`, `datos/margen_ent.csv`).
- **Efecto por empresa** (primera estimación a precio de nudo, sin reliquidación del Balance): `datos/efecto_por_empresa.csv`
  (`scripts/powerfactory/por_empresa.py`). Falta llevarlo al Balance completo.
- **Coordenadas erróneas** en el conversor (#309).
- **Tramos del ENT a revisar** (#306) y **casos raros** (#305).

## 7. Archivos

- `datos/minimo_camino_powerfactory.xlsx`: tabla de trabajo, lista "Revisar ≥50 km", distancias y PF contra ENT.
- `datos/listado_tramos.xlsx`: el plan de revisión de datos del ENT (Etapas, Grupos, Tramos y Resto).
- `datos/resultados.xlsx`: hoja 13 (métodos contra PN2604 con todas las barras), 14 (plata y distancia) y 16 (zonas).
- `datos/registro_pruebas.sqlite.gz`: las pruebas auditables de corrección del ENT.
- `scripts/powerfactory/correr_todo.sh`: reproduce toda la ruta PowerFactory.
- `presentacion/`: la presentación de 10 láminas.
