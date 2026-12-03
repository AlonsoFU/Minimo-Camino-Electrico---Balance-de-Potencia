"""Agrega al libro minimo_camino_powerfactory.xlsx las hojas Tabla de trabajo, Revisar ≥50 km, Distancia vs PN2604 y
Distancia, con formato, y deja las hojas en orden."""
import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.datavalidation import DataValidation
exec(open('config.py').read())
X = str(DATOS / 'minimo_camino_powerfactory.xlsx')
T = pd.read_pickle('tabla_trabajo.pkl'); L = pd.read_pickle('revisar_50.pkl'); DI = pd.read_pickle('distancia.pkl'); D = pd.read_pickle('dist_vs_pn.pkl')
P = D['R'].pivot_table(index='Diferencia con PN2604', columns='Método', values=['Barras', 'MM$/mes'], sort=False); P.columns = [f'{m} — {v}' for v, m in P.columns]
with pd.ExcelWriter(X, engine='openpyxl', mode='a', if_sheet_exists='replace') as w:
    T.to_excel(w, sheet_name='Tabla de trabajo', index=False); L.to_excel(w, sheet_name='Revisar ≥50 km', index=False)
    P.reset_index().to_excel(w, sheet_name='Distancia vs PN2604', index=False); DI.to_excel(w, sheet_name='Distancia', index=False)
wb = load_workbook(X); az = PatternFill('solid', fgColor='30849B'); am = PatternFill('solid', fgColor='F2C14E')
for n in ['Tabla de trabajo', 'Revisar ≥50 km', 'Distancia vs PN2604', 'Distancia']:
    ws = wb[n]
    for c in ws[1]: c.font = Font(bold=True, color='FFFFFF'); c.fill = az; c.alignment = Alignment(wrap_text=True, vertical='center')
    ws.row_dimensions[1].height = 75; ws.freeze_panes = 'D2' if n == 'Tabla de trabajo' else 'B2'
    for col in ws.columns: ws.column_dimensions[col[0].column_letter].width = max(9, min(40, max(len(str(v.value or '')) for v in col[1:] or [col[0]]) + 2))
ws = wb['Tabla de trabajo']; n = ws.max_row + 2
for i, t in enumerate([f'Barras con resultado en las tres fuentes ({T.attrs.get("n", "")}). Desde datos/resultados_por_barra.csv.',
                       'Filas del ENT: "a → b" = resultado con los datos actuales del ENT → con los datos corregidos (los tramos que difieren de CNE o Infotécnica, al valor sugerido de la validación).',
                       'X = solo reactancia. |Z| = impedancia, con R y X (paralelos combinados en complejo).',
                       'MM$/mes movidos = Σ |Δ precio| × MW de inyección y retiro de las barras con troncal distinta a PN2604; en valor absoluto, no dice si sube o baja.',
                       'Más cerca / más lejos: entre las barras distintas, cuántas quedan con una troncal más cerca (o más lejos) de la barra que la de PN2604 (las dos suman las barras distintas, salvo las que no tienen coordenadas); la columna siguiente cuenta solo las de más de 50 km.',
                       'Barras a >100 km de su troncal: distancia en línea recta entre la barra y la troncal que le asigna el método (todas las barras, no solo las distintas).',
                       'Ref+TT = anular solo el trafo que toca la barra troncal; Ref+Sub = anular los trafos de toda la subestación troncal. PowerFactory = modelo BD BPOT_2610_Def (ver POWERFACTORY.md).']):
    ws.cell(n + i, 1, t).font = Font(italic=True, color='5B7083')
ws = wb['Revisar ≥50 km']; hdr = [c.value for c in ws[1]]
for j, h in enumerate(hdr):
    if h in ('¿Tiene sentido? (Sí/No)', 'Comentario'): ws.cell(1, j + 1).fill = am; ws.cell(1, j + 1).font = Font(bold=True, color='1F2A44')
ws.column_dimensions[ws.cell(1, hdr.index('Motivo (preliminar)') + 1).column_letter].width = 55
dv = DataValidation(type='list', formula1='"Sí,No"', allow_blank=True); ws.add_data_validation(dv)
k = ws.cell(1, hdr.index('¿Tiene sentido? (Sí/No)') + 1).column_letter; dv.add(f'{k}2:{k}{ws.max_row}'); ws.auto_filter.ref = f'A1:{ws.cell(1, len(hdr)).column_letter}{ws.max_row}'
orden = ['Leeme', 'Tabla de trabajo', 'Comparación', 'Revisar ≥50 km', 'Distancia vs PN2604', 'Distancia', 'A revisar', 'PF vs ENT']
wb._sheets = [wb[s] for s in orden if s in wb.sheetnames] + [s for s in wb._sheets if s.title not in orden]
wb.save(X); print(wb.sheetnames)
