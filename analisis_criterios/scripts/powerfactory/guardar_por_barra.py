"""Guarda en el repo la troncal asignada a cada barra en todos los métodos calculados (para no depender de intermedios)."""
import sqlite3
exec(open('minimo_pf.py').read().split("\nif __name__ == '__main__'")[0])
S = pd.read_pickle('minimo_pf.pkl')['S']
c = sqlite3.connect(REGISTRO)
def corregido(base, pid):
    s = base.copy(); ch = pd.read_sql(f'select barra, troncal_nueva from cambios where prueba_id = {pid}', c); s.loc[ch.barra] = ch.troncal_nueva.values; return s
ex = ENT.reindex(E.index)
nom = {'ref': 'Referido', 'TT': 'Ref+TT', 'MS': 'Ref+Sub'}
D = pd.DataFrame({'subsistema': E.subsistema, 'PN2604': PN, 'MW iny+ret': pd.Series(MW).reindex(E.index),
                  'ENT Actual': ex['Hoy (módulo)'], 'ENT Referido X': ex['Referido (X)'], 'ENT Referido |Z|': ex['Referido (|Z|)'],
                  'ENT Ref+Sub X': ex['Ref+Sub (X)'], 'ENT Ref+Sub |Z|': ex['Ref+Sub (|Z|)'],
                  'ENT corregido Ref+Sub X': corregido(ex['Ref+Sub (X)'], 27236), 'ENT corregido Ref+Sub |Z|': corregido(ex['Ref+Sub (|Z|)'], 42458)})
for (modo, regla), s in S.items(): D['PF Actual' if modo == 'A' else f'PF {nom[regla]} {"X" if modo == "X" else "|Z|"}'] = s.reindex(E.index)
D['Ubicación en PF (cómo)'] = UB.como.reindex(E.index)
D.index.name = 'barra'
# se actualizan solo las columnas de PowerFactory; las del ENT (matriz_ent.py) se conservan
CSV = DATOS / 'resultados_por_barra.csv'
if CSV.exists():
    V = pd.read_csv(CSV, index_col='barra')
    for c in D.columns:
        if c.startswith('PF ') or c in ('Ubicación en PF (cómo)', 'MW iny+ret') or c not in V.columns: V[c] = D[c].reindex(V.index)
    D = V
D.to_csv(CSV, encoding='utf-8-sig')
print(D.shape, list(D.columns))
