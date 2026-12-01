#!/usr/bin/env bash
# Regenera el motor del ENT desde los insumos del repo del Balance y guarda la matriz completa por barra
# (Actual, Referido, Ref+TT, Ref+Sub; X y |Z|; datos actuales y corregidos) en datos/resultados_por_barra.csv.
# Los intermedios (.pkl) van a la carpeta de trabajo fija de los scripts (OUT en banco.py).
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p /tmp/claude-0/-home-user/aef6561c-d05e-5d6f-b069-1de59162b42e/scratchpad/c3
for f in banco.py con_r.py subest_niveles.py decisivos.py matriz_ent.py margen_ent.py; do echo "== $f"; python3 "$f" > /dev/null; done
