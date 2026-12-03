#!/usr/bin/env bash
# Recalcula TODO desde el Balance vigente, en orden. Correrlo completo cada vez que cambie el Balance, el Base_Potencia
# o el modelo PowerFactory: así ninguna tabla ni lámina queda con datos de un Balance anterior.
#   PF_BALANCE, PF_BASE_POTENCIA, PF_EXPORT_DIR y PF_WORK: ver powerfactory/config.py y powerfactory/correr_todo.sh.
set -euo pipefail
cd "$(dirname "$0")"
echo "### 1/3 base: barras, PN2604, precios, MW y subsistemas del Balance"; python3 base/actualizar_base.py
echo "### 2/3 ENT: todos los métodos, datos actuales y corregidos";            bash referido/regenerar_ent.sh
echo "### 3/3 PowerFactory y tablas";                                           bash powerfactory/correr_todo.sh
