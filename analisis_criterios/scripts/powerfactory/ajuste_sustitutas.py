"""El ENT simplifica: barras que no tiene usan una sustituta (otra tensión u otra subestación). PowerFactory tiene más
detalle, así que esas barras se ubican por su propio nombre cuando la confianza es alta. Después se aplica la tabla de
ubicación manual revisada (datos/ubicacion_manual_powerfactory.csv)."""
exec(open('red_pf.py').read().split("if __name__")[0])
U = pd.read_pickle('ubicacion_final.pkl').set_index('barra'); H = pd.read_pickle('homolog2.pkl').set_index('barra')
R = pd.read_pickle('sustitutas.pkl')
n = 0
for r in R[R.cambia & (R['conf nombre'] == 'Alta')].itertuples():
    U.loc[r.barra, 'nodo'] = H.nodo[r.barra]; U.loc[r.barra, 'como'] = f'nombre propio en PF (el ENT usaba la sustituta {r.sustituta})'; n += 1
# ubicación manual revisada: datos/ubicacion_manual_powerfactory.csv (barra del Balance → barra de PowerFactory, con el motivo).
# ruta_pf = red \ instalación \ barra, sin el usuario ni el proyecto de PowerFactory.
import re
def ruta_corta(r): return re.sub(r'\.(Elm|Int)\w+', '', r.split('Network Data.IntPrjfolder\\')[-1])
_rc = BAR.ruta.map(ruta_corta)
manual = pd.read_csv(DATOS / 'ubicacion_manual_powerfactory.csv', sep=';', encoding='utf-8')
for r in manual.itertuples():
    k = BAR.k[_rc == r.ruta_pf]
    assert len(k) == 1, f'ubicacion_manual_powerfactory.csv: {r.barra}: la ruta "{r.ruta_pf}" calza con {len(k)} barras de PowerFactory'
    if r.barra not in U.index: continue   # barra que ya no está en el Balance
    U.loc[r.barra, 'nodo'] = raiz(k.iloc[0]); U.loc[r.barra, 'como'] = f'manual ({r.motivo})'
U.loc['ESPERANZA_____023', 'nodo'] = None; U.loc['ESPERANZA_____023', 'como'] = 'sin ubicar: hay 4 Esperanza; confirmar cuál (probable La Esperanza 23 de Charrúa)'
U.reset_index().to_pickle('ubicacion_final.pkl')
print('por nombre propio:', n, '| manuales:', len(manual), '| con nodo:', int(U.nodo.notna().sum()), 'de', len(U))
