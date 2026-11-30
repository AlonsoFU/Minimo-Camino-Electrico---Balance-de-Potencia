"""Ubica barras por los generadores: PF (nombre del generador) → Base_Potencia hoja 02 (Nombre DS → Clave Medida / Clave
PMGD / Nombre DP) → Balance hoja 05 (Clave → Barra). Suma el resultado a ubicacion_cargas.pkl (cargas + generadores)."""
import collections, openpyxl
BASE_POT = '/root/.claude/uploads/aef6561c-d05e-5d6f-b069-1de59162b42e/6ccbeafd-Base_Potencia_2610_def.xlsx'   # Base_Potencia del mismo período que el modelo
exec(open('red_pf.py').read().split("if __name__")[0])
GN = leer('generadores'); GN['nodo'] = [raiz(r) if r else None for r in GN.ruta_barra]
BP = pd.read_excel(BASE_POT, sheet_name='02 INPUT DS INYECCIONES', header=3)
BP = BP[['Nombre DS', 'Nombre DP', 'Clave Medida ', 'Clave PMGD']].rename(columns={'Clave Medida ': 'Clave Medida'})
BP = BP[BP['Nombre DS'].notna()].astype(str).apply(lambda s: s.str.strip())
wb = openpyxl.load_workbook('/root/.claude/uploads/aef6561c-d05e-5d6f-b069-1de59162b42e/a1dcead4-Balance_2610_def.xlsm', read_only=True, data_only=True)
ws = wb[[s for s in wb.sheetnames if s.startswith('05')][0]]
h05 = pd.DataFrame([r[1:16] for r in ws.iter_rows(min_row=7, values_only=True) if r[1]], columns=['Código', 'Mesi', 'Mesf', 'Central', 'Clave', 'Empresa', 'Barra', 'Troncal', 'NombreDP', 'Cons', 'FP', 'Ajuste', 'CP', 'Tipo', 'valor'])
h05 = h05[h05.Clave.notna() & h05.Barra.notna()].astype({'Clave': str, 'Barra': str, 'NombreDP': str})
clave = h05.groupby('Clave').Barra.agg(lambda s: s.mode().iloc[0]).to_dict()
ndp = h05.groupby('NombreDP').Barra.agg(lambda s: s.mode().iloc[0] if s.nunique() == 1 else None).dropna().to_dict()
def barra(r):
    for c in (r['Clave Medida'], r['Clave PMGD']):
        if c in clave: return clave[c], 'clave'
    if r['Nombre DP'] in ndp: return ndp[r['Nombre DP']], 'NombreDP'
    return None, None
BP[['Barra', 'via']] = BP.apply(lambda r: pd.Series(barra(r)), axis=1)
gun = GN.drop_duplicates('generador', keep=False)          # nombres únicos en PF
m = BP.merge(gun[['generador', 'nodo']], left_on='Nombre DS', right_on='generador', how='left')
print('generadores Base_Potencia:', len(BP), '| con barra (h05):', BP.Barra.notna().sum(), '| encontrados en PF:', m.nodo.notna().sum(), '| ambos:', (m.nodo.notna() & m.Barra.notna()).sum())
ok = m[m.nodo.notna() & m.Barra.notna()]
UCg = ok.groupby('Barra').nodo.agg(lambda s: collections.Counter(s).most_common())
UC = pd.read_pickle('ubicacion_cargas.pkl')
nuevos = 0
for b, l in UCg.items():
    if b in UC.index: continue
    UC.loc[b] = {'nodo_cargas': l[0][0], 'cargas_en_nodo': l[0][1], 'cargas_total': sum(n for _, n in l), 'nodos_distintos': len(l)}; nuevos += 1
UC.to_pickle('ubicacion_cargas_gen.pkl')
print('barras ubicadas por generadores:', len(UCg), '| nuevas (sin cargas):', nuevos, '| total cargas + generadores:', len(UC))
