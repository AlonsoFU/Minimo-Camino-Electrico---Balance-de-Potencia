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
(1.412 barras con resultado en las tres fuentes, de las 1.557 del Balance 2610 def; desde
`datos/resultados_por_barra.csv`; hoja "Tabla de trabajo" de `datos/minimo_camino_powerfactory.xlsx`). Recalculada el
2026-12-03 con todo desde el Balance vigente: ver [`FUENTES.md`](FUENTES.md).

| Fuente de datos | Método | Magnitud | Barras con troncal distinta a PN2604 | MM$/mes movidos (Σ \|Δ precio\| × MW, sin signo) | Troncal más cerca / más lejos que la de PN2604 | Troncal más cerca / más lejos que la de PN2604, por más de 50 km | Barras a >100 km de su troncal |
|---|---|---|---|---|---|---|---|
| PN2604 (vigente) | — | — | — | — | — | — | 79 |
| ENT (actual → corregido) | Actual, sin referir | X | 416 → 514 | 890 → 1187 | 58/358 → 68/446 | 17/121 → 30/163 | 164 → 158 |
| ENT (actual → corregido) | Referido | X | 328 → 386 | 618 → 791 | 104/224 → 117/269 | 28/31 → 31/55 | 88 → 87 |
| ENT (actual → corregido) | Referido | \|Z\| | 328 → 367 | 570 → 843 | 106/222 → 115/252 | 28/28 → 31/55 | 85 → 88 |
| ENT (actual → corregido) | Ref + trafo troncal | X | 253 → 265 | 524 → 595 | 70/183 → 111/154 | 29/19 → 33/20 | 79 → 76 |
| ENT (actual → corregido) | Ref + trafo troncal | \|Z\| | 242 → 265 | 524 → 595 | 92/150 → 115/150 | 29/21 → 33/16 | 78 → 75 |
| ENT (actual → corregido) | Ref + subestación | X | 240 → 263 | 459 → 594 | 62/178 → 109/154 | 21/14 → 33/20 | 74 → 76 |
| ENT (actual → corregido) | Ref + subestación | \|Z\| | 231 → 261 | 478 → 593 | 84/147 → 111/150 | 21/18 → 33/16 | 75 → 75 |
| PowerFactory | Actual, sin referir | X | 212 | 386 | 75/137 | 19/28 | 84 |
| PowerFactory | Referido | X | 276 | 526 | 144/132 | 30/17 | 79 |
| PowerFactory | Referido | \|Z\| | 276 | 526 | 144/132 | 30/17 | 79 |
| PowerFactory | Ref + trafo troncal | X | 240 | 456 | 106/134 | 19/17 | 78 |
| PowerFactory | Ref + trafo troncal | \|Z\| | 278 | 493 | 140/138 | 31/17 | 79 |
| **PowerFactory** | **Ref + subestación** | **X** | **242** | **456** | **106/136** | **19/17** | **78** |
| PowerFactory | Ref + subestación | \|Z\| | 280 | 493 | 140/140 | 31/17 | 79 |

Cómo leerla:
- **Filas del ENT, "a → b":** resultado con los datos actuales del ENT → con los datos corregidos (los tramos que difieren
  de CNE o Infotécnica, al valor sugerido de la validación).
- **X** = solo reactancia; **|Z|** = impedancia, con R y X.
- **MM$/mes movidos:** Σ |Δ precio de nudo| × MW de inyección y retiro (hoja 05 del Balance 2610 def, filas vigentes en octubre 2026, sin Tx; precios PN2604)
  de las barras con troncal distinta a PN2604. Es en valor
  absoluto: mide cuánta plata cambia de precio, no si sube o baja.
- **Más cerca / más lejos:** entre las barras distintas, cuántas quedan con una troncal más cerca (o más lejos) de la barra que
  la de PN2604 (las dos suman las barras distintas); la columna siguiente cuenta solo las de más de 50 km.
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
3. **Revisar una por una las barras con 50 km o más de diferencia** contra PN2604 (hoja "Revisar ≥50 km", 67 barras).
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
- **PowerFactory** (#307): revisar las 26 barras ≥50 km sin motivo; guardar la ubicación de barras como tabla mantenida.
  - Barras sin resultado con PowerFactory: quedan 67 de 1.557, solo 2 con MW (C.Renaico 23 y Esperanza 23, 4,7 MW). El
    2026-12-03 se ubicaron a mano 38 (27 con MW, 672 MW): `datos/ubicacion_manual_powerfactory.csv`, con el motivo de cada
    una. De esas 38, 29 quedan con la misma troncal que PN2604 y 9 con otra (24 MM$/mes; la mayor, PE Renaico 220: Charrúa
    en vez de Temuco). Lista de las que faltan: `datos/barras_sin_ubicar_powerfactory.xlsx`.
  - PowerFactory contra ENT (mismo método, 262 barras, 422 MM$/mes): 47 % de la plata es dato del ENT (al corregirlo
    coincide con PowerFactory; caso mayor: trafo Los Almendros 220/110, ×3 en el ENT), 4 % son casi empates entre las dos
    troncales en disputa (< 5 % de margen), 17 % ubicación de la barra (25 sin confirmar por topología en PowerFactory, 13
    que el ENT no tiene) y 31 % (63 barras, 133 MM$/mes) queda sin explicar. Detalle en `POWERFACTORY.md` §6 y
    `datos/pf_vs_ent.csv`.
  - Estado de los interruptores: PowerFactory respeta los interruptores abiertos del caso de estudio; el ENT trata todo
    tramo como cerrado. Varias de las diferencias sin explicar vienen de ahí (San Bernardo 13, Malloco 13, Altonorte 110).
    Prueba en `datos/sensibilidad_interruptores_pf.csv` (`POWERFACTORY.md` §6). Por decidir: #312.
  - Barras por revisar (Esperanza 23, Tap Pulelfu, Recinto, ubicaciones manuales): #311.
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
