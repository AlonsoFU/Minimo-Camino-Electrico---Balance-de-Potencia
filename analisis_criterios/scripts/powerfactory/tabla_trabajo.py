"""Tabla de trabajo contra PN2604, desde datos/resultados_por_barra.csv: una fila por método y un bloque por fuente de
datos (ENT actual, ENT corregido, PowerFactory). Solo barras con resultado en las tres fuentes."""
exec(open('minimo_pf.py').read().split("\nif __name__ == '__main__'")[0])
R = pd.read_csv(DATOS / 'resultados_por_barra.csv', index_col='barra')
metodos = ['Actual', 'Referido X', 'Referido R', 'Ref+TT X', 'Ref+TT R', 'Ref+Sub X', 'Ref+Sub R']
fuentes = {'ENT': 'ENT {}', 'ENT corregido': 'ENT corregido {}', 'PowerFactory': 'PF {}'}
cols = [f.format(m) for m in metodos for f in fuentes.values() if f.format(m) in R.columns]
comun = R[cols].dropna().index
rows = []
for m in metodos:
    r = {'Método': m}
    for fu, f in fuentes.items():
        c = f.format(m)
        if c not in R.columns: continue
        x = metr(R[c], solo=comun); neto = sum((precio.get(R.at[b, c], 0) - precio.get(PN[b], 0)) * MW.get(b, 0) for b in comun if R.at[b, c] != PN[b]) / 1000
        r[f'{fu}: distintas'] = x['distintas a PN2604']; r[f'{fu}: MM$/mes'] = x['MM$/mes']; r[f'{fu}: neto MM$'] = round(neto)
        r[f'{fu}: Δ≥50 km cerca/lejos'] = f"{x['Δ 50–100 km más cerca'] + x['Δ >100 km más cerca']}/{x['Δ 50–100 km más lejos'] + x['Δ >100 km más lejos']}"
    rows.append(r)
T = pd.DataFrame(rows); T.attrs['n'] = len(comun)
pd.set_option('display.width', 260); print('barras comunes:', len(comun)); print(T.to_string(index=False)); T.to_pickle('tabla_trabajo.pkl')
