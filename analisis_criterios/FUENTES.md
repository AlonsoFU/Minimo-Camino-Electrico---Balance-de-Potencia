# Fuentes y versiones (auditoría 2026-12-03)

Todo el análisis se recalcula desde estos archivos con **`scripts/recalcular_todo.sh`** (base → ENT → PowerFactory y tablas)
y las láminas con cifras con **`presentacion_decision/generar_laminas.py`**. Ninguna cifra se escribe a mano.

| Qué | Archivo | Versión | Estado |
|---|---|---|---|
| Barras y troncal vigente (PN2604) | Balance, hoja 04 | `Balance_2610_def.xlsm` (enero–octubre 2026) | Vigente |
| Precios de nudo | Balance, hoja 03; la fijación es la del mes del balance según la hoja 01 (octubre 2026 → PN2604) | ídem | Vigente |
| MW de inyección y retiro | Balance, hoja 05 (Cons + Perd; Gx y Bfact, sin Tx), solo las filas vigentes en el mes del balance (Mesi ≤ octubre 2026 ≤ Mesf) | ídem | Vigente |
| Ubicación manual de barras en PowerFactory | `datos/ubicacion_manual_powerfactory.csv` | revisada el 2026-12-03 | Vigente |
| Subsistema de cada barra | Base_Potencia, hoja 03 | `Base_Potencia_2610_def.xlsx` | Vigente |
| Cargas y generadores (ubicación en PowerFactory) | Base_Potencia, hojas 01 y 02 | ídem | Vigente |
| Red PowerFactory | CSV del DPL `exportar_red.dpl` | BD BPOT_2610_Def, caso Base SEN | Vigente |
| Red ENT | `Ent2026.xlsx` | `inputs/2025/pre` del repo del Balance; fecha de corte 2025-12-31 | Único disponible (ver nota 1) |
| Troncales (PNCP), coordenadas, zonas | `Barras_PNCP.xlsx`, `conversor_coordenadas_Nodos.xlsx`, `barras Zonas y bloques 1.xlsm` | `inputs/2025/pre` | Únicos disponibles |
| Barras sin Base de Potencia | `revision_subsistemas.csv` | `revision/2025/pre` | Único disponible |
| Valores sugeridos del ENT | `revision/output/homologacion_clasificada.xlsx` | validación ENT–CNE–Infotécnica | Vigente |

**Notas**

1. **ENT al 2025-12-31.** Es la regla del módulo (`fecha_corte` = 31 de diciembre del año anterior). Con esa fecha hay 1.831
   tramos operativos; al 2026-10-31 serían 1.887. PowerFactory, en cambio, es la red de octubre de 2026.
2. **Barras del Balance.** La hoja 04 del Balance 2610 tiene 1.557 barras. Se comparan las 1.412 que tienen resultado en las
   tres fuentes; quedan fuera 145 (67 sin resultado con PowerFactory, 90 sin resultado con el ENT y 3 más solo sin ENT
   corregido), 41 de ellas con MW (1.748 MW, 7,4 % del total; casi todas porque el ENT no las tiene). PowerFactory solo
   tiene resultado para 1.490 barras, que llevan todos los MW salvo 4,7. Hasta el 2026-12-03 la base tenía 1.445 barras de un Balance anterior: faltaban 112 barras
   nuevas (46 con MW, 2.001 MW).
3. **Subsistema.** Con el Base_Potencia 2610 cambian de S2 a S1 seis barras (Central Elec 13/23, Cunco 23/110, Río Toltén
   110, Tap Río Toltén 220). A 40 barras sin Base de Potencia ni revisión se les asigna el subsistema de su troncal PN2604.
4. **Mes del balance.** El balance mensual revisa un solo mes (el del encabezado de la hoja 05: octubre 2026) con el precio
   de nudo de la fijación de ese mes (hoja 01). Por eso los MW son solo los de las filas vigentes en ese mes
   (`Mesi ≤ mes ≤ Mesf`, la misma regla del módulo `modelo_balance`): 7.951 de 10.231 filas sin Tx. Hasta el 2026-12-03 se
   sumaban todas las filas del año, lo que sobrecontaba cerca de 5 %. La regla vive en `config.balance_mes()`.
5. **Tablas antiguas que ya no se usan** (quedan en `datos/` solo como historia): `criterios_con_resistencia_por_barra.csv`,
   `criterios_v2_por_barra.csv`, `diferencias_*.csv`.
