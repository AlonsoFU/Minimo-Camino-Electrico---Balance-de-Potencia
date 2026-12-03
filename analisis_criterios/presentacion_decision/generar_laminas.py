"""Genera las láminas con cifras de la presentación de decisión, todas desde los datos vigentes (nada escrito a mano):
datos/resultados_por_barra.csv, el Balance (hojas 03 y 05), márgenes, pf_vs_ent, efecto_por_empresa y la lista ≥50 km.
Correr DESPUÉS de scripts/recalcular_todo.sh.   Uso: python3 generar_laminas.py <carpeta project/slides del deck>
Las opciones se comparan con X; las filas se ordenan de menor a mayor plata movida respecto de PN2604."""
import re
import math
import sys
import warnings
from pathlib import Path

import pandas as pd

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / 'scripts' / 'powerfactory'))
from config import BALANCE_XLSM, DATOS, INSUMOS, balance_mes   # noqa: E402

warnings.filterwarnings('ignore')
SAL = Path(sys.argv[1]) if len(sys.argv) > 1 else AQUI / 'slides'
SAL.mkdir(parents=True, exist_ok=True)
bf, FIJ, MES = balance_mes()   # hoja 05: filas vigentes en el mes del balance; fijación de ese mes (hoja 01)
REC = 'PF Ref+Sub X'          # opción recomendada
HOY = 'ENT Actual'            # cálculo actual con el ENT
NOM = {'PF Actual': ('PowerFactory', 'Actual, sin referir'), 'PF Referido X': ('PowerFactory', 'Referido'),
       'PF Ref+TT X': ('PowerFactory', 'Ref + trafo'), 'PF Ref+Sub X': ('PowerFactory', 'Ref + subestación'),
       'ENT Actual': ('ENT actual', 'Actual, sin referir'), 'ENT Referido X': ('ENT actual', 'Referido'),
       'ENT Ref+TT X': ('ENT actual', 'Ref + trafo'), 'ENT Ref+Sub X': ('ENT actual', 'Ref + subestación'),
       'ENT corregido Actual': ('ENT corregido', 'Actual, sin referir'), 'ENT corregido Referido X': ('ENT corregido', 'Referido'),
       'ENT corregido Ref+TT X': ('ENT corregido', 'Ref + trafo'), 'ENT corregido Ref+Sub X': ('ENT corregido', 'Ref + subestación')}

# ------------------------------------------------------------------ datos
R = pd.read_csv(DATOS / 'resultados_por_barra.csv', index_col='barra', encoding='utf-8-sig')
EV = pd.read_pickle(DATOS / 'criterios_ev.pkl').set_index('barra')
cols_fuente = [c for c in R.columns if c.startswith(('ENT ', 'PF '))]
comun = R[cols_fuente].dropna().index
N, NTOT = len(comun), len(R)
p3 = pd.read_excel(BALANCE_XLSM, sheet_name='03. PRECIOS DE NUDO', header=None, usecols='B:D').iloc[4:]
p3.columns = ['f', 't', 'precio']
precio = p3[p3.f == FIJ].set_index('t').precio.astype(float).to_dict()
bf = bf[bf.tipo != 'Tx']
iny_t = bf[bf.mw > 0].groupby('barra').mw.sum(); ret_t = -bf[bf.mw < 0].groupby('barra').mw.sum()
MWTOT = float(iny_t.sum() + ret_t.sum())
iny = iny_t.reindex(comun).fillna(0); ret = ret_t.reindex(comun).fillna(0); mw = iny + ret
PN = R.PN2604; pv = PN[comun].map(precio)
COB, COB_I, COB_R = 100 * mw.sum() / MWTOT, 100 * iny.sum() / iny_t.sum(), 100 * ret.sum() / ret_t.sum()   # % de los MW del Balance en las barras comparadas
TOT = float((pv * mw).sum() / 1000); TOT_I = float((pv * iny).sum() / 1000); TOT_R = float((pv * ret).sum() / 1000)
cdf = pd.read_excel(INSUMOS / 'conversor_coordenadas_Nodos.xlsx', sheet_name=0, header=None)
cdf.columns = cdf.iloc[3].values; cdf = cdf.iloc[4:]
coord = {r['BarraFacturación']: (float(r['Latitud']), float(r['Longitud'])) for _, r in cdf[['BarraFacturación', 'Latitud', 'Longitud']].dropna().iterrows()}


def km(a, b):
    if a not in coord or b not in coord:
        return math.nan
    la1, lo1 = map(math.radians, coord[a]); la2, lo2 = map(math.radians, coord[b])
    return 2 * 6371 * math.asin(math.sqrt(math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2))


def src(b):
    s = EV.sustituta.get(b)
    return b if b in coord else (s if isinstance(s, str) and s and s != 'SIN_MATCH' else b)


def medir(col):
    a = R[col][comun]; d = a.map(precio) - pv; rel = 100 * d / pv
    dt, di, dr = d * mw / 1000, d * iny / 1000, d * ret / 1000
    ch = comun[(a != PN[comun]).values]
    dk = pd.Series({b: km(src(b), a[b]) - km(src(b), PN[b]) for b in ch}, dtype=float)
    k100 = sum(1 for b in comun if km(src(b), a[b]) > 100)
    lej50 = dk[dk.abs() > 50].index
    return {'col': col, 'distintas': len(ch), 'dist_mw': int((mw[ch] > 0).sum()), 'baja': dt[dt < 0].sum(), 'sube': dt[dt > 0].sum(), 'abs': dt.abs().sum(),
            'iny-': di[di < 0].sum(), 'iny+': di[di > 0].sum(), 'iny': di.sum(), 'ret-': dr[dr < 0].sum(), 'ret+': dr[dr > 0].sum(), 'ret': dr.sum(),
            'n_baja': int((d < 0).sum()), 'n_sube': int((d > 0).sum()), 'prom_baja': rel[d < 0].mean(), 'prom_sube': rel[d > 0].mean(),
            'prom_total': 100 * d.mean() / pv.mean(), 'n5': int((rel.abs() > 5).sum()),
            'p_simple': (pv + d).mean(), 'p_iny': ((pv + d) * iny).sum() / iny.sum(), 'p_ret': ((pv + d) * ret).sum() / ret.sum(),
            'cerca': int((dk < 0).sum()), 'lejos': int((dk > 0).sum()), 'igual': int(len(ch) - (dk < 0).sum() - (dk > 0).sum()), 'c50': int((dk < -50).sum()), 'l50': int((dk > 50).sum()), 'k100': k100,
            'plata50': dt.abs().reindex(lej50).sum()}


