"""Nivel del precio de nudo con cada opción (X): promedio simple de las barras, y promedio ponderado por los MW de
inyección y de retiro (hoja 05 del Balance, filas vigentes en el mes del balance, sin Tx), contra PN2604.
Escribe datos/precio_medio_por_opcion.csv."""
exec(open('minimo_pf.py').read().split("\nif __name__ == '__main__'")[0])
import warnings

warnings.filterwarnings('ignore')
R = pd.read_csv(DATOS / 'resultados_por_barra.csv', index_col='barra', encoding='utf-8-sig')
comun = R[[c for c in R.columns if c.startswith(('ENT ', 'PF '))]].dropna().index
g = _b[(_b.tipo != 'Tx') & _b.barra.isin(comun)]
iny = g[g.mw > 0].groupby('barra').mw.sum().reindex(comun).fillna(0)
ret = (-g[g.mw < 0].groupby('barra').mw.sum()).reindex(comun).fillna(0)
pv = pd.Series({x: precio.get(PN[x]) for x in comun})
print('total comparado, MM$/mes:', round((pv * (iny + ret)).sum() / 1000))
rows = []
for nom, c in [('PN2604 (vigente)', None)] + [(c, c) for c in R.columns if c.startswith(('ENT ', 'PF ')) and '|Z|' not in c]:
    p = pv if c is None else pd.Series({x: precio.get(R[c][x]) for x in comun})
    d = p - pv
    rows.append({'opción': nom, 'promedio simple ($/kW-mes)': round(p.mean(), 1), 'inyecciones, ponderado por MW': round((p * iny).sum() / iny.sum(), 1),
                 'retiros, ponderado por MW': round((p * ret).sum() / ret.sum(), 1), 'Δ simple': round(d.mean(), 1),
                 'Δ inyecciones': round((d * iny).sum() / iny.sum(), 1), 'Δ retiros': round((d * ret).sum() / ret.sum(), 1),
                 'MM$/mes movidos': round((d.abs() * (iny + ret)).sum() / 1000)})
T = pd.DataFrame(rows).set_index('opción'); T.to_csv(DATOS / 'precio_medio_por_opcion.csv', encoding='utf-8-sig')
pd.set_option('display.width', 250); print(T.to_string())
