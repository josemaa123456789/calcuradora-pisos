#!/usr/bin/env python3
"""Genera la web estática de Calculadoras Claras en ../dist. Ejecutar: python3 build.py"""
import os, shutil, json, html
HERE = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(HERE, '..', 'dist')
SITE = 'Calculadoras Claras'
DOMAIN = 'https://www.example.com'  # cambiar por el dominio definitivo
REV = 'diciembre de 2026'

def f(id, label, val, unit='', step='any', hint=''):
    return f'<label for="{id}">{label}<span class="in"><input id="{id}" type="number" inputmode="decimal" step="{step}" value="{val}"><em>{unit}</em></span>{f"<small>{hint}</small>" if hint else ""}</label>'
def sel(id, label, opts):
    o = ''.join(f'<option value="{v}">{t}</option>' for v, t in opts)
    return f'<label for="{id}">{label}<select id="{id}">{o}</select></label>'
def chk(id, label, on=False):
    return f'<label class="chk"><input id="{id}" type="checkbox"{" checked" if on else ""}> {label}</label>'
CCAA = '<label for="ccaa">Comunidad autónoma<select id="ccaa"></select></label>'
TIPO = sel('tipo', 'Tipo de vivienda', [('usada', 'Segunda mano'), ('nueva', 'Obra nueva')])