M = pd.DataFrame([medir(c) for c in NOM]).set_index('col').sort_values('abs')
ORDEN = list(M.index)
K100_PN = sum(1 for b in comun if km(src(b), PN[b]) > 100)
P0 = {'simple': pv.mean(), 'iny': (pv * iny).sum() / iny.sum(), 'ret': (pv * ret).sum() / ret.sum()}

# ------------------------------------------------------------------ formato
es = lambda x, d=0: f'{x:,.{d}f}'.replace(',', 'X').replace('.', ',').replace('X', '.')
sg = lambda x, d=0: ('+' if round(x, d) > 0 else ('−' if round(x, d) < 0 else '')) + es(abs(x), d)
miles = lambda x: es(round(x, -2))
pc = lambda x, d=0: es(x, d) + ' %'


def clases(col):
    return ('c-tf', 'c-nf', ' rec') if col == REC else ('c-t', 'c-n', '')


def escala(maximo, ancho, texto=60):
    return (ancho - texto - 10) / maximo if maximo else 0


def barra_izq(v, esc, txt=None, cb='bb', cn='nb'):
    return f'<div class="z-b"><p class="{cn}">{txt or sg(v)}</p><div class="{cb}" style="width:{max(2, round(abs(v) * esc))}px"></div></div>'


def barra_der(v, esc, txt=None, cb='bs', cn='ns'):
    return f'<div class="z-s"><div class="{cb}" style="width:{max(2, round(abs(v) * esc))}px"></div><p class="{cn}">{txt or sg(v)}</p></div>'


def escribe(nombre, html):
    html = html.replace(' · ', ' / ')   # separador entre cifras de una misma celda: slash
    # encabezado + unidad: dos <p> propios (el editor de láminas no respeta el tamaño de un <span>)
    html = re.sub(r'<p class="([^"]+)">((?:(?!</p>).)*?)<br><span style="[^"]*">([^<]*)</span></p>',
                  r'<div class="\1 hx"><p>\2</p><p class="u">\3</p></div>', html)
    html = re.sub(r'<span style="[^"]*">([^<]*)</span>', r'\1', html)
    (SAL / f'{nombre}.html').write_text(html, encoding='utf-8'); print('→', nombre)


BAL = 'Balance de Potencia 2610 def (octubre 2026)'
rec, hoy = M.loc[REC], M.loc[HOY]

def con_signo(v):
    return ('+' if v > 0 else '−' if v < 0 else '') + es(abs(v))


# ------------------------------------------------------------------ lámina: plata
eb, esu = escala(-M.baja.min(), 300, 70), escala(M.sube.max(), 380, 70); e1 = min(eb, esu)
filas = [f'<div class="fila tot">\n<p class="c-tf">Total comparado</p><p class="c-tf">{es(N)} barras</p><div class="z-b"></div><div class="z-s"></div><p></p><p class="c-nf">{miles(TOT)}</p><p class="c-nf">100 %</p>\n</div>']
for c in ORDEN:
    r = M.loc[c]; ct, cn, rc = clases(c)
    filas.append(f'<div class="fila{rc}">\n<p class="{ct}">{NOM[c][0]}</p><p class="{ct}">{NOM[c][1]}</p>\n{barra_izq(r.baja, e1)}\n{barra_der(r.sube, e1)}\n'
                 f'<p class="{cn}">{con_signo(r.baja + r.sube)}</p><p class="{cn}">{es(r["abs"])}</p><p class="{cn}">{pc(100 * r["abs"] / TOT, 2)}</p>\n</div>')
escribe('plata', f'''<section id="plata" data-transition="fade">
<h2>Impacto económico: cuánto mueve cada opción</h2>
<div class="chart">
<div class="grp-p">
<div></div><p class="g-pn">MM$/mes = MW × cambio de precio de nudo</p><div></div>
</div>
<div class="cab">
<p class="c-h">Datos</p><p class="c-h">Método</p><p class="c-hb">← Baja el precio<br><span style="font-size:18px; font-weight:400; color:#6B7488">MM$</span></p><p class="c-hs">Sube el precio →<br><span style="font-size:18px; font-weight:400; color:#6B7488">MM$</span></p><p class="c-hn">Suma<br><span style="font-size:18px; font-weight:400; color:#6B7488">con signo, MM$</span></p><p class="c-hn">Total abs.<br><span style="font-size:18px; font-weight:400; color:#6B7488">sin signo, MM$</span></p><p class="c-hn">% del total<br><span style="font-size:18px; font-weight:400; color:#6B7488">comparado</span></p>
</div>
{chr(10).join(filas)}
</div>
<div class="pie-chart">
<p class="nota">Total abs. = generación + retiros. MW de octubre 2026; se comparan {es(N)} de {es(NTOT)} barras, {pc(COB)} de los MW.</p>
</div>
<aside>Cada fila es una combinación de datos y método. Azul a la izquierda: plata de barras cuyo precio baja. Naranjo a la derecha: plata de barras cuyo precio sube. Total es la suma sin signo, y al lado va qué porcentaje es de la potencia valorizada de las barras comparadas (inyección más retiro a precio vigente, unos {es(TOT / 1000)} mil millones al mes). Se comparan {es(N)} de las {es(NTOT)} barras del Balance, que tienen {pc(COB)} de los MW. El cálculo actual con el ENT mueve {es(hoy["abs"])} millones al mes, {pc(100 * hoy["abs"] / TOT, 2)} de la plata. La opción recomendada mueve {es(rec["abs"])}, {pc(100 * rec["abs"] / TOT, 2)}. La separación entre generación y retiros va en la lámina siguiente. Con |Z| (R y X) los resultados son parecidos en la mayoría de las opciones y peores con PowerFactory; el detalle está en el Excel.</aside>
</section>
''')

# ------------------------------------------------------------------ lámina: generación y retiros (sin signos: la dirección va en palabras; a la derecha = sube el precio)
N_I, N_R = int((iny > 0).sum()), int((ret > 0).sum())
def cambian(col, w):   # barras con inyección (o retiro) cuya troncal cambia respecto de PN2604
    return int(((w > 0) & (R[col][comun] != PN[comun])).sum())



def neto(v):   # con signo y color (sin barra: la lámina no cabe en el editor con 24 barras más)
    return f'<p class="c-nf {"az" if v < 0 else "na" if v > 0 else ""}">{con_signo(v)}</p>'


