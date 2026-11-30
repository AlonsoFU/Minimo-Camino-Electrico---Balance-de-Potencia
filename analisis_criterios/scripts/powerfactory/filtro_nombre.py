"""Descarta ubicaciones hechas solo por nombre (sin topología ni cargas/generadores) cuando dejan la barra con una
troncal a más de 100 km y el ENT no: casi siempre es un nombre repetido en otra región (San Pedro, San Vicente)."""
exec(open('minimo_pf.py').read().split("\nif __name__ == '__main__'")[0])
pf = correr('X', 'MS'); ent = ENT['Ref+Sub (X)']
fuera = []
for b in pf.index:
    if not str(UB.como.get(b, '')).startswith('nombre'): continue
    if km(src(b), pf[b]) > 100 and not (km(src(b), ent.get(b)) > 100): fuera.append(b)
UB2 = UB.copy()
for b in fuera: UB2.loc[b, 'nodo'] = None; UB2.loc[b, 'como'] = 'sin ubicar (el nombre la dejaba a >100 km de su troncal)'
UB2.reset_index().to_pickle('ubicacion_final.pkl')
print('descartadas:', len(fuera), fuera)
