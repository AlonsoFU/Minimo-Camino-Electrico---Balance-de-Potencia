"""Plata movida respecto de PN2604 separada por lado, con el signo de a quién le toca (opciones con X):
- inyecciones (generación): si el precio de nudo sube, reciben más; si baja, reciben menos;
- retiros: si el precio de nudo sube, pagan más; si baja, pagan menos.
La suma sin signo de las cuatro componentes es la plata movida de la tabla de trabajo. MW de la hoja 05 del Balance
(sin Tx). Escribe datos/plata_por_lado.csv."""
exec(open('minimo_pf.py').read().split("\nif __name__ == '__main__'")[0])
R = pd.read_csv(DATOS / 'resultados_por_barra.csv', index_col='barra', encoding='utf-8-sig')
comun = R[[c for c in R.columns if c.startswith(('ENT ', 'PF '))]].dropna().index
g = _b[(_b.tipo != 'Tx') & _b.barra.isin(comun)]
iny = g[g.mw > 0].groupby('barra').mw.sum().reindex(comun).fillna(0)
ret = (-g[g.mw < 0].groupby('barra').mw.sum()).reindex(comun).fillna(0)
pv = pd.Series({x: precio.get(PN[x]) for x in comun}); tot = (pv * (iny + ret)).sum() / 1000
rows = [{'opción': 'Total del sistema (PN2604)', 'inyecciones: valorizado': round((pv * iny).sum() / 1000), 'retiros: valorizado': round((pv * ret).sum() / 1000),
         'MM$/mes movidos (sin signo)': round(tot)}]
for c in [c for c in R.columns if c.startswith(('ENT ', 'PF ')) and '|Z|' not in c]:
    d = pd.Series({x: precio.get(R[c][x]) for x in comun}) - pv
    di, dr = d * iny / 1000, d * ret / 1000
    rows.append({'opción': c, 'inyecciones: reciben menos': round(di[di < 0].sum(), 1), 'inyecciones: reciben más': round(di[di > 0].sum(), 1),
                 'inyecciones: neto': round(di.sum(), 1), 'retiros: pagan menos': round(dr[dr < 0].sum(), 1), 'retiros: pagan más': round(dr[dr > 0].sum(), 1),
                 'retiros: neto': round(dr.sum(), 1), 'MM$/mes movidos (sin signo)': round(di.abs().sum() + dr.abs().sum(), 1),
                 '% del total del sistema': round(100 * (di.abs().sum() + dr.abs().sum()) / tot, 2)})
T = pd.DataFrame(rows).set_index('opción'); T.to_csv(DATOS / 'plata_por_lado.csv', encoding='utf-8-sig')
pd.set_option('display.width', 250); print(T.to_string())