PAGES = [
 dict(slug='calculadora-hipoteca', calc='hipoteca', cat='Vivienda',
  title='Calculadora de hipoteca 2026: cuota mensual e intereses',
  h1='Calculadora de hipoteca', short='Cuota mensual, intereses totales y cuadro de amortización.',
  form=f('precio','Precio de la vivienda',200000,'€')+f('ahorro','Ahorro que aportas',50000,'€')+f('interes','Tipo de interés (TIN)',2.6,'%','0.01')+f('anos','Plazo',30,'años','1')+f('ingresos','Ingresos netos mensuales (opcional)',2800,'€'),
  extra='<h2>Cuadro de amortización</h2><div class="scroll" id="tabla"></div>',
  body='''<h2>Cómo se calcula la cuota</h2><p>Las hipotecas en España usan casi siempre el sistema francés: pagas la misma cuota cada mes, pero al principio casi todo son intereses y al final casi todo es capital. La fórmula es <code>cuota = P · i / (1 − (1 + i)<sup>−n</sup>)</code>, donde P es el importe prestado, i el interés mensual (TIN / 12) y n el número de meses.</p>
<h2>Cuánto financia el banco</h2><p>Lo habitual es que el banco preste hasta el 80 % del menor valor entre el precio de compra y la tasación. El 20 % restante, más los gastos de compra (entre el 8 y el 15 % según la comunidad), sale de tus ahorros.</p>
<h2>Qué cuota puedo permitirme</h2><p>Los bancos suelen pedir que la cuota no supere entre el 30 y el 35 % de los ingresos netos de quienes firman la hipoteca.</p>''',
  faq=[('¿Qué diferencia hay entre TIN y TAE?','El TIN es el interés que se aplica al préstamo. La TAE añade comisiones y productos vinculados, por eso sirve para comparar ofertas entre bancos.'),
       ('¿Es mejor hipoteca fija o variable?','La fija da una cuota estable durante toda la vida del préstamo; la variable sigue al Euríbor y puede subir o bajar. Depende de cuánto riesgo estés dispuesto a asumir.')]),
 dict(slug='calculadora-itp', calc='itp', cat='Vivienda',
  title='Calculadora de ITP 2026 por comunidad autónoma',
  h1='Calculadora del ITP', short='Impuesto de Transmisiones Patrimoniales al comprar vivienda, por comunidad.',
  form=CCAA+f('precio','Precio de compra',200000,'€')+TIPO,
  body='''<h2>Qué es el ITP</h2><p>El Impuesto de Transmisiones Patrimoniales lo paga quien compra una vivienda de segunda mano. Lo fija cada comunidad autónoma y va del 4 % del País Vasco al 10 % o más de Cataluña. En obra nueva no se paga ITP: se paga IVA (10 %) y Actos Jurídicos Documentados (AJD).</p>
<h2>Sobre qué valor se calcula</h2><p>Desde 2022 la base es el mayor entre el precio escriturado y el valor de referencia del Catastro. Puedes consultar el valor de referencia de tu inmueble en la Sede Electrónica del Catastro.</p>
<h2>Tipos reducidos</h2><p>Casi todas las comunidades tienen tipos reducidos para jóvenes, familias numerosas, personas con discapacidad o compra de vivienda habitual por debajo de un precio. Esta calculadora usa el tipo general.</p>''',
  faq=[('¿Cuándo se paga el ITP?','Normalmente en los 30 días hábiles siguientes a la firma de la escritura, con el modelo 600 de tu comunidad.'),
       ('¿El ITP se puede financiar con la hipoteca?','En general no: los bancos financian sobre el precio de la vivienda y los gastos se pagan con ahorros.')]),
 dict(slug='gastos-compra-vivienda', calc='gastos', cat='Vivienda',
  title='Gastos de compra de vivienda 2026: calculadora por comunidad',
  h1='Gastos de compra de una vivienda', short='Impuestos, notaría, registro y tasación, por comunidad autónoma.',
  form=CCAA+f('precio','Precio de compra',200000,'€')+TIPO+chk('hipoteca','Compro con hipoteca',True),
  body='''<h2>Qué gastos hay al comprar</h2><p>Además del precio, al comprar una vivienda pagas impuestos (ITP en segunda mano o IVA y AJD en obra nueva), la notaría, la inscripción en el Registro de la Propiedad y, si hay hipoteca, la tasación y normalmente una gestoría. Desde la Ley 5/2019, los gastos de notaría, registro y gestoría de la hipoteca los paga el banco; la tasación la pagas tú.</p>
<h2>Regla rápida</h2><p>Calcula entre un 8 % y un 15 % del precio en gastos, según la comunidad autónoma. La mayor parte es el impuesto.</p>''',
  faq=[('¿Cuánto cobra el notario por una compraventa?','Los aranceles notariales están regulados y dependen del precio y del número de folios; para una vivienda media suelen estar entre 600 y 1.200 €.'),
       ('¿Hay que pagar plusvalía al comprar?','No, la plusvalía municipal la paga quien vende, salvo que se pacte lo contrario.')]),
 dict(slug='calculadora-plusvalia-municipal', calc='plusvalia', cat='Vivienda',
  title='Calculadora de plusvalía municipal 2026 (método objetivo y real)',
  h1='Calculadora de plusvalía municipal', short='El impuesto que paga el vendedor al ayuntamiento, por los dos métodos.',
  form=f('vcsuelo','Valor catastral del suelo',40000,'€')+f('vctotal','Valor catastral total',100000,'€')+f('anos','Años desde que compraste',8,'años','1')
   +f('compra','Precio de compra',150000,'€')+f('venta','Precio de venta',210000,'€')+f('tipom','Tipo del ayuntamiento',30,'%','0.1','Máximo legal: 30 %')+f('coef','Coeficiente (opcional)','','','0.01','Déjalo vacío para usar el máximo legal; tu ayuntamiento puede aplicar uno menor'),
  body='''<h2>Cómo se calcula desde 2021</h2><p>Tras la sentencia del Tribunal Constitucional y el Real Decreto-ley 26/2021, puedes elegir el método que te salga más barato:</p>
<ul><li><b>Objetivo:</b> valor catastral del suelo × coeficiente según los años × tipo del ayuntamiento.</li><li><b>Real:</b> ganancia real (venta − compra) × porcentaje que el suelo representa en el valor catastral × tipo del ayuntamiento.</li></ul>
<p>Si vendes por menos de lo que compraste, no pagas plusvalía, pero tienes que acreditarlo con las escrituras.</p>
<h2>Coeficientes de la plusvalía desde diciembre de 2026</h2><p>El 1 de diciembre de 2026 cambiaron los coeficientes máximos del método objetivo (artículo 10 del <a href="https://www.boe.es/buscar/act.php?id=BOE-A-2026-20823" rel="noopener">Real Decreto-ley 29/2026</a>). La calculadora ya usa los nuevos. Tu ayuntamiento puede aprobar coeficientes más bajos, pero no más altos. Si vendiste antes de esa fecha, escribe en «Coeficiente» el que estuviera vigente entonces.</p>
<div class="scroll"><table><thead><tr><th>Años completos</th><th>Coeficiente máximo</th></tr></thead><tbody><tr><td>Menos de 1 año</td><td>0,17</td></tr><tr><td>1 año</td><td>0,16</td></tr><tr><td>2 años</td><td>0,16</td></tr><tr><td>3 años</td><td>0,17</td></tr><tr><td>4 años</td><td>0,17</td></tr><tr><td>5 años</td><td>0,19</td></tr><tr><td>6 años</td><td>0,21</td></tr><tr><td>7 años</td><td>0,23</td></tr><tr><td>8 años</td><td>0,24</td></tr><tr><td>9 años</td><td>0,25</td></tr><tr><td>10 años</td><td>0,22</td></tr><tr><td>11 años</td><td>0,18</td></tr><tr><td>12 años</td><td>0,14</td></tr><tr><td>13 años</td><td>0,12</td></tr><tr><td>14 años</td><td>0,11</td></tr><tr><td>15 años</td><td>0,11</td></tr><tr><td>16 años</td><td>0,11</td></tr><tr><td>17 años</td><td>0,11</td></tr><tr><td>18 años</td><td>0,13</td></tr><tr><td>19 años</td><td>0,20</td></tr><tr><td>20 años o más</td><td>0,30</td></tr></tbody></table></div><p>Solo cuentan los años completos. Si han pasado menos de doce meses, el coeficiente se reparte por meses completos.</p>
<h2>Plazo para pagarla</h2><p>En una venta tienes 30 días hábiles desde la firma para presentarla en el ayuntamiento. En una herencia son seis meses, prorrogables hasta un año si lo pides.</p>
<p>Además de este impuesto, la ganancia tributa en el IRPF: calcúlalo en <a href="/calculadora-venta-piso-hacienda">cuánto pagas a Hacienda al vender</a>, o mira <a href="/calculadora-cuanto-me-queda-al-vender-piso">cuánto te queda limpio de la venta</a>.</p>''',
  faq=[('¿Dónde veo el valor catastral del suelo?','En el recibo del IBI o en la Sede Electrónica del Catastro.'),
       ('¿En herencias también se paga?','Sí, la paga el heredero, con un plazo de seis meses desde el fallecimiento (prorrogable).')]),
 dict(slug='calculadora-sueldo-neto', calc='sueldo', cat='Trabajo',
  title='Calculadora de sueldo neto 2026: de bruto a neto',
  h1='Calculadora de sueldo neto', short='Pasa tu salario bruto anual a neto mensual.',
  form=f('bruto','Salario bruto anual',30000,'€')+sel('pagas','Número de pagas',[('14','14 pagas'),('12','12 pagas')])+f('hijos','Hijos menores de 25 a cargo',0,'','1'),
  body='''<h2>Qué se descuenta del bruto</h2><p>De tu salario bruto se descuentan dos cosas: la cotización a la Seguridad Social (6,5 % en 2026, contando el Mecanismo de Equidad Intergeneracional) y la retención del IRPF, que depende de tu sueldo, tu situación familiar y tu comunidad autónoma.</p>
<h2>Es una estimación</h2><p>El cálculo usa la escala estatal más una escala autonómica media. La retención real de tu nómina puede variar unos puntos según tu comunidad y lo que hayas comunicado a tu empresa en el modelo 145. Al hacer la declaración de la renta se ajusta la diferencia.</p>''',
  faq=[('¿Es mejor cobrar en 12 o en 14 pagas?','Cobras lo mismo al año. Con 14 pagas, cada nómina mensual es menor pero recibes dos pagas extra.'),
       ('¿Por qué mi retención es distinta?','Porque la empresa aplica tu situación personal (hijos, discapacidad, pensiones compensatorias) y la escala de tu comunidad.')]),
 dict(slug='calculadora-cuota-autonomos', calc='autonomos', cat='Trabajo',
  title='Cuota de autónomos 2026: calculadora por tramos de ingresos',
  h1='Calculadora de la cuota de autónomos', short='Qué tramo te corresponde según tus rendimientos netos.',
  form=f('ingresos','Ingresos mensuales (sin IVA)',2500,'€')+f('gastosm','Gastos deducibles mensuales',400,'€')+chk('plana','Primer año con tarifa plana (80 €/mes)'),
  body='''<h2>Cómo funciona el sistema por ingresos</h2><p>Desde 2023 los autónomos cotizan según sus rendimientos netos: ingresos menos gastos deducibles, menos un 7 % adicional de gastos genéricos (3 % si eres autónomo societario). Con ese rendimiento mensual se busca el tramo en una tabla de 15 tramos, y la cuota es la base mínima del tramo por el tipo de cotización (31,5 % en 2026).</p>
<h2>Regularización</h2><p>Durante el año eliges un tramo provisional. Cuando Hacienda conoce tus rendimientos reales, la Seguridad Social te devuelve o te reclama la diferencia.</p>''',
  faq=[('¿Qué es la tarifa plana?','Una cuota reducida de 80 € al mes durante los primeros 12 meses para nuevos autónomos, prorrogable otros 12 si los rendimientos no superan el salario mínimo.'),
       ('¿Puedo cotizar por una base superior?','Sí, puedes elegir cualquier base entre la mínima y la máxima de tu tramo para mejorar tu futura pensión o prestaciones.')]),
 dict(slug='calculadora-finiquito', calc='finiquito', cat='Trabajo',
  title='Calculadora de finiquito e indemnización 2026',
  h1='Calculadora de finiquito', short='Salario pendiente, vacaciones, pagas extra e indemnización.',
  form=f('salario','Salario bruto anual',28000,'€')+sel('pagas','Pagas',[('14','14 pagas (extras sin prorratear)'),('12','12 pagas (extras prorrateadas)')])+f('diasmes','Días trabajados este mes',15,'días','1')
   +f('vacaciones','Días de vacaciones pendientes',8,'días','1')+f('diasextra','Días desde la última paga extra',150,'días','1')+f('antig','Antigüedad',3.5,'años','0.1')
   +sel('tipo','Motivo del fin del contrato',[('voluntaria','Baja voluntaria'),('temporal','Fin de contrato temporal'),('objetivo','Despido objetivo'),('improcedente','Despido improcedente')]),
  body='''<h2>Finiquito e indemnización no son lo mismo</h2><p>El finiquito lo cobras siempre que termina la relación laboral: el salario de los días trabajados del mes, las vacaciones no disfrutadas y la parte proporcional de las pagas extra. La indemnización solo corresponde en algunos casos:</p>
<ul><li>Fin de contrato temporal: 12 días de salario por año trabajado.</li><li>Despido objetivo: 20 días por año, con un máximo de 12 mensualidades.</li><li>Despido improcedente: 33 días por año, con un máximo de 24 mensualidades (los periodos anteriores a 2012 se calculan a 45 días).</li></ul>''',
  faq=[('¿Tengo que firmar el finiquito?','Puedes firmarlo con «no conforme» si no estás de acuerdo con las cantidades; así conservas el derecho a reclamar.'),
       ('¿La indemnización tributa en el IRPF?','La indemnización por despido está exenta hasta el mínimo obligatorio fijado por el Estatuto de los Trabajadores, con un máximo de 180.000 €.')]),
]


