"""Tabla de trabajo única contra PN2604: métodos con datos del ENT (actuales → corregidos con el valor sugerido) y con
PowerFactory, con barras distintas, plata, cerca/lejos, >100 km y diferencia de distancia por barra (Δ ≥50 km)."""
import sqlite3
exec(open('minimo_pf.py').read().split("\nif __name__ == '__main__'")[0])
c = sqlite3.connect('/tmp/claude-0/-home-user/aef6561c-d05e-5d6f-b069-1de59162b42e/scratchpad/reg/reg.sqlite')
def corregido(base, pid):
    s = base.copy(); ch = pd.read_sql(f'select barra, troncal_nueva from cambios where prueba_id = {pid}', c)
    s.loc[ch.barra] = ch.troncal_nueva.values; return s
S = pd.read_pickle('minimo_pf.pkl')['S']
ex = ENT.reindex(E.index)
Ec = {'X': corregido(ex['Ref+Sub (X)'], 27236), 'Z': corregido(ex['Ref+Sub (|Z|)'], 42458)}
comun = S[('X', 'MS')].dropna().index
def m(a): return metr(a, solo=comun)
filas = [('PN2604 (vigente)', 'PN2604', m(PN), None)]
for nom, col in [('Actual, sin referir', 'Hoy (módulo)'), ('Referido, X', 'Referido (X)'), ('Referido, R', 'Referido (|Z|)')]:
    filas.append((nom, 'ENT actual', m(ex[col]), None))
for nom, col, k in [('Ref + subestación, X', 'Ref+Sub (X)', 'X'), ('Ref + subestación, R', 'Ref+Sub (|Z|)', 'Z')]:
    a0, a1 = ex[col], Ec[k]; cam = int((a0.reindex(comun) != a1.reindex(comun)).sum())
    filas.append((nom, 'ENT actual → corregido', m(a0), m(a1), cam))
for nom, k in [('Referido, X', ('X', 'ref')), ('Ref + subestación, X', ('X', 'MS')), ('Ref + subestación, R', ('Z', 'MS'))]:
    filas.append((nom, 'PowerFactory', m(S[k]), None))
def par(a, b, c_): return f'{a[c_]}' if b is None else f'{a[c_]} → {b[c_]}'
def par2(a, b, c1, c2): return f'{a[c1]}/{a[c2]}' if b is None else f'{a[c1]}/{a[c2]} → {b[c1]}/{b[c2]}'
rows = []
for f_ in filas:
    nom, fuente, a, b = f_[:4]; cam = f_[4] if len(f_) > 4 else None
    rows.append({'Método': nom, 'Datos': fuente, 'Distintas a PN2604': par(a, b, 'distintas a PN2604'), 'Cambian al corregir los datos (mismo método)': cam if cam is not None else '—',
                 'MM$/mes': par(a, b, 'MM$/mes'), 'Más cerca / más lejos que PN2604': par2(a, b, 'más cerca', 'más lejos'), 'Barras a >100 km': par(a, b, '>100 km'),
                 'Δ 50–100 km más cerca / más lejos': par2(a, b, 'Δ 50–100 km más cerca', 'Δ 50–100 km más lejos'), 'Δ >100 km más cerca / más lejos': par2(a, b, 'Δ >100 km más cerca', 'Δ >100 km más lejos')})
T = pd.DataFrame(rows); pd.set_option('display.width', 260, 'display.max_colwidth', 40); print(len(comun)); print(T.to_string(index=False)); T.to_pickle('tabla_trabajo.pkl')