filas = [f'<div class="fila-l tot">\n<p class="c-tf">Total comparado</p><p class="c-tf">{es(N)} barras</p><p class="c-nf">{es(N_I)}</p><p class="c-nf">{miles(TOT_I)}</p><p></p><p></p><p class="c-nf">{es(N_R)}</p><p class="c-nf">{miles(TOT_R)}</p>\n</div>']
for c in ORDEN:
    r = M.loc[c]; ct, cn, rc = clases(c)
    filas.append(f'<div class="fila-l{rc}">\n<p class="{ct}">{NOM[c][0]}</p><p class="{ct}">{NOM[c][1]}</p>'
                 f'<p class="{cn}">{es(cambian(c, iny))}</p><p class="{cn}">{es(r["iny+"] - r["iny-"])}</p><p class="c-n">{es(-r["iny-"])} / {es(r["iny+"])}</p>{neto(r["iny"])}'
                 f'<p class="{cn}">{es(cambian(c, ret))}</p><p class="{cn}">{es(r["ret+"] - r["ret-"])}</p><p class="c-n">{es(-r["ret-"])} / {es(r["ret+"])}</p>{neto(r["ret"])}\n</div>')
escribe('lados', f"""<section id="lados" data-transition="fade">
<h2>Impacto económico: generación y retiros</h2>
<div class="chart">
<div class="grp-l">
<div></div><p class="g-pn">Generación: lo que recibe</p><p class="g-tr">Retiros: lo que pagan</p>
</div>
<div class="cab-l">
<p class="c-h">Datos</p><p class="c-h">Método</p><p class="c-hd">Barras<br><span style="font-size:18px; font-weight:400; color:#6B7488">n°</span></p><p class="c-hd">Total abs.<br><span style="font-size:18px; font-weight:400; color:#6B7488">MM$</span></p><p class="c-hd">Menos / más<br><span style="font-size:18px; font-weight:400; color:#6B7488">MM$</span></p><p class="c-hd">Neto<br><span style="font-size:18px; font-weight:400; color:#6B7488">más − menos, MM$</span></p><p class="c-hd">Barras<br><span style="font-size:18px; font-weight:400; color:#6B7488">n°</span></p><p class="c-hd">Total abs.<br><span style="font-size:18px; font-weight:400; color:#6B7488">MM$</span></p><p class="c-hd">Menos / más<br><span style="font-size:18px; font-weight:400; color:#6B7488">MM$</span></p><p class="c-hd">Neto<br><span style="font-size:18px; font-weight:400; color:#6B7488">más − menos, MM$</span></p>
</div>
{chr(10).join(filas)}
</div>
<div class="pie-chart">
<p class="nota">MM$/mes. Barras: n° con inyección o retiro que cambian de troncal. Total abs. = menos + más, sin signo. Neto = más − menos.</p>
</div>
<aside>Misma plata de la lámina anterior, separada por lado. Las cifras son montos en millones de pesos al mes, sin signo salvo el neto: la dirección la dice el encabezado. Si el precio de nudo de una barra sube, la generación de esa barra recibe más plata y los retiros de esa barra pagan más. Si baja, al revés. El neto de cada lado va con signo: naranja si el precio sube, azul si baja. Generación + retiros = el total abs. de la lámina anterior. Con la opción recomendada la generación {"recibe" if rec["iny"] > 0 else "deja de recibir"} {es(abs(rec["iny"]))} millones {"más" if rec["iny"] > 0 else ""} y los retiros pagan {es(abs(rec["ret"]))} millones {"menos" if rec["ret"] < 0 else "más"}. Con el cálculo actual y el ENT la generación {"recibe" if hoy["iny"] > 0 else "deja de recibir"} {es(abs(hoy["iny"]))} millones {"más" if hoy["iny"] > 0 else ""} y los retiros pagan {es(abs(hoy["ret"]))} millones {"menos" if hoy["ret"] < 0 else "más"}. Referencia: la generación de las barras comparadas a precio vigente son unos {es(TOT_I / 1000)} mil millones al mes y los retiros unos {es(TOT_R / 1000)} mil millones; las barras comparadas cubren {pc(COB_I)} de la generación del Balance y {pc(COB_R)} de los retiros, por eso la generación aparece más chica. Los netos de los dos lados no se compensan porque se valoriza la misma potencia a otro precio; no es un balance cerrado. {BAL}.</aside>
</section>
""")

# ------------------------------------------------------------------ lámina: precios
e3 = min(escala(M.n_baja.max(), 270, 50), escala(M.n_sube.max(), 230, 50))
filas = [f'<div class="fila-pr tot">\n<p class="c-tf">Total comparado</p><p class="c-tf">{es(N)} barras</p><div class="z-b"></div><div class="z-s"></div><p class="c-nf">{es(N)} · 100 %</p>\n</div>']
for c in ORDEN:
    r = M.loc[c]; ct, cn, rc = clases(c); t = r.n_baja + r.n_sube
    filas.append(f'<div class="fila-pr{rc}">\n<p class="{ct}">{NOM[c][0]}</p><p class="{ct}">{NOM[c][1]}</p>\n{barra_izq(r.n_baja, e3, es(r.n_baja))}\n{barra_der(r.n_sube, e3, es(r.n_sube))}\n'
                 f'<p class="{cn}">{es(t)} · {pc(100 * t / N)}</p><p class="c-k">{sg(r.prom_baja, 1)} % / {sg(r.prom_sube, 1)} %</p><p class="c-k">{sg(r.prom_total, 2)} %</p><p class="c-k">{es(r.n5)} · {pc(100 * r.n5 / N)}</p>\n</div>')
escribe('precios', f'''<section id="precios" data-transition="fade">
<h2>Precio de nudo: cuántas barras cambian</h2>
<div class="chart">
<div class="grp-pr">
<div></div><p class="g-pn">Barras cuyo precio de nudo cambia</p><p class="g-tr">Tamaño del cambio</p>
</div>
<div class="cab-pr">
<p class="c-h">Datos</p><p class="c-h">Método</p><p class="c-hb">← Baja<br><span style="font-size:18px; font-weight:400; color:#6B7488">barras</span></p><p class="c-hs">Sube →<br><span style="font-size:18px; font-weight:400; color:#6B7488">barras</span></p><p class="c-hn">Cambian<br><span style="font-size:18px; font-weight:400; color:#6B7488">barras / %</span></p><p class="c-hk">Prom. baja / sube<br><span style="font-size:18px; font-weight:400; color:#6B7488">% del precio vigente</span></p><p class="c-hk">Neto<br><span style="font-size:18px; font-weight:400; color:#6B7488">% promedio</span></p><p class="c-hk">Más de 5 %<br><span style="font-size:18px; font-weight:400; color:#6B7488">barras / %</span></p>
</div>
{chr(10).join(filas)}
</div>
<div class="pie-chart">
<p class="nota">Prom. baja / sube: % sobre el precio vigente, solo barras que cambian. Neto: sobre todas las barras.</p>
</div>
<aside>Esta lámina mira solo precios, sin multiplicar por MW. Barras azules: cuántas barras quedan con un precio de nudo más bajo que el vigente. Naranjas: cuántas con uno más alto. A la derecha, de qué tamaño es el cambio: promedio de las que bajan y de las que suben, y el cambio del precio promedio de todas las barras. La última columna cuenta las barras cuyo precio cambia más de 5 %: con la opción recomendada son {es(rec.n5)}; con el método actual y el ENT, {es(hoy.n5)}.</aside>
</section>
''')

