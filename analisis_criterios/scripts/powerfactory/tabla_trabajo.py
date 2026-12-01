"""Tabla de trabajo contra PN2604, desde datos/resultados_por_barra.csv: una fila por método, magnitud (X o |Z|) y fuente;
en las filas del ENT, "a → b" = con datos actuales → con datos corregidos. Solo barras con resultado en las tres fuentes."""
exec(open('minimo_pf.py').read().split("\nif __name__ == '__main__'")[0])
R = pd.read_csv(DATOS / 'resultados_por_barra.csv', index_col='barra', encoding='utf-8-sig')
metodos = [('Actual, sin referir', 'X', 'Actual'), ('Referido', 'X', 'Referido X'), ('Referido', '|Z|', 'Referido |Z|'),
           ('Ref + trafo troncal', 'X', 'Ref+TT X'), ('Ref + trafo troncal', '|Z|', 'Ref+TT |Z|'),
           ('Ref + subestación', 'X', 'Ref+Sub X'), ('Ref + subestación', '|Z|', 'Ref+Sub |Z|')]
cols = [c for *_, m in metodos for c in (f'ENT {m}', f'ENT corregido {m}', f'PF {m}') if c in R.columns]
comun = R[cols].dropna().index
H = {'dist': 'Barras con troncal distinta a PN2604', 'mm': 'MM$/mes movidos (Σ |Δ precio| × MW, sin signo)',
     'cl': 'Distintas: troncal más cerca / más lejos que la de PN2604 (±5 km)', 'k100': 'Barras a >100 km de su troncal',
     'd50': 'Distintas: troncal ≥50 km más cerca / más lejos que la de PN2604'}
def vals(x):
    c50 = x['Δ 50–100 km más cerca'] + x['Δ >100 km más cerca']; l50 = x['Δ 50–100 km más lejos'] + x['Δ >100 km más lejos']
    return {H['dist']: x['distintas a PN2604'], H['mm']: x['MM$/mes'], H['cl']: f"{x['más cerca']}/{x['más lejos']}", H['d50']: f'{c50}/{l50}', H['k100']: x['>100 km']}
def fila(fuente, nom, mag, a, b=None):
    va, vb = vals(a), vals(b) if b else None
    return {'Fuente de datos': fuente, 'Método': nom, 'Magnitud': mag, **{k: (v if vb is None else f'{v} → {vb[k]}') for k, v in va.items()}}
rows = [fila('PN2604 (vigente)', '—', '—', metr(PN, solo=comun))]
for c in [H['dist'], H['mm'], H['cl'], H['d50']]: rows[0][c] = '—'
for nom, mag, m in metodos:   # ENT: datos actuales → datos corregidos, en la misma fila
    rows.append(fila('ENT (actual → corregido)', nom, mag, metr(R[f'ENT {m}'], solo=comun), metr(R[f'ENT corregido {m}'], solo=comun)))
for nom, mag, m in metodos:
    rows.append(fila('PowerFactory', nom, mag, metr(R[f'PF {m}'], solo=comun)))
T = pd.DataFrame(rows); T.attrs['n'] = len(comun)
pd.set_option('display.width', 300, 'display.max_colwidth', 24); print('barras comunes:', len(comun)); print(T.to_string(index=False)); T.to_pickle('tabla_trabajo.pkl')
