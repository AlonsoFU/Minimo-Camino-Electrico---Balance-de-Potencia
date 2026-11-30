exec(open('minimo_pf.py').read().split("\nif __name__ == '__main__'")[0])
R = pd.read_pickle('minimo_pf.pkl'); S = R['S']
pf = S[('X', 'TT')]; ent = ENT['Ref+Sub (X)'].reindex(pf.index); pn = PN.reindex(pf.index)
d = pd.DataFrame({'Troncal PF (Ref+TT, X)': pf, 'Troncal ENT (Ref+Sub, X)': ent, 'PN2604': pn, 'Cómo se ubicó en PF': UB.como.reindex(pf.index),
                  'Barra PF asignada': [carpeta_de.get(nodo.get(b), '') + ' / ' + nombre_de.get(nodo.get(b), '') for b in pf.index], 'MW iny+ret': pd.Series(MW).reindex(pf.index)})
d['km PF'] = [round(km(src(b), t), 1) for b, t in zip(d.index, pf)]; d['km ENT'] = [round(km(src(b), t), 1) for b, t in zip(d.index, ent)]
dif = d[d['Troncal PF (Ref+TT, X)'] != d['Troncal ENT (Ref+Sub, X)']].copy()
print('distintas PF vs ENT:', len(dif), '| PF = PN2604:', int((dif.iloc[:, 0] == dif.PN2604).sum()), '| ENT = PN2604:', int((dif.iloc[:, 1] == dif.PN2604).sum()))
print('PF más cerca que ENT:', int((dif['km PF'] < dif['km ENT'] - 5).sum()), '| más lejos:', int((dif['km PF'] > dif['km ENT'] + 5).sum()))
dif['Sospecha'] = ['Revisar ubicación (PF a >100 km y ENT no)' if a > 100 and (b <= 100) else '' for a, b in zip(dif['km PF'], dif['km ENT'])]
print('a revisar:', (dif.Sospecha != '').sum())
pd.to_pickle({'dif': dif, 'R': R['R']}, 'revision_pf.pkl')
