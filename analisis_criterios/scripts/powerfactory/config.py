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


def balance_mes():
    """Hoja 05 del Balance, solo las filas vigentes en el mes del balance (Mesi ≤ mes ≤ Mesf, la misma regla del módulo
    modelo_balance), y la fijación de precio de nudo de ese mes (hoja 01). El año y el mes salen del encabezado de la
    hoja 05. Devuelve (filas, fijación, mes): filas con empresa, barra, mw (Cons + Perd, con signo) y tipo."""
    import warnings

    import pandas as pd
    warnings.filterwarnings('ignore')
    h = pd.read_excel(BALANCE_XLSM, sheet_name='05. BALANCE FÍSICO', header=None)
    mes = pd.Timestamp(2000 + int(h.iloc[0, 6]) % 100, int(h.iloc[1, 6]), 1)
    f = h.iloc[6:][[2, 3, 6, 7, 13, 14]].copy()
    f.columns = ['mesi', 'mesf', 'empresa', 'barra', 'mw', 'tipo']
    f['mw'] = pd.to_numeric(f.mw, errors='coerce').fillna(0)
    mi, mf = pd.to_datetime(f.mesi, errors='coerce'), pd.to_datetime(f.mesf, errors='coerce')
    f = f[(mi <= mes) & (mf >= mes)].drop(columns=['mesi', 'mesf']).reset_index(drop=True)
    h1 = pd.read_excel(BALANCE_XLSM, sheet_name='01. DATOS AÑO', header=None, usecols='H:I').iloc[4:].dropna()
    h1.columns = ['mes', 'fijacion']
    fij = h1[pd.to_datetime(h1.mes, errors='coerce') == mes].fijacion
    if len(fij) != 1:
        raise SystemExit(f'hoja 01 del Balance: no hay una única fijación para {mes:%Y-%m}')
    return f, str(fij.iloc[0]), mes