# Enlaces de afiliado: pega aquí la URL de cada programa cuando te acepten. Vacío = el bloque no se muestra.
AFILIADOS = {'seguro_impago': ''}

GUIDES = [
 dict(slug='guia-seguro-impago-alquiler', cat='Guías',
  title='Seguro de impago de alquiler: qué cubre, cuánto cuesta y cómo elegirlo',
  h1='Seguro de impago de alquiler: cómo elegir uno', short='Qué cubre, cuánto cuesta y qué mirar antes de contratarlo.',
  aff='seguro_impago', aff_txt='Compara presupuestos de seguro de impago',
  body='''<p>Un seguro de impago te paga el alquiler si tu inquilino deja de hacerlo y se encarga del proceso legal para recuperar la vivienda. Es el seguro que más tranquilidad da a un casero, y también el que más letra pequeña tiene.</p>
<h2>Qué cubre normalmente</h2><ul><li><b>Impago de rentas:</b> entre 6 y 12 mensualidades, según la póliza.</li><li><b>Defensa jurídica:</b> abogado y procurador para el desahucio y la reclamación de deudas.</li><li><b>Actos vandálicos:</b> daños causados por el inquilino, con un límite.</li><li><b>Suministros impagados</b> en algunas pólizas.</li></ul>
<h2>Cuánto cuesta</h2><p>Lo habitual es entre un 3 % y un 5 % de la renta anual. Para un alquiler de 850 € al mes, entre 300 y 500 € al año. El precio es deducible en la declaración de la renta como gasto del alquiler.</p>
<h2>Qué comparar antes de contratar</h2>
<div class="scroll"><table><thead><tr><th>Punto</th><th>Qué preguntar</th></tr></thead><tbody>
<tr><td>Carencia</td><td>¿Desde cuándo cubre? Algunas pólizas no pagan impagos del primer mes o los primeros meses.</td></tr>
<tr><td>Mensualidades cubiertas</td><td>¿6, 9 o 12? ¿Hay límite por mensualidad?</td></tr>
<tr><td>Momento del pago</td><td>¿Pagan desde el primer impago o cuando hay sentencia?</td></tr>
<tr><td>Estudio del inquilino</td><td>¿Exigen aprobar al inquilino antes? ¿Qué documentación piden?</td></tr>
<tr><td>Franquicia</td><td>¿Cuántos meses de impago asumes tú antes de que pague el seguro?</td></tr>
<tr><td>Daños</td><td>¿Cubre actos vandálicos? ¿Con qué límite?</td></tr>
</tbody></table></div>
<h2>Alternativas</h2><p>La fianza (una mensualidad, obligatoria) y las garantías adicionales (hasta dos mensualidades) cubren poco si el impago se alarga. Un aval bancario del inquilino es otra opción, pero pocos inquilinos lo aceptan. Lo más eficaz es combinar una buena selección del inquilino con el seguro.</p>
<p>¿Quieres saber cuánto te queda limpio después del seguro? Usa el <a href="calculadora-hipoteca.html">simulador de hipoteca</a> y los <a href="gastos-compra-vivienda.html">gastos de compra</a> para echar las cuentas del piso.</p>''',
  faq=[('¿El seguro de impago lo paga el casero o el inquilino?','Lo contrata y lo paga el propietario, que es quien queda asegurado. Si te planteas repercutirlo al inquilino, no puedes exigírselo: desde el 8 de octubre de 2026, el artículo 36.5 de la LAU prohíbe obligar al inquilino a contratar un seguro de impago.'),
       ('¿Es deducible en la renta?','Sí. La prima del seguro es un gasto deducible del rendimiento del alquiler.')]),
]

