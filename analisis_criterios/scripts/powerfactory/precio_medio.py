"""Nivel del precio de nudo con cada opción (X): promedio simple de las barras, y promedio ponderado por los MW de
inyección y de retiro (hoja 05 del Balance, sin Tx), contra PN2604. También la plata movida con los MW ponderados por
los meses de vigencia de cada fila (Mesi–Mesf dentro de enero–octubre), para ver cuánto sobrecuenta la suma simple.
Escribe datos/precio_medio_por_opcion.csv."""
exec(open('minimo_pf.py').read().split("\nif __name__ == '__main__'")[0])
import warnings

warnings.filterwarnings('ignore')
R = pd.read_csv(DATOS / 'resultados_por_barra.csv', index_col='barra', encoding='utf-8-sig')
comun = R[[c for c in R.columns if c.startswith(('ENT ', 'PF '))]].dropna().index
f = pd.read_excel(BALANCE_XLSM, sheet_name='05. BALANCE FÍSICO', header=None).iloc[6:][[2, 3, 7, 13, 14]]
f.columns = ['mesi', 'mesf', 'barra', 'mw', 'tipo']
f['mw'] = pd.to_numeric(f.mw, errors='coerce').fillna(0)
g = f[(f.tipo != 'Tx') & f.barra.isin(comun)].copy()
mi = pd.to_datetime(g.mesi, errors='coerce'); mf = pd.to_datetime(g.mesf, errors='coerce')
mf = mf.where(mf >= mi, mf + pd.DateOffset(years=1))   # Mesf con el año mal escrito
a = mi.clip(lower=pd.Timestamp('2026-01-01')); b = mf.clip(upper=pd.Timestamp('2026-10-01'))
g['mwp'] = g.mw * ((b.dt.year - a.dt.year) * 12 + b.dt.month - a.dt.month + 1).clip(lower=0, upper=10).fillna(10) / 10
iny = g[g.mw > 0].groupby('barra').mw.sum().reindex(comun).fillna(0)
ret = (-g[g.mw < 0].groupby('barra').mw.sum()).reindex(comun).fillna(0)
mw_meses = g.mwp.abs().groupby(g.barra).sum().reindex(comun).fillna(0)
pv = pd.Series({x: precio.get(PN[x]) for x in comun})
print('total del sistema, MM$/mes: suma simple', round((pv * (iny + ret)).sum() / 1000), '| ponderado por meses', round((pv * mw_meses).sum() / 1000))
rows = []
for nom, c in [('PN2604 (vigente)', None)] + [(c, c) for c in R.columns if c.startswith(('ENT ', 'PF ')) and '|Z|' not in c]:
    p = pv if c is None else pd.Series({x: precio.get(R[c][x]) for x in comun})
    d = p - pv
    rows.append({'opción': nom, 'promedio simple ($/kW-mes)': round(p.mean(), 1), 'inyecciones, ponderado por MW': round((p * iny).sum() / iny.sum(), 1),
                 'retiros, ponderado por MW': round((p * ret).sum() / ret.sum(), 1), 'Δ simple': round(d.mean(), 1),
                 'Δ inyecciones': round((d * iny).sum() / iny.sum(), 1), 'Δ retiros': round((d * ret).sum() / ret.sum(), 1),
                 'MM$/mes movidos (suma simple)': round((d.abs() * (iny + ret)).sum() / 1000), 'MM$/mes movidos (ponderado por meses)': round((d.abs() * mw_meses).sum() / 1000)})
T = pd.DataFrame(rows).set_index('opción'); T.to_csv(DATOS / 'precio_medio_por_opcion.csv', encoding='utf-8-sig')
pd.set_option('display.width', 250); print(T.to_string())