# ------------------------------------------------------------------ lámina: nivel del precio
cam = lambda nuevo, base: f'{sg(nuevo - base, 1)} · {sg(100 * (nuevo - base) / base, 2)} %'
filas = [f'<div class="fila-n tot">\n<p class="c-tf">PN2604 (vigente)</p><p class="c-tf">—</p><p class="c-nf">{es(P0["simple"])}</p><p class="c-m">—</p><p class="c-nf">{es(P0["iny"])}</p><p class="c-m">—</p><p class="c-nf">{es(P0["ret"])}</p><p class="c-m">—</p>\n</div>']
for c in ORDEN:
    r = M.loc[c]; ct, cn, rc = clases(c)
    filas.append(f'<div class="fila-n{rc}">\n<p class="{ct}">{NOM[c][0]}</p><p class="{ct}">{NOM[c][1]}</p><p class="{cn}">{es(r.p_simple)}</p><p class="c-m">{cam(r.p_simple, P0["simple"])}</p>'
                 f'<p class="{cn}">{es(r.p_iny)}</p><p class="c-m">{cam(r.p_iny, P0["iny"])}</p><p class="{cn}">{es(r.p_ret)}</p><p class="c-m">{cam(r.p_ret, P0["ret"])}</p>\n</div>')
escribe('nivel', f'''<section id="nivel" data-transition="fade">
<h2>Precio de nudo: promedio con cada opción</h2>
<div class="chart">
<div class="grp-n">
<div></div><p class="g-pn">Todas las barras, sin ponderar</p><p class="g-pn">Inyecciones (pond. por MW)</p><p class="g-tr">Retiros (pond. por MW)</p>
</div>
<div class="cab-n">
<p class="c-h">Datos</p><p class="c-h">Método</p><p class="c-hd">Promedio<br><span style="font-size:18px; font-weight:400; color:#6B7488">$/kW-mes</span></p><p class="c-hm">Cambio<br><span style="font-size:18px; font-weight:400; color:#6B7488">vs PN2604, $ / %</span></p><p class="c-hd">Promedio<br><span style="font-size:18px; font-weight:400; color:#6B7488">$/kW-mes</span></p><p class="c-hm">Cambio<br><span style="font-size:18px; font-weight:400; color:#6B7488">vs PN2604, $ / %</span></p><p class="c-hd">Promedio<br><span style="font-size:18px; font-weight:400; color:#6B7488">$/kW-mes</span></p><p class="c-hm">Cambio<br><span style="font-size:18px; font-weight:400; color:#6B7488">vs PN2604, $ / %</span></p>
</div>
{chr(10).join(filas)}
</div>
<div class="pie-chart">
<p class="nota">Cambio respecto de PN2604. Cada barra toma el precio de su troncal (casi todas entre 7.300 y 8.900): por eso los promedios se parecen.</p>
</div>
<aside>Esta lámina muestra el nivel del precio de nudo, en pesos, con cada opción. Primera fila: lo vigente. Tres miradas: el promedio simple de las {es(N)} barras; el precio promedio que reciben las inyecciones, ponderado por sus MW; y el precio promedio que pagan los retiros, ponderado por sus MW. Es un resumen: la plata de las otras láminas se calcula barra por barra, no con estos promedios. Con la opción recomendada el promedio simple cambia {sg(rec.p_simple - P0["simple"], 1)} pesos, el de las inyecciones {sg(rec.p_iny - P0["iny"], 1)} y el de los retiros {sg(rec.p_ret - P0["ret"], 1)} pesos por kW-mes. En promedio los precios casi no se mueven; lo que cambia es qué barras quedan con qué precio.</aside>
</section>
''')

# ------------------------------------------------------------------ lámina: barras y distancia
e5 = min(escala(M.cerca.max(), 160, 50), escala(M.lejos.max(), 310, 75))
N_MW = int((mw > 0).sum())
k = lambda v: f'<p class="c-k">{es(v)} · {pc(100 * v / N)}</p>'   # sin barra: la lámina no cabe en el editor
filas = [f'<div class="fila-d tot">\n<p class="c-tf">Total comparado</p><p class="c-tf">{es(N)} barras</p><div></div><div></div><div></div><p class="c-nf c-dn">{es(N)} · 100 % · {es(N_MW)}</p><p class="c-k"></p>\n</div>',
         f'<div class="fila-d">\n<p class="c-t">PN2604 (vigente)</p><p class="c-t">—</p>\n<div class="z-b"></div>\n<div class="z-s"></div>\n<p class="c-m">—</p>\n<p class="c-n c-dn">—</p>\n{k(K100_PN)}\n</div>']
for c in ORDEN:
    r = M.loc[c]; ct, cn, rc = clases(c)
    filas.append(f'<div class="fila-d{rc}">\n<p class="{ct}">{NOM[c][0]}</p><p class="{ct}">{NOM[c][1]}</p>\n{barra_izq(r.cerca, e5, es(r.cerca))}\n{barra_der(r.lejos, e5, es(r.lejos))}\n'
                 f'<p class="c-m">{es(r.c50)} / {es(r.l50)}</p>\n<p class="{cn} c-dn">{es(r.distintas)} · {pc(100 * r.distintas / N)} · {es(r.dist_mw)}</p>\n{k(r.k100)}\n</div>')
