exec(open('minimo_pf.py').read().split("\nif __name__ == '__main__'")[0])
S = {('MS', None): correr('X', 'MS'), ('ref', None): correr('X', 'ref')}
for r in (100, 150, 200):
    S[('MS', r)] = correr('X', 'MS', radio=r); S[('ref', r)] = correr('X', 'ref', radio=r)
base = S[('MS', None)].dropna().index
geo = {}
for b in base:   # troncal más cercana en línea recta, mismo subsistema (S1/S2)
    op = [(km(src(b), t), t) for t in TRON if sub_tr[t] == E.subsistema[b]]; op = [o for o in op if o[0] == o[0]]
    geo[b] = min(op)[1] if op else None
geo = pd.Series(geo)
def fila(nom, a):
    a = a.reindex(base); ok = [b for b in base if isinstance(a[b], str)]
    k = pd.Series({b: km(src(b), a[b]) for b in ok}, dtype=float); kg = pd.Series({b: km(src(b), geo[b]) for b in ok}, dtype=float); ex = k - kg
    r = PN[ok]; ch = a[ok][a[ok] != r]
    mm = sum(abs(precio.get(ch[b], 0) - precio.get(r[b], 0)) * MW.get(b, 0) for b in ch.index) / 1000
    n = len(ok)
    return {'Método': nom, 'distintas a PN2604': len(ch), 'MM$/mes vs PN2604': round(mm), 'km promedio': round(k.mean(), 1), 'km mediana': round(k.median(), 1), '>100 km': int((k > 100).sum()),
            '= más cercana': f"{(a[ok] == geo[ok]).sum()} ({(a[ok] == geo[ok]).mean() * 100:.0f} %)", '>50 km más lejos que la más cercana': int((ex > 50).sum()), '>100 km más lejos': int((ex > 100).sum()), '>200 km más lejos': int((ex > 200).sum())}
rows = [fila('PN2604', PN), fila('ENT código actual', ENT['Hoy (módulo)']), fila('ENT Ref+Sub X', ENT['Ref+Sub (X)'])]
for (reg, r), s in S.items():
    rows.append(fila(f"PF {'Ref+Sub' if reg == 'MS' else 'Referido'} X" + (f', radio {r} km' if r else ''), s))
rows.append(fila('Geográfica más cercana', geo))
T = pd.DataFrame(rows); pd.set_option('display.width', 250); print(T.to_string(index=False)); T.to_pickle('distancia.pkl')
