"""El ENT simplifica: barras que no tiene usan una sustituta (otra tensión u otra subestación). PowerFactory tiene más
detalle, así que esas barras se ubican por su propio nombre cuando la confianza es alta. Más ajustes manuales."""
exec(open('red_pf.py').read().split("if __name__")[0])
U = pd.read_pickle('ubicacion_final.pkl').set_index('barra'); H = pd.read_pickle('homolog2.pkl').set_index('barra')
R = pd.read_pickle('sustitutas.pkl')
n = 0
for r in R[R.cambia & (R['conf nombre'] == 'Alta')].itertuples():
    U.loc[r.barra, 'nodo'] = H.nodo[r.barra]; U.loc[r.barra, 'como'] = f'nombre propio en PF (el ENT usaba la sustituta {r.sustituta})'; n += 1
def nodo_de(carpeta_cont, barra):
    k = BAR[BAR.carpeta.str.contains(carpeta_cont, regex=False) & (BAR.barra == barra)].k
    assert len(k) == 1, (carpeta_cont, barra, len(k)); return raiz(k.iloc[0])
manual = {'S.CODEGUA_____110': ('Double Busbar', 'S/E CODEGUA 110 kV BB1'), 'S.CODEGUA_____066': ('Double Busbar(1)', 'S/E CODEGUA 66 kV BB1'),
          'SOLDESIERTO___220': ('00-Norte Grande', 'SE SOL DEL DESIERTO 220kV')}
for b, (c, t) in manual.items():
    U.loc[b, 'nodo'] = nodo_de(c, t); U.loc[b, 'como'] = 'manual (barra propia en PF)'
U.loc['ESPERANZA_____023', 'nodo'] = None; U.loc['ESPERANZA_____023', 'como'] = 'sin ubicar: hay 4 Esperanza; confirmar cuál (probable La Esperanza 23 de Charrúa)'
U.reset_index().to_pickle('ubicacion_final.pkl')
print('por nombre propio:', n, '| manuales:', len(manual), '| con nodo:', int(U.nodo.notna().sum()), 'de', len(U))