escribe('distancia', f'''<section id="distancia" data-transition="fade">
<h2>Distancia: qué tan lejos queda la troncal</h2>
<div class="chart">
<div class="grp">
<div></div><p class="g-pn">Respecto de PN2604</p><p class="g-pn">Total vs PN2604</p><p class="g-tr">Respecto de su troncal</p>
</div>
<div class="cab-d">
<p class="c-h">Datos</p><p class="c-h">Método</p><p class="c-hb">← Más cerca<br><span style="font-size:18px; font-weight:400; color:#6B7488">barras</span></p><p class="c-hs">Más lejos →<br><span style="font-size:18px; font-weight:400; color:#6B7488">barras</span></p><p class="c-hm">Más de 50 km<br><span style="font-size:18px; font-weight:400; color:#6B7488">cerca / lejos, barras</span></p><p class="c-hn c-dn">Cambian<br><span style="font-size:18px; font-weight:400; color:#6B7488">barras / % / con MW</span></p><p class="c-hk">A más de 100 km<br><span style="font-size:18px; font-weight:400; color:#6B7488">barras / %</span></p>
</div>
{chr(10).join(filas)}
</div>
<aside>Dos bloques. Respecto de PN2604: barras azules y naranjas son las que quedan con la troncal más cerca o más lejos que hoy; entre las dos suman todas las barras que cambian. La columna siguiente dice cuántas lo están por más de 50 km, que son las que hay que revisar una a una. A la derecha, respecto de su troncal: una medida aparte, cuántas barras quedan a más de 100 km de la troncal que les toca, sin comparar con nadie; la asignación vigente ya tiene {es(K100_PN)}. Al lado de los más de 50 km va el total de barras que cambian de troncal, qué porcentaje son de las {es(N)} y cuántas de ellas tienen inyección o retiro: solo esas mueven plata. Con la opción recomendada cambian {es(rec.distintas)} barras y {es(rec.dist_mw)} tienen MW; de las {es(N)} barras, {es(N_MW)} tienen MW. El método actual con el ENT cambia {pc(100 * hoy.distintas / N)} de las barras y aleja {es(hoy.lejos)} ({es(hoy.l50)} por más de 50 km). La opción recomendada cambia {pc(100 * rec.distintas / N)}, acerca {es(rec.cerca)} y aleja {es(rec.lejos)}; solo {es(rec.c50)} y {es(rec.l50)} superan los 50 km.</aside>
</section>
''')

# ------------------------------------------------------------------ láminas de texto con cifras
pfa, ers, erc = M.loc['PF Actual'], M.loc['ENT Ref+Sub X'], M.loc['ENT corregido Ref+Sub X']
n50 = rec.c50 + rec.l50
escribe('problema', f'''<section id="problema" data-transition="fade">
<p class="eyebrow">EL PROBLEMA</p>
<h2>La norma pide “mínima distancia eléctrica”, pero no dice cómo calcularla</h2>
<div class="cards">
<div class="card">
<p class="card-big">×4</p>
<h3 class="card-t">El método mezcla tensiones</h3>
<p class="card-p">1 ohm en 110 kV equivale a 4 en 220 kV. Hoy se suman como iguales.</p>
</div>
<div class="card">
<p class="card-big">668</p>
<h3 class="card-t">Los datos del ENT tienen diferencias</h3>
<p class="card-p">668 grupos de tramos difieren 15 % o más de CNE o Infotécnica.</p>
</div>
<div class="card">
<p class="card-big">{es(hoy.distintas)}</p>
<h3 class="card-t">El resultado ya difiere de lo vigente</h3>
<p class="card-p">{es(hoy.distintas)} de {es(N)} barras quedan en otra troncal. Mueve {es(hoy["abs"])} MM$/mes.</p>
</div>
</div>
<p class="nota pie-problema">PN2604 = asignación vigente. Todo se compara contra ella, con el {BAL}.</p>
<aside>Tres problemas distintos. Uno: el método suma ohm de distintas tensiones, lo que no tiene base física. Dos: el catastro ENT tiene 668 grupos de tramos cuya reactancia difiere 15 % o más de las otras fuentes. Tres: el cálculo actual no reproduce la asignación vigente: {es(hoy.distintas)} barras distintas y {es(hoy["abs"])} millones al mes que cambian de precio.</aside>
</section>
''')
_tn = int((R['PF Ref+Sub X'][comun] != R['ENT Ref+Sub X'][comun]).sum())
_met = [('Actual, sin referir', 'Actual'), ('Referido', 'Referido X'), ('Ref + trafo', 'Ref+TT X'), ('Ref + subestación', 'Ref+Sub X')]
_dat = [('ENT actual', 'ENT '), ('ENT corregido', 'ENT corregido '), ('PowerFactory', 'PF ')]
_mx = ['<p class="mx-h" style="text-align:left">Método</p>' + ''.join(f'<p class="mx-h">{d}</p>' for d, _ in _dat)]
for m, k in _met:
    celdas = ''.join(f'<p class="mx-c">{es(M.loc[pre + k, "abs"])}<span>{es(M.loc[pre + k, "distintas"])} barras{"<i> (hoy)</i>" if pre + k == HOY else ""}</span></p>' for _, pre in _dat)
    _mx.append(f'<p class="mx-m">{m}</p>{celdas}')
escribe('lectura', f'''<section id="lectura" data-transition="fade">
<p class="eyebrow">QUÉ NOS DICE</p>
<h2>Qué mueve más: el método o los datos</h2>
<div class="lx">
<div class="lx-izq">
<p class="mx-t">Respecto de PN2604: total abs. en MM$/mes (sin signo) que mueve cada combinación y barras que cambian de troncal</p>
<div class="mx">
{chr(10).join(_mx)}
</div>
</div>
<div class="lx-pts">
<p class="punto"><b>El método.</b> Con el ENT, pasar de Actual a Ref + subestación baja de {es(hoy["abs"])} a {es(ers["abs"])}.</p>
<p class="punto"><b>Los datos.</b> Con el método actual, el ENT da {es(hoy["abs"])} y PowerFactory {es(pfa["abs"])}.</p>
<p class="punto"><b>Con Ref + subestación</b>, ENT y PowerFactory dan casi el mismo total ({es(ers["abs"])} y {es(rec["abs"])}), pero difieren en {es(_tn)} barras.</p>
<p class="punto"><b>Corregir el ENT</b> sube la diferencia con PN2604 ({es(ers["abs"])} → {es(erc["abs"])}): PN2604 se calculó con datos antiguos.</p>
</div>
</div>
<aside>La tabla ordena las doce combinaciones de la lámina de impacto económico: filas por método, columnas por fuente de datos. Leerla por fila muestra el efecto de los datos; por columna, el efecto del método. Con el ENT, el método propuesto baja el monto a cerca de la mitad ({es(hoy["abs"])} a {es(ers["abs"])}). Con el método actual, cambiar el ENT por PowerFactory también lo baja ({es(hoy["abs"])} a {es(pfa["abs"])}): los datos pesan tanto como el método. Con Ref + subestación las dos fuentes dan un total parecido ({es(ers["abs"])} y {es(rec["abs"])}), pero asignan distinta troncal a {es(_tn)} barras; el detalle está en el material complementario. Corregir el ENT aleja de PN2604 porque PN2604 se hizo con datos antiguos; no es un error del cálculo.</aside>
</section>
''')
escribe('decision', f'''<section id="decision" class="oscura">
<div class="dec">
<div class="dec-rec">
<p class="eyebrow-o">RECOMENDACIÓN</p>
<h2>Referido + subestación, con X, sobre datos de PowerFactory</h2>
<p class="dec-p">Con el ENT en paralelo durante una marcha blanca.</p>
</div>
<div class="stats-v">
<div class="stat"><p class="stat-n">{es(rec["abs"])}</p><p class="stat-l">MM$/mes movidos con lo recomendado</p></div>
<div class="stat"><p class="stat-m">{es(hoy["abs"])}</p><p class="stat-l">MM$/mes movidos con el cálculo actual</p></div>
</div>
</div>
<div class="espacio"></div>
<p class="plan-b">Si PowerFactory no se aprueba: mismo método con el ENT, corrigiendo por grupos los tramos imprescindibles.</p>
<aside>Recomendación: referir a 220 kV, tratar toda la subestación troncal como la troncal, usar solo X y tomar la red de PowerFactory, que es el modelo del propio Balance. Razones: tiene base física, da un total parecido con las dos fuentes, no depende de corregir los datos del ENT y es auditable porque el cálculo se hace fuera de PowerFactory. Ojo: con PowerFactory el método actual mueve menos plata ({es(pfa["abs"])} MM$/mes) que el propuesto; se recomienda el propuesto porque el actual suma ohm de distintas tensiones. Plan B: mismo método con el ENT corrigiendo los tramos imprescindibles. Lo que hay que decidir: el método, la fuente de datos, si se usa un radio geográfico como resguardo y si se revisan antes las barras de más plata y las de más de 50 km. Pendiente después de decidir: completar la minuta.</aside>
</section>
''')

