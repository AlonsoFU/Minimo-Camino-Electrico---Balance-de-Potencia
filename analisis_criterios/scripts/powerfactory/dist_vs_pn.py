"""Diferencia de distancia geográfica por barra: método analizado contra PN2604 (km a la troncal del método − km a la
troncal de PN2604). Sirve para detectar casos raros."""
exec(open('minimo_pf.py').read().split("\nif __name__ == '__main__'")[0])
a = correr('X', 'MS'); base = a.dropna().index
COORD_MALA = {'S.CODEGUA_____110', 'S.CODEGUA_____066', 'TAPLOMAALTA___220', 'SOLDESIERTO___220', 'LANGELES______044'}
res, det = [], {}
for nom, s in [('PF Ref+Sub X', a), ('ENT Ref+Sub X', ENT['Ref+Sub (X)']), ('ENT código actual', ENT['Hoy (módulo)'])]:
    ok = [b for b in base if isinstance(s.get(b), str) and isinstance(PN.get(b), str)]
    d = pd.Series({b: km(src(b), s[b]) - km(src(b), PN[b]) for b in ok}, dtype=float)
    det[nom] = d
    tramos = [('igual a PN2604 (misma troncal)', d.index[s[ok].values == PN[ok].values]), ('distinta, ±10 km', d[(s[ok].values != PN[ok].values) & (d.abs() <= 10)].index),
              ('10–50 km más cerca', d[(d < -10) & (d >= -50)].index), ('10–50 km más lejos', d[(d > 10) & (d <= 50)].index),
              ('50–100 km más cerca', d[(d < -50) & (d >= -100)].index), ('50–100 km más lejos', d[(d > 50) & (d <= 100)].index),
              ('>100 km más cerca', d[d < -100].index), ('>100 km más lejos', d[d > 100].index)]
    for t, ix in tramos:
        mm = sum(abs(precio.get(s[b], 0) - precio.get(PN[b], 0)) * MW.get(b, 0) for b in ix) / 1000
        res.append({'Método': nom, 'Diferencia con PN2604': t, 'Barras': len(ix), 'MM$/mes': round(mm)})
R = pd.DataFrame(res); P = R.pivot_table(index='Diferencia con PN2604', columns='Método', values='Barras', sort=False)
pd.set_option('display.width', 220); print(P.to_string())
d = det['PF Ref+Sub X']; raros = d[d.abs() > 100].sort_values()
L = pd.DataFrame({'PN2604': PN[raros.index], 'km PN': [round(km(src(b), PN[b])) for b in raros.index], 'PF': a[raros.index], 'km PF': [round(km(src(b), a[b])) for b in raros.index],
                  'Δ km': raros.round(0), 'MW': [round(MW.get(b, 0), 1) for b in raros.index], 'ENT': ENT['Ref+Sub (X)'].reindex(raros.index),
                  'Motivo': ['coordenada mala (#309)' if b in COORD_MALA else ('PN2604 raro' if km(src(b), PN[b]) > 100 and km(src(b), a[b]) <= 100 else ('PF raro' if km(src(b), a[b]) > 100 else 'revisar')) for b in raros.index]})
print(L.to_string()); pd.to_pickle({'R': R, 'L': L}, 'dist_vs_pn.pkl')
