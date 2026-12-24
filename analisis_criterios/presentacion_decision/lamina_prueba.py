"""Láminas de prueba con la quinta variante (Referido + todos los trafos en 0): la tabla 5 métodos × 3 fuentes y la de\nimpacto económico con las 15 combinaciones. Uso: RESUMIDA=1 python3 lamina_prueba.py <csv> <slides>"""
import sys
CSV, OUT = sys.argv[1], sys.argv[2]
sys.argv = [sys.argv[0], OUT]
src_ = open('generar_laminas.py', encoding='utf-8').read().split("# ------------------------------------------------------------------ lámina: generación y retiros")[0]
src_ = src_.replace("R = pd.read_csv(DATOS / 'resultados_por_barra.csv'", "R = pd.read_csv(CSV")
src_ = src_.replace("# ------------------------------------------------------------------ datos",
    "NOM.update({'PF Ref+Todos X': ('PowerFactory', 'Ref + todos los trafos'), 'ENT Ref+Todos X': ('ENT actual', 'Ref + todos los trafos'), "
    "'ENT corregido Ref+Todos X': ('ENT corregido', 'Ref + todos los trafos'), 'PF Ref+TT X': ('PowerFactory', 'Ref + trafo troncal'), 'ENT Ref+TT X': ('ENT actual', 'Ref + trafo troncal'), 'ENT corregido Ref+TT X': ('ENT corregido', 'Ref + trafo troncal')})")
__file__ = str(__import__('pathlib').Path('generar_laminas.py').resolve())
src_ = src_.replace("eb, esu = escala(-M.baja.min(), 300, 70)", "eb, esu = escala(-M.baja.min(), 300, 105)")   # nombre largo de la fila nueva
exec(src_)
met = [('Actual, sin referir', 'Actual'), ('Referido', 'Referido X'), ('Ref + trafo troncal', 'Ref+TT X'),
       ('Ref + subestación troncal', 'Ref+Sub X'), ('Ref + todos los trafos', 'Ref+Todos X')]
dat = [('ENT actual', 'ENT '), ('ENT corregido', 'ENT corregido '), ('PowerFactory', 'PF ')]
mx = ['<p class="mx-h" style="text-align:left">Método</p>' + ''.join(f'<p class="mx-h">{d}</p>' for d, _ in dat)]
for m, k in met:
    nuevo = ' style="background:#FBE3CF"' if 'Todos' in k else ''
    mx.append(f'<p class="mx-m"{nuevo}>{m}</p>' + ''.join(
        f'<p class="mx-c"{nuevo}>{es(M.loc[p + k, "abs"])}<span>{es(M.loc[p + k, "distintas"])} barras</span></p>' for _, p in dat))
t = lambda p: M.loc[p + 'Ref+Todos X']
s_ = lambda p: M.loc[p + 'Ref+Sub X']
escribe('prueba', f'''<section id="prueba" data-transition="fade">
<p class="eyebrow">PRUEBA</p>
<h2>Trafos en 0 Ω: tres variantes</h2>
<div class="lx">
<div class="lx-izq">
<p class="mx-t">Total abs. (MM$/mes) y barras que cambian, respecto de lo vigente</p>
<div class="mx">
{chr(10).join(mx)}
</div>
</div>
<div class="lx-pts">
<p class="punto">Las tres refieren todo a 220 kV; cambia qué trafos cuentan 0 Ω.</p>
<p class="punto"><b>Trafo troncal:</b> los que llegan a la barra troncal (60 de 657 en el ENT).</p>
<p class="punto"><b>Subestación troncal:</b> todos los de la subestación troncal (83 de 657).</p>
<p class="punto"><b>Todos los trafos:</b> los 657.</p>
</div>
</div>
<p class="nota" style="margin-top:20px">Con X. MW de octubre 2026; {es(N)} de {es(NTOT)} barras, {pc(COB)} de los MW.</p>
<aside>Lámina de prueba con una quinta fila: Referido con todos los trafos en 0 Ω. Con ENT actual mueve {es(t("ENT ")["abs"])} millones al mes ({es(t("ENT ").distintas)} barras), contra {es(s_("ENT ")["abs"])} de subestación troncal. Con PowerFactory, {es(t("PF ")["abs"])} contra {es(s_("PF ")["abs"])}.</aside>
</section>
''')

# impacto económico: la fila nueva marcada; sin la frase del material complementario
pl = OUT + '/plata.html'; h = open(pl, encoding='utf-8').read()
h = h.replace(' La separación entre generación y retiros y el efecto por empresa están en el material complementario.', '')
h = re.sub(r'<div class="fila">(\n<p class="c-t">[^<]*</p><p class="c-t">Ref \+ todos los trafos</p>)', r'<div class="fila nuevo">\1', h)
open(pl, 'w', encoding='utf-8').write(h)