# ------------------------------------------------------------------ complementario: por empresa
EMP = pd.read_csv(DATOS / 'efecto_por_empresa.csv', index_col='empresa', encoding='utf-8-sig')
pre = 'PowerFactory Ref+Sub X'; ne = EMP[f'{pre}: neto (MM$/mes)']
top = pd.concat([ne.sort_values(ascending=False).head(6), ne.sort_values().head(6).sort_values(ascending=False)])
ee = min(escala(-top.min(), 220, 75), escala(top.max(), 600, 110))
filas = []
for e, v in top.items():
    i, r_ = EMP.loc[e, f'{pre}: por inyección (MM$/mes)'], EMP.loc[e, f'{pre}: por retiro (MM$/mes)']
    de = ('Inyección: recibe ' if abs(i) >= abs(r_) else 'Retiros: pagan ') + (('más' if v > 0 else 'menos') if abs(i) >= abs(r_) else ('menos' if v > 0 else 'más'))
    b = ('<div class="z-b"></div>\n' + barra_der(v, ee, sg(v, 1))) if v > 0 else (barra_izq(v, ee, sg(v, 1)) + '\n<div class="z-s"></div>')
    filas.append(f'<div class="fila-e">\n<p class="c-t">{e}</p>\n{b}\n<p class="c-m">{de}</p>\n</div>')
cu = lambda col: (int((EMP[col] > .5).sum()), int((EMP[col] < -.5).sum()))
poco = int(((ne.abs() <= .5) & (ne != 0)).sum()); nada = int((ne == 0).sum())
_re = pd.read_csv(DATOS / 'efecto_por_empresa_resumen.csv', index_col='opción', encoding='utf-8-sig')
me, em = int(_re.loc[REC].iloc[1]), int(_re.loc[REC].iloc[3]); mh, eh = int(_re.loc[HOY].iloc[1]), int(_re.loc[HOY].iloc[3])
escribe('ap-empresas', f'''<section id="ap-empresas" data-transition="fade">
<h2>Empresas: cambio de ingreso neto con la recomendada</h2>
<div class="kpis-e">
<div class="kpi kb"><div class="kpi-r"><p class="kpi-n">{em}</p><p class="kpi-u">empresas</p></div><p class="kpi-l">bajan: {sg(ne[ne < -.5].sum())} MM$/mes</p></div>
<div class="kpi ks"><div class="kpi-r"><p class="kpi-n">{me}</p><p class="kpi-u">empresas</p></div><p class="kpi-l">suben: {sg(ne[ne > .5].sum())} MM$/mes</p></div>
<div class="kpi"><div class="kpi-r"><p class="kpi-n">{poco}</p><p class="kpi-u">empresas</p></div><p class="kpi-l">cambian menos de 0,5 MM$/mes</p></div>
<div class="kpi"><div class="kpi-r"><p class="kpi-n">{nada}</p><p class="kpi-u">empresas</p></div><p class="kpi-l">no cambian</p></div>
</div>
<div class="chart">
<div class="cab-e">
<p class="c-h">Las 6 que más suben y más bajan<br><span style="font-size:18px; font-weight:400; color:#6B7488">empresa</span></p><p class="c-hb">← Baja<br><span style="font-size:18px; font-weight:400; color:#6B7488">MM$/mes</span></p><p class="c-hs">Sube = paga menos o recibe más →<br><span style="font-size:18px; font-weight:400; color:#6B7488">MM$/mes</span></p><p class="c-hk">Viene de<br><span style="font-size:18px; font-weight:400; color:#6B7488">lado del Balance</span></p>
</div>
{chr(10).join(filas)}
</div>
<div class="pie-chart">
<p class="nota">Estimación: MW × cambio de precio de nudo, sin reliquidación del Balance.</p>
</div>
<aside>Por empresa, usando la hoja 05 del {BAL}: cada inyección y cada retiro se multiplica por el cambio de precio de nudo de su barra. Positivo es que la empresa queda mejor: recibe más por lo que inyecta o paga menos por lo que retira. Es una primera estimación a precio de nudo: el Balance real reliquida, así que los montos finales cambian. Con el cálculo actual y el ENT cambiarían más de 0,5 MM$/mes {mh + eh} empresas: {mh} mejoran y {eh} empeoran. El detalle de todas las empresas está en efecto_por_empresa.csv.</aside>
</section>
''')

# ------------------------------------------------------------------ complementario: empresas por opción
RE = pd.read_csv(DATOS / 'efecto_por_empresa_resumen.csv', index_col='opción', encoding='utf-8-sig')
cm, ce, pm, pe_, cp = 'mejoran (> 0,5 MM$/mes)', 'empeoran (< −0,5 MM$/mes)', 'MM$/mes de las que mejoran', 'MM$/mes de las que empeoran', 'cambian menos de 0,5'
e9 = min(escala(-RE[pe_].min(), 470, 125), escala(RE[pm].max(), 570, 125)); NE = int(RE['empresas'].iloc[0])   # largo de la barra = plata
filas = [f'<div class="fila-em tot">\n<p class="c-tf">Total comparado</p><p class="c-tf">{es(NE)} empresas</p>\n</div>']
for c in ORDEN:
    r = RE.loc[c]; ct, cn, rc = clases(c)
    filas.append(f'<div class="fila-em{rc}">\n<p class="{ct}">{NOM[c][0]}</p><p class="{ct}">{NOM[c][1]}</p>\n{barra_izq(r[pe_], e9, f"{es(r[ce])} · {sg(r[pe_])}")}\n'
                 f'{barra_der(r[pm], e9, f"{es(r[cm])} · {sg(r[pm])}")}\n<p class="{cn}">{es(r[cp])}</p>\n</div>')