def guide(p):
    faq_ld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in p['faq']]}, ensure_ascii=False)
    faq = ''.join(f'<details><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>' for q, a in p['faq'])
    url = AFILIADOS.get(p.get('aff'), '')
    aff = (f'<aside class="aff"><b>{p["aff_txt"]}</b><a class="cta" href="{html.escape(url)}" rel="sponsored noopener">Pedir presupuesto</a>'
           '<small>Enlace de afiliado: si contratas, recibimos una comisión sin coste para ti.</small></aside>') if url else ''
    rel = ''.join(f'<li><a href="{x["slug"]}.html">{x["h1"]}</a></li>' for x in PAGES)
    return f'''<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{p["title"]} | {SITE}</title><meta name="description" content="{p["short"]}">
<link rel="canonical" href="{DOMAIN}/{p["slug"]}"><link rel="stylesheet" href="style.css">
<script type="application/ld+json">{faq_ld}</script></head>
<body><header class="top"><a class="logo" href="index.html">{SITE}</a><span>{p["cat"]}</span></header>
<main><article class="txt guide"><h1>{p["h1"]}</h1><p class="intro-p">{p["short"]}</p>{aff}{p["body"]}<h2>Preguntas frecuentes</h2>{faq}
<p class="rev">Revisado en {REV}. Información general: no sustituye el asesoramiento de un profesional.</p></article>
<aside class="rel"><h2>Calculadoras</h2><ul>{rel}</ul></aside></main>
<footer><a href="index.html">{SITE}</a><a href="aviso-legal.html">Aviso legal y privacidad</a></footer></body></html>'''

