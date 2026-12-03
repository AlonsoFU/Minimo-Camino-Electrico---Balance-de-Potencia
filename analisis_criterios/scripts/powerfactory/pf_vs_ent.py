"""PowerFactory contra ENT con el mismo método (Ref + subestación, X): por qué difieren.
Usa los márgenes de margen_pf.py y referido/margen_ent.py. Clasifica cada barra en que PowerFactory y el ENT actual dan distinta troncal:
   - dato del ENT: al corregir el ENT (valores sugeridos de la validación) pasa a coincidir con PowerFactory;
   - sustituta: el ENT no tiene la barra y usa otra en su lugar (diferencia de topología);
   - ubicación: en PowerFactory la barra no se ubicó por topología (nombre, cargas o generadores: menos segura);
   - casi empate: la troncal de la otra fuente es la segunda de esta, a menos de 5 % de la primera;
   - sin explicar: el resto.
Escribe datos/pf_vs_ent.csv y la hoja "PF vs ENT (causa)" de minimo_camino_powerfactory.xlsx."""
exec(open('minimo_pf.py').read().split("\nif __name__ == '__main__'")[0])
UMBRAL = 5.0   # % de margen bajo el cual la asignación se considera casi empate
R = pd.read_csv(DATOS / 'resultados_por_barra.csv', index_col='barra', encoding='utf-8-sig')
ME = pd.read_csv(DATOS / 'margen_ent.csv', index_col='barra', encoding='utf-8-sig')
MP = pd.read_csv(DATOS / 'margen_pf.csv', index_col='barra', encoding='utf-8-sig').add_prefix('PF: ')   # margen_pf.py
comun = R[[c for c in R.columns if c.startswith(('ENT ', 'PF '))]].dropna().index
pf, ea, ec = R['PF Ref+Sub X'][comun], R['ENT Ref+Sub X'][comun], R['ENT corregido Ref+Sub X'][comun]
D = pd.DataFrame({'PN2604': PN[comun], 'PowerFactory': pf, 'ENT actual': ea, 'ENT corregido': ec, 'MW iny+ret': pd.Series(MW).reindex(comun).fillna(0).round(1)})
D['MM$/mes PF vs ENT actual'] = [abs(precio.get(a, 0) - precio.get(b, 0)) * m / 1000 for a, b, m in zip(D['PowerFactory'], D['ENT actual'], D['MW iny+ret'])]
D = D.join(MP[['PF: troncal 2', 'PF: margen %']]).join(ME[['actual: troncal 2', 'actual: margen %', 'corregido: margen %']].rename(columns=lambda c: 'ENT ' + c))
D['Sustituta en el ENT'] = E.sustituta.reindex(comun).where(E.sustituta.reindex(comun).notna(), '')
D['Ubicación en PF'] = UB.como.reindex(comun)
D = D[D['PowerFactory'] != D['ENT actual']].copy()


def causa(r):
    if r['PowerFactory'] == r['ENT corregido']:
        return '1. Dato del ENT (corregido coincide con PowerFactory)'
    if isinstance(r['Sustituta en el ENT'], str) and r['Sustituta en el ENT']:
        return '2. El ENT no tiene la barra (usa una sustituta)'
    if not str(r['Ubicación en PF']).startswith(('topología', 'ancla')):
        return '3. Ubicación en PowerFactory no confirmada por topología'
    # casi empate: la troncal que eligió la otra fuente es la segunda de esta, a menos del umbral
    if (r['PF: troncal 2'] == r['ENT actual'] and r['PF: margen %'] < UMBRAL) or (r['ENT actual: troncal 2'] == r['PowerFactory'] and r['ENT actual: margen %'] < UMBRAL):
        return f'4. Casi empate entre las dos troncales (margen < {UMBRAL:.0f} %)'
    return '5. Sin explicar: revisar'


D['Causa'] = D.apply(causa, axis=1)
D['MM$/mes PF vs ENT actual'] = D['MM$/mes PF vs ENT actual'].round(2)
D = D.sort_values(['Causa', 'MM$/mes PF vs ENT actual'], ascending=[True, False])
res = D.groupby('Causa').agg(barras=('PN2604', 'size'), MW=('MW iny+ret', 'sum'), MM=('MM$/mes PF vs ENT actual', 'sum')).round(0)
res['% barras'] = (100 * res.barras / res.barras.sum()).round(0); res['% MM$'] = (100 * res.MM / res.MM.sum()).round(0)
pd.set_option('display.width', 200); print(res.to_string()); print('total', len(D), round(D['MM$/mes PF vs ENT actual'].sum()))
D.index.name = 'barra'; D.to_csv(DATOS / 'pf_vs_ent.csv', encoding='utf-8-sig'); res.to_pickle('pf_vs_ent_resumen.pkl')
# hojas en el libro de resultados
from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font, PatternFill

X = DATOS / 'minimo_camino_powerfactory.xlsx'
with pd.ExcelWriter(X, mode='a', engine='openpyxl', if_sheet_exists='replace') as w:
    res.rename(columns={'MM': 'MM$/mes'}).reset_index().to_excel(w, sheet_name='PF vs ENT (causa)', index=False)
    D.reset_index().to_excel(w, sheet_name='PF vs ENT (causa)', index=False, startrow=len(res) + 3)
wb = load_workbook(X); ws = wb['PF vs ENT (causa)']
for fila in (1, len(res) + 4):
    for c in ws[fila]:
        if c.value is not None:
            c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor='1F2A44')
            c.alignment = Alignment(wrap_text=True, vertical='center')
for col in ws.columns:
    ws.column_dimensions[col[0].column_letter].width = max(11, min(48, max(len(str(v.value or '')) for v in col) + 2))
wb.save(X)