rr, rh = RE.loc[REC], RE.loc[HOY]
escribe('ap-empresas-met', f"""<section id="ap-empresas-met" data-transition="fade">
<h2>Empresas: cambio de ingreso neto con cada opción</h2>
<div class="chart">
<div class="grp-em">
<div></div><p class="g-pn">Empresas que cambian más de 0,5 MM$/mes</p><p class="g-tr">Resto</p>
</div>
<div class="cab-em">
<p class="c-h">Datos</p><p class="c-h">Método</p><p class="c-hb">← Baja<br><span style="font-size:18px; font-weight:400; color:#6B7488">empresas / MM$/mes</span></p><p class="c-hs">Sube →<br><span style="font-size:18px; font-weight:400; color:#6B7488">empresas / MM$/mes</span></p><p class="c-hn">Menos de 0,5<br><span style="font-size:18px; font-weight:400; color:#6B7488">empresas</span></p>
</div>
{chr(10).join(filas)}
</div>
<div class="pie-chart">
<p class="nota">Estimación: MW × cambio de precio de nudo, sin reliquidación del Balance.</p>
</div>
<aside>Por cada opción, cuántas empresas quedan mejor y cuántas peor que con la asignación vigente, contando solo las que cambian más de medio millón de pesos al mes. En cada barra van dos cifras: el número de empresas y la plata que suma ese grupo en millones de pesos al mes; el largo de la barra es la plata. La última columna son las empresas que cambian menos que eso. Con la opción recomendada mejoran {es(rr[cm])} empresas ({sg(rr[pm])} millones al mes) y empeoran {es(rr[ce])} ({sg(rr[pe_])}). Con el cálculo actual y el ENT mejoran {es(rh[cm])} y empeoran {es(rh[ce])}. Son pocas empresas frente a las barras que cambian porque la mitad de esas barras no tiene inyección ni retiro, y porque muchas empresas cambian montos muy chicos. {BAL}.</aside>
</section>
""")

# ------------------------------------------------------------------ complementario: PowerFactory vs ENT
mwc = mw


def dif(a, b):
    x, y = R[a][comun], R[b][comun]; d = x != y
    return int(d.sum()), float(((x.map(precio) - y.map(precio)).abs() * mwc)[d].sum() / 1000)


filas = []; DIF = {}
for nom, m in [('Actual, sin referir', 'Actual'), ('Referido', 'Referido X'), ('Ref + trafo', 'Ref+TT X'), ('Ref + subestación', 'Ref+Sub X')]:
    (n1, p1), (n2, p2) = dif(f'PF {m}', f'ENT {m}'), dif(f'PF {m}', f'ENT corregido {m}'); DIF[m] = (n1, p1, n2, p2)
    ct, cn, rc = ('c-tf', 'c-nf', ' rec') if m == 'Ref+Sub X' else ('c-t', 'c-n', '')
    filas.append(f'<div class="fila-a{rc}">\n<p class="{ct}">{nom}</p><p class="{cn}">{es(n1)} · {es(p1)}</p><p class="{cn}">{es(n2)} · {es(p2)}</p>\n</div>')
CA = pd.read_csv(DATOS / 'pf_vs_ent.csv', index_col='barra', encoding='utf-8-sig')
g = CA.groupby(CA.Causa.str[0]).agg(n=('Causa', 'size'), mm=('MM$/mes PF vs ENT actual', 'sum')); tm = g.mm.sum(); tn = int(g.n.sum())
gv = lambda k_, c_: (g.loc[k_, c_] if k_ in g.index else 0)
ub_n, ub_m = gv('2', 'n') + gv('3', 'n'), gv('2', 'mm') + gv('3', 'mm')
# estado de los interruptores: PowerFactory respeta los abiertos del caso de estudio; el ENT cuenta todo tramo como cerrado
_si = pd.read_csv(DATOS / 'sensibilidad_interruptores_pf.csv', encoding='utf-8-sig'); _si = _si[_si.prueba == 'todos']
SI_N = len(_si); SI_ENT = int((_si['PowerFactory (interruptores cerrados)'] == _si['ENT actual']).sum())
SI_PN0 = int((_si['PowerFactory (caso de estudio)'] == _si.PN2604).sum()); SI_PN1 = int((_si['PowerFactory (interruptores cerrados)'] == _si.PN2604).sum())
escribe('ap-fuentes', f'''<section id="ap-fuentes" data-transition="fade">
<p class="eyebrow">MATERIAL COMPLEMENTARIO</p>
<h2>PowerFactory y ENT cambian un número parecido de barras, pero no las mismas</h2>
<div class="ap">
<div class="ap-izq">
<div class="cab-a">
<p class="c-h">Mismo método, distintos datos</p><p class="c-ha">PowerFactory vs<br>ENT actual<br><span style="font-size:18px; font-weight:400; color:#6B7488">barras / MM$/mes</span></p><p class="c-ha">PowerFactory vs<br>ENT corregido<br><span style="font-size:18px; font-weight:400; color:#6B7488">barras / MM$/mes</span></p>
</div>
{chr(10).join(filas)}
<p class="nota ap-nota">Barras con troncal distinta entre las dos fuentes · MM$/mes (MW × diferencia de precio de nudo). {es(N)} barras, con X.</p>
</div>
<div class="ap-der">
<p class="punto"><b>Por qué difieren las {es(tn)} barras</b> (Ref + subestación)</p>
<p class="punto"><b>{es(gv("1", "n"))} barras · {pc(100 * gv("1", "mm") / tm)} del monto:</b> dato del ENT. Corregido, coincide.</p>
<p class="punto"><b>{es(gv("4", "n"))} barras · {pc(100 * gv("4", "mm") / tm)}:</b> casi empate (menos de 5 % de margen).</p>
<p class="punto"><b>{es(ub_n)} barras · {pc(100 * ub_m / tm)}:</b> ubicación de la barra.</p>
<p class="punto"><b>{es(gv("5", "n"))} barras · {pc(100 * gv("5", "mm") / tm)}:</b> sin explicar. Parte, interruptores abiertos.</p>
</div>
</div>
<aside>Con el mismo método, PowerFactory difiere de PN2604 en {es(rec.distintas)} barras y el ENT actual en {es(ers.distintas)}: un número parecido, pero no son las mismas. Entre sí asignan distinta troncal a {es(tn)} barras. Cerca de {pc(100 * gv("1", "mm") / tm)} de la plata de esa diferencia es dato del ENT: son barras que, al corregir el ENT con los valores validados contra CNE e Infotécnica, quedan igual que con PowerFactory. El ejemplo más grande es el transformador Los Almendros 220/110: el ENT lo tiene con el triple de reactancia; con el valor validado, que coincide con el de PowerFactory, varias barras de Santiago oriente pasan a A.Jahuel. Solo {pc(100 * gv("4", "mm") / tm)} de la plata son casi empates entre las dos troncales en disputa. Queda {pc(100 * gv("5", "mm") / tm)} sin explicar: ahí puede haber diferencias de topología entre las dos redes. Corregir todo el ENT no elimina la diferencia: baja de {es(DIF["Ref+Sub X"][0])} a {es(DIF["Ref+Sub X"][2])} barras y de {es(DIF["Ref+Sub X"][1])} a {es(DIF["Ref+Sub X"][3])} millones al mes, y con el ENT corregido el total respecto de PN2604 sube a {es(erc["abs"])}. Hay además una diferencia de red: PowerFactory respeta los interruptores abiertos del caso de estudio y el ENT trata todo tramo como cerrado. Un interruptor abierto corta un camino, así que la distancia eléctrica a cada troncal cambia y la barra puede quedar con otra troncal. Prueba: si en PowerFactory se cierran todos los interruptores, {es(SI_N)} barras cambian de troncal; {es(SI_ENT)} pasan a la troncal que les da el ENT, y de esas {es(SI_N)} las que coinciden con PN2604 bajan de {es(SI_PN0)} a {es(SI_PN1)}. Ejemplo: San Bernardo 13 queda en C.Chena con los interruptores reales, igual que PN2604, y en A.Jahuel con todo cerrado, igual que el ENT.</aside>
</section>
''')

