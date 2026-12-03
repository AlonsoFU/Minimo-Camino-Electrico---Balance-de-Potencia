#!/usr/bin/env bash
# Corre toda la ruta PowerFactory en una carpeta de trabajo (los .pkl intermedios quedan ahí, no en el repo).
# Uso: PF_EXPORT_DIR=<carpeta con los CSV del DPL> PF_BASE_POTENCIA=<Base_Potencia.xlsx> PF_BALANCE=<Balance.xlsm> \
#      PF_WORK=<carpeta de trabajo> bash correr_todo.sh
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"
WORK="${PF_WORK:-$AQUI/../../../.trabajo_pf}"
mkdir -p "$WORK" && cp "$AQUI"/*.py "$WORK"/ && cd "$WORK"
[ -f registro_pruebas.sqlite ] || gunzip -c "$AQUI/../../datos/registro_pruebas.sqlite.gz" > registro_pruebas.sqlite
paso() { echo "== $1"; python3 "$1"; }
paso red_pf.py            # red: barras, acoplamientos, líneas y trafos
paso homolog2.py          # ubicación por nombre (candidatos)
paso combinar.py          # ubicación por topología + nombre acotado (corre topo_homolog.py adentro)
cp ubicacion_final.pkl ubicacion_sin_cargas.pkl
paso cargas_bp.py         # cargas del Base_Potencia → barra de facturación
paso generadores_bp.py    # generadores del Base_Potencia → clave → barra (hoja 05 del Balance)
paso combinar_cargas.py   # suma cargas y generadores (sin reemplazar la topología)
paso filtro_nombre.py     # descarta nombres repetidos en otra región
paso sustitutas.py        # barras con sustituta del ENT
paso ajuste_sustitutas.py # nombre propio en PF y ajustes manuales
paso minimo_pf.py         # mínimo camino en las variantes (X / |Z|; referido, trafo troncal, misma subestación)
paso guardar_por_barra.py # troncal de PowerFactory por barra → datos/resultados_por_barra.csv (lo leen los pasos siguientes)
paso revision_pf.py       # PF contra ENT, barra por barra
paso distancia.py         # distancia geográfica y radio
paso dist_vs_pn.py        # diferencia de distancia contra PN2604
paso margen_pf.py         # margen de cada barra (casi empates) → datos/margen_pf.csv
paso revisar_50.py        # lista de revisión ≥50 km
paso tabla_trabajo.py     # tabla de trabajo (ENT actual → corregido y PF)
paso excel_pf.py          # libro minimo_camino_powerfactory.xlsx
paso excel_extra.py       # hojas Tabla de trabajo, Revisar ≥50 km y distancias
paso pf_vs_ent.py         # por qué difieren PowerFactory y ENT (necesita datos/margen_ent.csv de referido/margen_ent.py)
paso sin_ubicar.py          # barras sin resultado con PowerFactory → datos/barras_sin_ubicar_powerfactory.xlsx
paso por_empresa.py         # efecto por empresa a precio de nudo → datos/efecto_por_empresa.csv
paso precio_medio.py        # nivel del precio de nudo por opción → datos/precio_medio_por_opcion.csv
paso plata_lados.py         # plata por lado (inyecciones reciben, retiros pagan) → datos/plata_por_lado.csv