CSS = open(os.path.join(HERE, 'style.css')).read()

def page(p):
    faq_ld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in p['faq']]}, ensure_ascii=False)
    faq = ''.join(f'<details><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>' for q, a in p['faq'])
    rel = ''.join(f'<li><a href="{x["slug"]}.html">{x["h1"]}</a></li>' for x in PAGES if x['slug'] != p['slug'])
    return f'''<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{p["title"]} | {SITE}</title><meta name="description" content="{p["short"]} Gratis y actualizada a {REV}.">
<link rel="canonical" href="{DOMAIN}/{p["slug"]}"><link rel="stylesheet" href="style.css">
<script type="application/ld+json">{faq_ld}</script></head>
<body data-calc="{p["calc"]}"><header class="top"><a class="logo" href="index.html">{SITE}</a><span>{p["cat"]}</span></header>
<main><section class="tool"><div class="intro"><h1>{p["h1"]}</h1><p>{p["short"]}</p></div>
<form class="form" onsubmit="return false">{p["form"]}</form><div class="res" id="out" aria-live="polite"></div></section>
{p.get("extra","")}<article class="txt">{p["body"]}<h2>Preguntas frecuentes</h2>{faq}
<p class="rev">Datos revisados en {REV}. Resultado orientativo: no sustituye el asesoramiento de un profesional.</p></article>
<aside class="rel"><h2>Otras calculadoras</h2><ul>{rel}</ul></aside></main>
<footer><a href="index.html">{SITE}</a><a href="aviso-legal.html">Aviso legal y privacidad</a></footer>
<script src="calc.js"></script></body></html>'''