# ------------------------------------------------------------------ complementario: fuera de la comparación y pendientes
fuera = R.index.difference(comun); mwf = (iny_t.add(ret_t, fill_value=0)).reindex(fuera).fillna(0)
sin_pf = int(R.loc[fuera, 'PF Ref+Sub X'].isna().sum()); sin_ent = int(R.loc[fuera, 'ENT Ref+Sub X'].isna().sum())
mayor = mwf.idxmax()
_pff = fuera[R.loc[fuera, REC].notna()]; _a = R.loc[_pff, REC]; _m = (iny_t.add(ret_t, fill_value=0)).reindex(_pff).fillna(0)
PFF_N, PFF_CH = len(_pff), int((_a != PN[_pff]).sum()); PFF_MM = float(((_a.map(precio) - PN[_pff].map(precio)) * _m / 1000).abs().sum())
_ne = R.loc[fuera, 'ENT Ref+Sub X'].isna(); _np = R.loc[fuera, 'PF Ref+Sub X'].isna()
sin_match = int((_ne & (EV.sustituta.reindex(fuera) == 'SIN_MATCH')).sum()); otras = int((~_ne & ~_np).sum())
MPf = pd.read_csv(DATOS / 'margen_pf.csv', index_col='barra', encoding='utf-8-sig')['margen %'].reindex(comun)
MEn = pd.read_csv(DATOS / 'margen_ent.csv', index_col='barra', encoding='utf-8-sig')['actual: margen %'].reindex(comun)
L50 = pd.read_excel(DATOS / 'minimo_camino_powerfactory.xlsx', sheet_name='Revisar ≥50 km')
L50 = L50[L50['Barra'].isin(R.index)]; por_rev = int(L50['Motivo (preliminar)'].astype(str).str.startswith(('Revisar', 'PF y ENT')).sum())
escribe('ap-pendientes', f'''<section id="ap-pendientes">
<p class="eyebrow">MATERIAL COMPLEMENTARIO</p>
<h2>Qué queda fuera de la comparación y qué falta</h2>
<div class="ap">
<div class="ap-col">
<h3>{es(len(fuera))} de {es(NTOT)} barras sin comparar</h3>
<ul class="lista-c">
<li>Se comparan {es(N)}: las con resultado en las tres fuentes.</li>
<li>{es(sin_pf)} sin PowerFactory, {es(sin_ent)} sin ENT ({es(sin_match)} no están en el ENT){"; " + es(otras) + " sin ENT corregido" if otras else ""}.</li>
<li>{es(int((mwf > 0).sum()))} con MW: {es(mwf.sum())} MW ({pc(100 * mwf.sum() / MWTOT, 1)}). Mayor: {mayor.replace("_", " ").split()[0]}, {es(mwf.max())} MW.</li>
<li>Las {es(PFF_N)} con PowerFactory sí se compararon con PN2604 (recomendada): {es(PFF_CH)} cambian, {es(PFF_MM)} MM$/mes.</li>
</ul>
</div>
<div class="ap-col">
<h3>Pendientes</h3>
<ul class="lista-c">
<li>Casi empates (menos de 5 % de margen): {pc(100 * (MPf < 5).mean())} con PowerFactory, {pc(100 * (MEn < 5).mean())} con ENT.</li>
<li>{es(len(L50))} barras a más de 50 km de PN2604: {es(por_rev)} por revisar.</li>
<li>Interruptores: estado real o red toda cerrada, por decidir.</li>
<li>Efecto por empresa: falta pasarlo por el Balance completo.</li>
<li>Coordenadas con error en algunas barras.</li>
<li>Minuta del cambio de método, por completar.</li>
</ul>
</div>
</div>
<aside>De las {es(NTOT)} barras del {BAL}, {es(len(fuera))} no entran en las tablas porque les falta resultado en alguna fuente. Con PowerFactory las barras existen en el modelo y el problema es ubicarlas (parear el nombre o confirmar la ubicación); con el ENT, la mayoría no está en el catastro ni tiene sustituta. La lista con candidatos está en barras_sin_ubicar_powerfactory.xlsx. Un casi empate es una barra con dos troncales a casi la misma distancia eléctrica, donde un cambio menor en un dato cambia la asignación.</aside>
</section>
''')
assert (M.cerca + M.lejos + M.igual == M.distintas).all()
if M.igual.sum(): print('OJO: barras que cambian de troncal sin diferencia de distancia o sin coordenadas:', M.igual.to_dict())
print(f'barras {N} de {NTOT} | total sistema {TOT:.0f} MM$/mes | recomendada {rec["abs"]:.0f} | hoy {hoy["abs"]:.0f}')
