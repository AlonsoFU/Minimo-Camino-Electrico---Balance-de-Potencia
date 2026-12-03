# Mínimo camino con la red de PowerFactory

Guía de la ruta PowerFactory (issue #307): por qué, cómo se exportan los datos, cómo se calcula, qué resultados da y qué
queda pendiente. Resultados en `datos/minimo_camino_powerfactory.xlsx`; scripts en `scripts/powerfactory/`.

> **Cifras vigentes:** las de la tabla de trabajo (`LOGICA.md` §2), los CSV de `datos/` y la presentación (recalculadas el 2026-12-03
> con el Balance 2610 def, 1.557 barras; ver [`FUENTES.md`](FUENTES.md)). Las cifras citadas en el texto de las demás
> secciones vienen de corridas anteriores (1.445 barras) y pueden diferir en algunas unidades.

## 1. Por qué

- El ENT tiene 668 tramos cuya X difiere de CNE o Infotécnica, y simplifica la red (una barra por subestación y
  tensión; barras que no tiene se reemplazan por una *sustituta*).
- El modelo PowerFactory del Balance (*BD BPOT*) es el que usa el propio Balance de Potencia: tiene R y X de cada
  línea, uk y pérdidas de cada trafo, y la red en detalle.
- PowerFactory se usa **solo como fuente de datos**. El cálculo se hace afuera, con las mismas reglas que con el ENT, y
  es auditable sin PowerFactory: se publican los CSV exportados, la tabla de ubicación de barras y el camino de cada barra.
- El mínimo camino no usa despacho, flujo, cargas ni tensiones: solo la X (o |Z|) de líneas y trafos y la topología
  (qué está en servicio y qué interruptores están cerrados).

## 2. Exportar los datos (`scripts/powerfactory/exportar_red.dpl`)

1. En PowerFactory, activar el proyecto, el **caso de estudio y el escenario de operación** del período (la topología
   depende de ellos; el despacho no).
2. Crear un objeto DPL (ComDpl) en la carpeta Scripts y pegar el código.
3. En *Basic Options → Input parameters*, crear el parámetro `path` (tipo string) con una carpeta existente, terminada
   en `\` (por ejemplo `C:\Github DiGsilent\Datos\`).
4. Ejecutar. Salen `barras.csv`, `lineas.csv`, `trafos2.csv`, `trafos3.csv`, `acoplamientos.csv`, `cargas.csv`,
   `generadores.csv` e `info.csv` (proyecto y caso de estudio).

Notas de DPL aprendidas: cada instrucción en una sola línea; las funciones no se anidan (`sprintf` dentro de `fopen` falla);
`fopen` lleva 3 argumentos (`fopen(nombre, 'w', numero)`); el tipo de una línea puede ser torre o cable, así que no se leen
parámetros del tipo de línea (R1 y X1 salen de la línea).

**Las barras se identifican por su ruta completa** (`GetFullName`): los nombres se repiten entre subestaciones (11 se
llaman "Single Busbar", con barras "1", "2"…). Las rutas traen el usuario de PowerFactory, por eso los CSV no se suben
al repo.

## 3. Armar la red (`red_pf.py`)

- **Nodos eléctricos:** las barras unidas por acoplamientos cerrados y en servicio se funden en un nodo (31.667 barras →
  4.879 nodos). Los acoplamientos no son tramos; cumplen el papel de la "barra única" del ENT.
- **Tramos:** solo líneas y trafos en servicio, con X (y R) referidas a 220 kV:
  - Líneas: R1 y X1 en Ω × (220 / kV)², divididas por los circuitos en paralelo.
  - Trafos de 2 devanados: x = √(uk² − ur²) con ur = pérdidas / potencia, en % sobre su potencia, llevado a Ω en 220 kV.
  - Trafos de 3 devanados: **tres tramos, uno por par de devanados**, con el uk y las pérdidas del par sobre la menor
    potencia del par. El modelo en estrella da ramas negativas que Dijkstra no admite.
- **Sitio** de cada barra: el `ElmSite` de su ruta (agrupa las subestaciones de cada tensión), o su `ElmSubstat`. Se usa
  la ruta completa del sitio, porque hay sitios homónimos.

## 4. Ubicar cada barra del Balance en la red

Es lo más delicado: los nombres de PowerFactory no son los del Balance. Orden de prioridad:

1. **Topología** (`topo_homolog.py`, dentro de `combinar.py`): se parte de las 50 troncales y se avanza por las líneas y
   trafos del ENT. El otro extremo de cada tramo se busca solo entre los vecinos eléctricos del nodo ya ubicado (misma
   tensión para líneas, la del otro lado para trafos), y entre esos se elige por nombre. Penaliza saltos y nodos ya
   usados. Ubica unas 1.200 barras.
2. **Nombre acotado** (`homolog2.py` + `combinar.py`): si la topología no llega, el nodo por nombre se acepta solo si
   queda a 6 saltos o menos de sus vecinos ya ubicados (o con confianza alta si no tiene vecinos).
3. **Cargas y generadores del Base_Potencia** (`cargas_bp.py`, `generadores_bp.py`, `combinar_cargas.py`): cada carga de
   PowerFactory tiene su barra de facturación (hoja 01); cada generador, su clave (hoja 02), y la clave su barra (hoja 05
   del Balance). Ubican 824 barras y confirman la topología en 528. **No reemplazan la topología**: la barra de
   facturación de una carga no siempre es donde está conectada (El Lince 23 tiene cargas en Mejillones 110). Llenan
   barras sin ubicación (entre ellas la troncal **Cautín 220 = S/E Nueva Temuco**) y corrigen algunas que venían solo
   por nombre.
4. **Filtro de nombres** (`filtro_nombre.py`): se descartan ubicaciones solo por nombre que dejan la troncal a >100 km
   cuando el ENT no (nombres repetidos en otra región: San Pedro, San Vicente, Totoralillo, Juncal, Paso Hondo).
5. **Sustitutas del ENT** (`sustitutas.py`, `ajuste_sustitutas.py`): el ENT no tiene 116 barras y les asigna otra barra
   (otra tensión u otra subestación). En PowerFactory esas barras existen, así que se ubican por su **nombre propio**
   cuando la confianza es alta (47): Antuco 13, Los Olmos, Kallpa, Futuro, T.San Joaquín (la de Coquimbo, no la de
   Santiago; #288)… Más la tabla de ubicación manual revisada
   (`datos/ubicacion_manual_powerfactory.csv`: barra del Balance → barra de PowerFactory, con el motivo de cada una).

Resultado (corrida del 2026-12-03): 1.490 de las 1.557 barras del Balance 2610 con resultado en PowerFactory. Esperanza 23 queda sin ubicar hasta confirmar cuál de las 4 Esperanza es
(probable: La Esperanza 23 de Charrúa).

## 5. Calcular (`minimo_pf.py`)

Mismas reglas que con el ENT: Dijkstra desde cada troncal, paralelos combinados (1/Xeq = Σ 1/Xi, o en complejo para
|Z|), troncales del mismo subsistema (S1/S2), desempate alfabético. Variantes:

- **Referido:** X referida a 220 kV.
- **Ref + trafo troncal:** además, X = 0 en los trafos que tocan la barra troncal.
- **Ref + misma subestación:** además, X = 0 en los trafos del sitio de la troncal.
- Con X o con |Z|. Opcional: radio geográfico (solo troncales a ≤ R km de la barra) o las 3 zonas de
  `barras Zonas y bloques 1.xlsm` (desactivadas por defecto).

Se validó el código de comparación: con los datos del ENT reproduce los números de la tabla clave (422, 341, 248, 245).

## 6. Resultados

**Tabla de trabajo** (`tabla_trabajo.py`; también en `LOGICA.md` §2): ENT actual → corregido y PowerFactory, contra
PN2604, con la diferencia de distancia por barra. Lo principal, sobre 1.412 barras comunes:

| Método (con X) | Distintas a PN2604 | MM$/mes | Troncal más cerca / más lejos que la de PN2604, por más de 50 km |
|---|---|---|---|
| ENT Ref+Sub, actual → corregido | 240 → 263 | 459 → 594 | 21/14 → 33/20 |
| **PowerFactory Ref+Sub** | **242** | **456** | **19/17** |
| PowerFactory Referido | 276 | 526 | 30/17 |
| PowerFactory Actual, sin referir | 212 | 386 | 19/28 |

- Con Ref+Sub, PowerFactory y el ENT actual mueven casi lo mismo (456 y 459 MM$/mes; 242 y 240 barras), pero no son las
  mismas barras: entre sí difieren en 262. El ENT corregido mueve más (594). Sobre todas las barras con resultado en
  PowerFactory (1.490, el 100 % de los MW salvo 4,7), la recomendada mueve 500 MM$/mes en 260 barras.
- PowerFactory Actual, sin referir, es la opción que menos plata mueve (386), pero deja 28 barras a más de 50 km más lejos
  que con PN2604: no referir sigue siendo un error de método.
- El 88 % de las barras queda igual que PN2604 o a menos de 10 km. Cuando la troncal cambia, el 87 % de las veces es por
  una troncal a menos de 100 km (vecinas: Nogales ↔ Quillota, Lagunillas ↔ Hualpén, C.Navia/C.Chena ↔ A.Jahuel).
- Con |Z|, PowerFactory da lo mismo que con X en Referido y mueve más plata en las variantes con troncal (493 contra
  456).

**Casos lejanos** (Δ >100 km contra PN2604; `investigar.py`, `dist_vs_pn.py`):

- PN2604 raros, con 0 MW, que PowerFactory corrige: S.Andrés 154 → Itahue (885 km), Los Ángeles 12 → Quillota, L.Maquis
  66 → Itahue, T.Off Arica y T.Vitor → P.Almonte.
- De PowerFactory (y también del ENT): Kallpa, Jadresic 220/500 y Cumbres 500 → Cardones, unos 125 km más lejos que con
  PN2604 (D.Almagro); ~3 MM$/mes. Con radio de 200 km quedan en D.Almagro.
- Coordenadas malas en el conversor (la asignación está bien): S.Codegua, Tap Loma Alta, Sol del Desierto, Los Ángeles 44
  → #309.

**Lista de trabajo** (`revisar_50.py`): hoja "Revisar ≥50 km", 67 barras con 50 km o más de diferencia contra PN2604
(PowerFactory o ENT), para revisar una por una.

**PowerFactory contra ENT, mismo método** (`margen_pf.py`, `../referido/margen_ent.py`, `pf_vs_ent.py`; detalle en
`datos/pf_vs_ent.csv` y hoja "PF vs ENT (causa)"). Con Ref + subestación (X) las dos fuentes asignan distinta troncal a
262 barras (422 MM$/mes); contra el ENT corregido, a 195 (339). Causa de las 262:

| Causa | Barras | MM$/mes | % de la plata |
|---|---|---|---|
| Dato del ENT: al corregirlo coincide con PowerFactory | 118 | 200 | 47 % |
| Casi empate entre las dos troncales en disputa (margen < 5 %) | 43 | 19 | 4 % |
| Ubicación en PowerFactory no confirmada por topología (incluye las manuales) | 25 | 44 | 10 % |
| El ENT no tiene la barra (usa una sustituta) | 13 | 27 | 6 % |
| Sin explicar: revisar | 63 | 133 | 31 % |

- "Casi empate" cuenta solo si la troncal de la otra fuente es la segunda de esta fuente, con menos de 5 % de margen. Una
  versión anterior contaba cualquier barra con margen bajo (94 barras, 35 %) y concluía que la diferencia era "sobre todo
  dato, no topología": esa conclusión se retira.
- Cerca de la mitad de la plata es dato del ENT. Un tercio queda sin explicar y ahí puede haber diferencias de topología
  entre las dos redes (el ENT es la red al 2025-12-31; PowerFactory, la de octubre de 2026).
- Caso mayor, Santiago oriente: el trafo Los Almendros 220/110 tiene 38,0 Ω en el ENT (el patrón ×3), 12,7 Ω en la
  validación y 12,7 Ω en PowerFactory. Con el valor corregido, La Reina, Apoquindo, Los Dominicos, A. de Córdova y Andes
  dejan C.Navia y pasan a A.Jahuel, igual que con PowerFactory (Vitacura también deja C.Navia: A.Jahuel con el ENT
  corregido, Polpaico con PowerFactory, casi empate). Para `SUM_CHILECTRA_R_C` son +107 MM$/mes con PowerFactory.
- **Casi empates** (margen < 5 % entre la primera y la segunda troncal): 30 % de las barras con PowerFactory (22 % de los
  MW) y 47 % con el ENT (43 % de los MW). En esas barras un cambio menor de un dato cambia la troncal.
- Sin explicar (63), las mayores: San Bernardo 13 y Malloco 13 (PowerFactory = PN2604 = C.Chena; ENT = A.Jahuel); Altonorte
  110 y Capricornio 110 (PowerFactory = PN2604 = Atacama; ENT = O'Higgins o Laberinto); P.Alto 13, Alto Maipo 110, Costanera
  12 y Queltehues 12 (PowerFactory A.Jahuel, ENT C.Navia, PN2604 C.Chena); Domeyko 220, OGP1 220 y Escondida 220
  (PowerFactory Laberinto; ENT = PN2604 = O'Higgins). Recinto 13/33: el ENT las deja en O'Higgins (norte) y PowerFactory en
  Charrúa; revisar el nodo del ENT de esa barra.

**Estado de los interruptores** (`sensibilidad_interruptores.py`, `datos/sensibilidad_interruptores_pf.csv`). La red
exportada respeta los interruptores abiertos del caso de estudio (1.083 abiertos en servicio); el ENT trata todo tramo
operativo como cerrado. Dos pruebas con Ref + subestación (X):

| Prueba | Barras que cambian de troncal | MM$/mes | Contra PN2604 (antes → después) |
|---|---|---|---|
| Reconectar las instalaciones aisladas (226 interruptores, sin crear mallas) | 0 | 0 | 500 → 500 |
| Cerrar todos los interruptores abiertos (cota extrema) | 109 | 400 | 500 → 869 |

- Reconectar las islas no cambia ninguna barra ya ubicada: solo da resultado a 4 barras más.
- Cerrar todo aleja a PowerFactory de PN2604: de las 109 que cambian, 78 coincidían con PN2604 y después solo 12. El estado
  real de los interruptores importa, y PN2604 lo refleja mejor que una red toda cerrada.
- Varias diferencias "sin explicar" con el ENT vienen de aquí: San Bernardo 13, Malloco 13 y Altonorte 110 pasan a la
  troncal del ENT al cerrar todo (31 de las 109 quedan igual al ENT).

**Plata: de dónde sale y cómo leerla.** MW por barra de la hoja 05 del Balance 2610 def (Cons + Perd; inyección Gx y retiro
Bfact en valor absoluto, sin Tx), solo las filas vigentes en el mes del balance (octubre 2026: `Mesi ≤ mes ≤ Mesf`);
precios de nudo de la fijación de ese mes según la hoja 01 (PN2604, hoja 03). Hasta el 2026-12-02 los MW venían de una
tabla guardada con un Balance anterior (~1 % de diferencia); `minimo_pf.py` ahora los lee del Balance. Tres miradas:
- *Plata movida* (tabla de trabajo): Σ |Δ precio| × MW, sin signo. Total comparado: 182.890 MM$/mes.
- *Por lado* (`plata_lados.py`, `datos/plata_por_lado.csv`): inyecciones reciben más o menos, retiros pagan más o menos. Con
  PowerFactory Ref+Sub X la generación recibe 8 MM$/mes menos en neto y los retiros pagan 119 menos; con el cálculo actual
  y el ENT, la generación recibe 218 más y los retiros pagan 212 más.
- *Nivel del precio* (`precio_medio.py`, `datos/precio_medio_por_opcion.csv`): promedio simple y ponderado por MW.

**Efecto por empresa** (`por_empresa.py`, `datos/efecto_por_empresa.csv`): Δ precio de nudo de la barra × MW de cada fila de
la hoja 05 (inyección y retiro, sin Tx). Con PowerFactory Ref+Sub X, 51 empresas cambian más de 0,5 MM$/mes (31 mejoran,
20 empeoran); con el cálculo actual y el ENT, 100. Es una primera estimación: no pasa por la reliquidación del Balance.

**Barras sin resultado con PowerFactory** (`sin_ubicar.py`, `datos/barras_sin_ubicar_powerfactory.xlsx`): 66 (15 con MW,
243 MW). La lista trae el candidato por nombre y la troncal que daría: si coincide con PN2604 (La Higuera, Guardiamarina),
la ubicación es casi segura; si da una troncal de otra zona (Totoral CMP, San Pedro, Esperanza), es un homónimo.

## 7. Reproducir

```bash
cd analisis_criterios/scripts/powerfactory
PF_EXPORT_DIR=<carpeta con los CSV del DPL> \
PF_BASE_POTENCIA=<Base_Potencia_AAMM_def.xlsx> PF_BALANCE=<Balance_AAMM_def.xlsm> \
PF_WORK=<carpeta de trabajo> bash correr_todo.sh
```

Las rutas por defecto están en `config.py`. Los `.pkl` intermedios quedan en la carpeta de trabajo; los Excel de
resultados se escriben en `datos/`. Los scripts de la primera exportación (desde el Administrador de datos) quedaron en
`scripts/powerfactory/anterior/`.

## 8. Pendiente

- Confirmar Esperanza 23 (¿La Esperanza 23 de Charrúa?).
- Revisar la lista ≥50 km: 41 ya tienen motivo (solo el ENT difiere, casi empate, PN2604 la asigna lejos, coordenada);
  quedan 26 por revisar una a una.
- Corregir las coordenadas del conversor (#309).
- Decidir si se usa radio geográfico (sirve solo con coordenadas buenas).
- Ubicar las 67 barras que siguen sin resultado (2 con MW: C.Renaico 23 y Esperanza 23) y revisar las 63 diferencias con
  el ENT sin explicar. Barras por revisar (Esperanza 23, Tap Pulelfu, Recinto, ubicaciones manuales): #311.
- Decidir si el mínimo camino usa el estado de interruptores del caso de estudio o la red cerrada: #312.
- Guardar la ubicación de barras como tabla mantenida (tipo `alias_barras.csv`) e incorporar PowerFactory como fuente en
  el módulo `minimo_camino` del Balance, después de una marcha blanca en paralelo con el ENT.
