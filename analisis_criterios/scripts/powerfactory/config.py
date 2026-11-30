"""Rutas de la ruta PowerFactory. Todo se puede cambiar con variables de entorno, sin tocar los scripts."""
import os
from pathlib import Path
REPO = Path(os.environ.get('PF_REPO', '/home/user/Minimo-Camino-Electrico---Balance-de-Potencia'))
DATOS = REPO / 'analisis_criterios' / 'datos'
BALANCE_REPO = Path(os.environ.get('PF_BALANCE_REPO', '/home/user/balance-de-potencia-anual'))
INSUMOS = BALANCE_REPO / 'data' / 'minimo_camino' / 'inputs' / '2025' / 'pre'                 # Ent2026, coordenadas, zonas
EXPORT_DIR = Path(os.environ.get('PF_EXPORT_DIR', '/root/.claude/uploads/aef6561c-d05e-5d6f-b069-1de59162b42e'))   # CSV del DPL
BASE_POT = os.environ.get('PF_BASE_POTENCIA', str(EXPORT_DIR / '6ccbeafd-Base_Potencia_2610_def.xlsx'))          # mismo período que el modelo
BALANCE_XLSM = os.environ.get('PF_BALANCE', str(EXPORT_DIR / 'a1dcead4-Balance_2610_def.xlsm'))                  # hoja 05: clave → barra
REGISTRO = os.environ.get('PF_REGISTRO', 'registro_pruebas.sqlite')   # descomprimido de datos/registro_pruebas.sqlite.gz
