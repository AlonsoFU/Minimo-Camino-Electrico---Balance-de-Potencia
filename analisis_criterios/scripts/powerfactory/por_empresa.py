"""Efecto por empresa de cambiar la asignación de troncales respecto de PN2604, a precio de nudo.
Para cada fila de la hoja 05 del Balance (inyección Gx > 0, retiro Bfact < 0; sin Tx): Δ precio de nudo de su barra × MW.
Positivo = la empresa queda mejor (recibe más por su inyección o paga menos por sus retiros). Es una primera estimación:
no pasa por la reliquidación del Balance. Escribe datos/efecto_por_empresa.csv (por empresa, todas las opciones con X) y
datos/efecto_por_empresa_resumen.csv (cuántas empresas mejoran y empeoran con cada opción)."""
exec(open('minimo_pf.py').read().split("\nif __name__ == '__main__'")[0])
import warnings

warnings.filterwarnings('ignore')
R = pd.read_csv(DATOS / 'resultados_por_barra.csv', index_col='barra', encoding='utf-8-sig')
comun = R[[c for c in R.columns if c.startswith(('ENT ', 'PF '))]].dropna().index
f = pd.read_excel(BALANCE_XLSM, sheet_name='05. BALANCE FÍSICO', header=None).iloc[6:][[6, 7, 13, 14]]
f.columns = ['empresa', 'barra', 'mw', 'tipo']
f['mw'] = pd.to_numeric(f.mw, errors='coerce').fillna(0)
f['empresa'] = f.empresa.astype(str).str.strip().str.upper()   # el Balance repite empresas con distinta mayúscula
g = f[(f.tipo != 'Tx') & f.barra.isin(comun)].copy()
out = g.groupby('empresa').mw.agg(**{'MW inyección': lambda s: s[s > 0].sum(), 'MW retiro': lambda s: -s[s < 0].sum()})
OPC = {'PowerFactory': 'PF', 'ENT': 'ENT', 'ENT corregido': 'ENT corregido'}
MET = ['Actual', 'Referido X', 'Ref+TT X', 'Ref+Sub X']
res = []
for fuente, pre in OPC.items():
    for m in MET:
        nom, col = f'{fuente} {m}', f'{pre} {m}'
        dp = pd.Series({b: precio.get(R[col][b], 0) - precio.get(PN[b], 0) for b in comun})
        g['d'] = g.barra.map(dp) * g.mw / 1000
        out[f'{nom}: por inyección (MM$/mes)'] = g[g.mw > 0].groupby('empresa').d.sum()
        out[f'{nom}: por retiro (MM$/mes)'] = g[g.mw < 0].groupby('empresa').d.sum()
        out[f'{nom}: neto (MM$/mes)'] = g.groupby('empresa').d.sum()
        n = out[f'{nom}: neto (MM$/mes)'].fillna(0)
        res.append({'opción': col, 'empresas': len(n), 'mejoran (> 0,5 MM$/mes)': int((n > .5).sum()), 'MM$/mes de las que mejoran': round(n[n > .5].sum(), 1),
                    'empeoran (< −0,5 MM$/mes)': int((n < -.5).sum()), 'MM$/mes de las que empeoran': round(n[n < -.5].sum(), 1),
                    'cambian menos de 0,5': int(((n.abs() <= .5) & (n.abs() > 1e-9)).sum()), 'no cambian': int((n.abs() <= 1e-9).sum())})
RES = pd.DataFrame(res).set_index('opción'); RES.to_csv(DATOS / 'efecto_por_empresa_resumen.csv', encoding='utf-8-sig')
pd.set_option('display.width', 250); print(RES.to_string())
out = out.fillna(0).round(4).sort_values('PowerFactory Ref+Sub X: neto (MM$/mes)', ascending=False)
out.to_csv(DATOS / 'efecto_por_empresa.csv', encoding='utf-8-sig')
print(len(out), 'empresas →', DATOS / 'efecto_por_empresa.csv')
