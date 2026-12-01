"""Lista de trabajo: barras del Balance sin resultado con PowerFactory (sin ubicar en la red, o ubicadas solo por nombre y
descartadas por los filtros), con el candidato por nombre para que el dueño confirme la ubicación. Escribe
datos/barras_sin_ubicar_powerfactory.xlsx."""
import re

import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font, PatternFill

from config import DATOS

exec(open('minimo_pf.py').read().split("\nif __name__ == '__main__'")[0])   # red, troncales y subsistemas

R = pd.read_csv(DATOS / 'resultados_por_barra.csv', index_col='barra', encoding='utf-8-sig')
s = R[R['PF Ref+Sub X'].isna()].assign(mw=R['MW iny+ret'].fillna(0)).sort_values('mw', ascending=False)


def corto(n):
    """Sitio / barra, sin la ruta completa (la ruta trae el usuario de PowerFactory)."""
    if not isinstance(n, str):
        return ''
    p = n.split('\\')
    return re.sub(r'\.Elm\w+', '', p[-2]) + ' / ' + re.sub(r'\.Elm\w+', '', p[-1])


L = pd.DataFrame({
    'Barra': s.index, 'MW iny+ret': s.mw.round(1).values, 'Troncal PN2604': s.PN2604.values,
    'Troncal con ENT (Ref+Sub X)': s['ENT Ref+Sub X'].values,
    'Por qué no se usó': s['Ubicación en PF (cómo)'].fillna('sin ubicar').values,
    'Candidato por nombre en PowerFactory': [corto(H.nodo.get(b)) for b in s.index],
    'Puntaje del nombre (0 a 1)': [H.puntaje.get(b) for b in s.index]})
# qué troncal daría PowerFactory si la barra estuviera en el candidato (distancias de margen_pf.py)
dist = pd.read_pickle('dist_pf_ms.pkl'); _barras = set(BAR.k)


def con_candidato(b):
    n = H.nodo.get(b)
    if not isinstance(n, str):
        return ''
    n = raiz(n) if n in _barras else n
    op = sorted((round(d[n], 9), t) for t, d in dist.items() if sub_tr[t] == E.subsistema[b] and n in d)
    return op[0][1] if op else 'sin camino a una troncal'


L['Troncal que daría PowerFactory con el candidato'] = [con_candidato(b) for b in L.Barra]
L['¿Coincide con PN2604?'] = ['' if not t else ('Sí' if t == p else 'No') for t, p in zip(L['Troncal que daría PowerFactory con el candidato'], L['Troncal PN2604'])]
L['¿El candidato es correcto? (Sí/No)'] = ''
L['Ubicación correcta en PowerFactory (si no)'] = ''
L['Comentario'] = ''
X = DATOS / 'barras_sin_ubicar_powerfactory.xlsx'
L.to_excel(X, sheet_name='Sin ubicar', index=False)
wb = load_workbook(X); ws = wb['Sin ubicar']
for c in ws[1]:
    c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor='1F2A44')
    c.alignment = Alignment(wrap_text=True, vertical='center')
for c in ws[1][-3:]:
    c.fill = PatternFill('solid', fgColor='FFE08A'); c.font = Font(bold=True, color='1F2A44')
ws.row_dimensions[1].height = 48; ws.freeze_panes = 'B2'
for col in ws.columns:
    ws.column_dimensions[col[0].column_letter].width = max(12, min(55, max(len(str(v.value or '')) for v in col) + 2))
n = ws.max_row + 2
for i, t in enumerate([
        f'{len(L)} barras sin resultado con PowerFactory; {int((L["MW iny+ret"] > 0).sum())} tienen MW '
        f'({L["MW iny+ret"].sum():.0f} MW). Ordenadas por MW.',
        'Llenar las columnas amarillas: con la ubicación confirmada se agregan a la tabla de ubicación y entran al cálculo.',
        'Si el candidato da otra troncal que PN2604 y que el ENT, lo más probable es que sea un homónimo de otra zona.',
        'Mientras no se confirmen, usar el resultado del ENT como respaldo para estas barras.']):
    ws.cell(n + i, 1, t).font = Font(italic=True, color='5B7083')
wb.save(X)
print(len(L), 'barras;', int((L['MW iny+ret'] > 0).sum()), 'con MW;', round(L['MW iny+ret'].sum(), 1), 'MW')