# R y X: cada método con X y con |Z| (R y X, paralelos en complejo), por fuente
for col in [c for c in R.columns if c.endswith('|Z|') and c.startswith(('ENT ', 'PF '))]:
    if col not in M.index:
        M.loc[col] = pd.Series(medir(col)).drop('col')
fz = [('ENT actual', 'ENT '), ('ENT corregido', 'ENT corregido '), ('PowerFactory', 'PF ')]
mz = [('Actual, sin referir', 'Actual', None), ('Referido', 'Referido X', 'Referido |Z|'),
      ('Ref + todos los trafos', 'Ref+Todos X', 'Ref+Todos |Z|'), ('Ref + subestación troncal', 'Ref+Sub X', 'Ref+Sub |Z|')]
cel = lambda c: (f'<p class="mx-c">{es(M.loc[c, "abs"])}<span>{es(M.loc[c, "distintas"])} barras</span></p>' if c in M.index
                 else '<p class="mx-c mz-na">—<span>no aplica</span></p>')
g = ['<p class="mx-h"></p>' + ''.join(f'<p class="mx-h mz-g">{d}</p>' for d, _ in fz)]
g.append('<p class="mx-h" style="text-align:left">Método</p>' + '<p class="mx-h">Solo X</p><p class="mx-h">R y X</p>' * 3)
for nm, kx, kz in mz:
    g.append(f'<p class="mx-m">{nm}</p>' + ''.join(cel(p + kx) + cel(p + kz if kz else '') for _, p in fz))
rz = M.loc['PF Ref+Sub |Z|']; ez = M.loc['ENT Ref+Sub |Z|']
escribe('z', f'''<section id="z" data-transition="fade">
<p class="eyebrow">PRUEBA</p>
<h2>Solo reactancia (X) o resistencia y reactancia (R y X)</h2>
<p class="mx-t">Total abs. (MM$/mes) y barras que cambian, respecto de lo vigente</p>
<div class="mx mz">
{chr(10).join(g)}
</div>
<p class="nota" style="margin-top:20px">R y X: |Z| de cada tramo referido a 220 kV, con los paralelos sumados en complejo; R de la misma fuente que X. El método actual usa solo X. MW de octubre 2026; {es(N)} de {es(NTOT)} barras.</p>
<aside>Lámina de prueba. Cada método se calcula dos veces: midiendo la distancia solo con la reactancia X, como hoy, y con la impedancia completa |Z|, que suma la resistencia R. Con Ref + subestación troncal y R y X: PowerFactory mueve {es(rz["abs"])} millones al mes ({es(rz.distintas)} barras) y el ENT {es(ez["abs"])}.</aside>
</section>
''')

# impacto económico con R y X: mismo gráfico de barras; los métodos referidos con |Z|, el actual con X (no tiene R)
bloque = open('generar_laminas.py', encoding='utf-8').read().split('# ------------------------------------------------------------------ lámina: plata')[1]
bloque = bloque.split('# ------------------------------------------------------------------ lámina: generación y retiros')[0]
bloque = (bloque.replace("escribe('plata'", "escribe('plata-z'").replace('id="plata"', 'id="plata-z"')
          .replace('<h2>Impacto económico: cuánto mueve cada opción</h2>', '<h2>Impacto económico con R y X: cuánto mueve cada opción</h2>')
          .replace('<p class="nota">Total abs. = generación + retiros.', '<p class="nota">Métodos referidos con R y X (|Z|); el actual, solo X. Total abs. = generación + retiros.'))
ZC = [f'{p}Actual' for _, p in fz] + [f'{p}{k}' for _, p in fz for k in ('Referido |Z|', 'Ref+Todos |Z|', 'Ref+Sub |Z|')]
for c in ZC:
    if c.endswith('|Z|'):
        NOM[c] = (NOM[c.replace('|Z|', 'X')][0], NOM[c.replace('|Z|', 'X')][1])
M = M.loc[ZC].sort_values('abs'); ORDEN = list(M.index); REC = 'PF Ref+Sub |Z|'; rec = M.loc[REC]
exec(bloque)
pz = OUT + '/plata-z.html'; h = open(pz, encoding='utf-8').read()
h = h.replace(' La separación entre generación y retiros y el efecto por empresa están en el material complementario.', '')
open(pz, 'w', encoding='utf-8').write(h)