def index():
    gcards = ''.join(f'<a class="card" href="{p["slug"]}.html"><span>{p["cat"]}</span><b>{p["h1"]}</b><small>{p["short"]}</small></a>' for p in GUIDES)
    cards = ''.join(f'<a class="card" href="{p["slug"]}.html"><span>{p["cat"]}</span><b>{p["h1"]}</b><small>{p["short"]}</small></a>' for p in PAGES)
    return f'''<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{SITE}: calculadoras de vivienda, impuestos y sueldo</title><meta name="description" content="Calculadoras gratuitas y actualizadas: hipoteca, ITP, gastos de compra, plusvalía, sueldo neto, cuota de autónomos y finiquito.">
<link rel="canonical" href="{DOMAIN}/"><link rel="stylesheet" href="style.css"></head><body>
<header class="top"><a class="logo" href="index.html">{SITE}</a></header><main>
<section class="hero"><h1>Calcula antes de firmar</h1><p>Calculadoras gratuitas de vivienda, sueldo e impuestos, con la normativa de {REV}. Funcionan en tu navegador y no piden registro.</p></section>
<section class="grid">{cards}</section>
<h2>Guías</h2><section class="grid">{gcards}</section></main>
<footer><a href="aviso-legal.html">Aviso legal y privacidad</a></footer></body></html>'''

def legal():
    return f'''<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Aviso legal | {SITE}</title><meta name="description" content="Titular, condiciones de uso y privacidad de {SITE}."><link rel="stylesheet" href="style.css"><meta name="robots" content="noindex"></head><body>
<header class="top"><a class="logo" href="index.html">{SITE}</a></header><main><article class="txt">
<h1>Aviso legal y privacidad</h1><p><b>Titular:</b> [NOMBRE Y NIF DEL TITULAR]<br><b>Contacto:</b> [EMAIL DE CONTACTO]</p>
<p>Los resultados de las calculadoras son orientativos y no constituyen asesoramiento fiscal, financiero ni laboral.</p>
<p>Las calculadoras funcionan en tu navegador: los datos que introduces no se envían ni se guardan.</p>
<p>Esta web puede mostrar publicidad y enlaces de afiliado, que se identifican como tales.</p></article></main></body></html>'''

if __name__ == '__main__':
    shutil.rmtree(DIST, ignore_errors=True); os.makedirs(DIST)
    for p in GUIDES:
        open(os.path.join(DIST, p['slug'] + '.html'), 'w').write(guide(p))
    for p in PAGES:
        open(os.path.join(DIST, p['slug'] + '.html'), 'w').write(page(p))
    open(os.path.join(DIST, 'index.html'), 'w').write(index())
    open(os.path.join(DIST, 'aviso-legal.html'), 'w').write(legal())
    shutil.copy(os.path.join(HERE, 'calc.js'), DIST); open(os.path.join(DIST, 'style.css'), 'w').write(CSS)
    open(os.path.join(DIST, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n')
    urls = ''.join(f'<url><loc>{DOMAIN}/{p["slug"]}</loc></url>' for p in PAGES + GUIDES)
    open(os.path.join(DIST, 'sitemap.xml'), 'w').write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>{DOMAIN}/</loc></url>{urls}</urlset>')
    print('OK', len(PAGES), 'calculadoras ->', os.path.abspath(DIST))
