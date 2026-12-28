#!/usr/bin/env python3
"""Genera las páginas de public/ a partir de src/*.html.

Cada archivo de src/ empieza con un bloque JSON entre <!--meta y -->:
  slug, title, h1, desc, lead, faq [[pregunta, respuesta], ...]
Después va el cuerpo de la calculadora (HTML) y, tras <!--script-->, su JS.

Uso (desde la raíz del repositorio): python3 scripts/generar.py
Genera index, calculadora-hipoteca y calculadora-subida-alquiler, y el sitemap completo.
Las demás calculadoras salen de scripts/secciones.py.
"""
import hashlib, html, json, pathlib, re

RAIZ = pathlib.Path(__file__).resolve().parent.parent
SRC, PUB = RAIZ / "src", RAIZ / "public"
DOMINIO = "https://calculadorapisos.com"
FECHA = "2026-12-01"

# Todas las calculadoras de la web: (slug, nombre, descripción corta).
# Las de src/ las genera este script; ITP, gastos de compra y plusvalía, scripts/secciones.py.
CALCULADORAS = [
    ("", "Rentabilidad de un alquiler", "Bruta, neta, cashflow y retorno sobre tu dinero."),
    ("comprar-piso-paso-a-paso", "Comprar un piso, paso a paso", "Precio máximo, gastos e ITP, hipoteca y rentabilidad, encadenados."),
    ("calculadora-hipoteca", "Hipoteca", "Cuota mensual, intereses totales y cuadro de amortización."),
    ("calculadora-cuanto-me-presta-el-banco", "Cuánto me presta el banco", "Precio máximo de vivienda según tus ingresos y ahorros."),
    ("calculadora-euribor-hipoteca", "Euríbor e hipoteca variable", "Cuánto sube o baja tu cuota en la próxima revisión."),
    ("calculadora-ahorro-comprar-piso", "Ahorro para comprar un piso", "Entrada, impuestos y gastos en tu comunidad, y cuándo los tendrás."),
    ("calculadora-amortizacion-anticipada", "Amortización anticipada", "Cuánto ahorras adelantando dinero: menos cuota o menos plazo."),
    ("calculadora-cambiar-hipoteca-de-banco", "Cambiar la hipoteca de banco", "Si compensa la subrogación o la novación, con comisión, gastos y vinculaciones."),
    ("calculadora-comprar-o-alquilar", "¿Comprar o alquilar?", "Lo que te cuesta cada opción a lo largo de los años."),
    ("calculadora-precio-maximo", "Precio máximo para invertir", "Lo máximo que puedes pagar para lograr la rentabilidad que buscas."),
    ("gastos-compra-vivienda", "Gastos de compra", "Impuestos por comunidad, notaría, registro y gestoría."),
    ("calculadora-itp", "ITP", "Impuesto de Transmisiones Patrimoniales por comunidad."),
    ("calculadora-gastos-vivienda-nueva", "Vivienda nueva: IVA y AJD", "Impuestos y gastos de comprar una vivienda de obra nueva."),
    ("calculadora-cuanto-me-queda-al-vender-piso", "Cuánto me queda al vender", "Lo que te llega tras agencia, hipoteca, plusvalía e IRPF."),
    ("calculadora-plusvalia-municipal", "Plusvalía municipal", "Lo que cobra el ayuntamiento al vender."),
    ("calculadora-cuanto-alquiler-puedo-pagar", "Cuánto alquiler puedo pagar", "Renta máxima según tu sueldo y dinero para entrar a vivir."),
    ("calculadora-devolucion-fianza-alquiler", "Devolución de la fianza", "Cuánto te deben devolver al dejar el piso y los intereses si se retrasan."),
    ("calculadora-subida-alquiler", "Subida del alquiler", "Nueva renta tras la actualización anual del contrato."),
    ("calculadora-irpf-alquiler", "IRPF del alquiler", "Lo que pagarás a Hacienda por la renta de tu piso."),
    ("calculadora-venta-piso-hacienda", "Vender un piso: Hacienda", "Ganancia patrimonial e IRPF al vender una vivienda."),
    ("calculadora-rentabilidad-garaje-trastero", "Garaje o trastero", "Rentabilidad de comprar una plaza de garaje o un trastero para alquilar."),
    ("calculadora-alquiler-por-habitaciones", "Por habitaciones o entero", "Qué rinde más: alquilar el piso completo o por habitaciones."),
    ("calculadora-reforma-alquiler", "¿Compensa reformar?", "En cuánto tiempo recuperas una reforma con la subida de la renta."),
    ("calculadora-alquiler-turistico-o-larga-duracion", "Turístico o larga duración", "Qué te deja más al año y a partir de qué ocupación compensa el turístico."),
]
PAGINAS = [(s, n) for s, n, _ in CALCULADORAS]
DESC_CORTA = {s: d for s, _, d in CALCULADORAS}
# Guías que no salen de src/guias/ (las genera scripts/secciones.py).
GUIAS_EXTERNAS = [("guia-seguro-impago-alquiler", "El seguro de impago del alquiler", "Qué cubre, cuánto cuesta y cuándo compensa.")]
# Lo que quiere hacer quien entra: sirve para la portada, el índice de calculadoras y las páginas relacionadas.
# (id, título, frase, calculadoras, guías). Una página puede estar en varios grupos; manda el primero.
GRUPOS = [
    ("comprar", "Comprar una casa", "Cuánto necesitas, cuánto te prestan y qué impuestos pagas.",
     ["comprar-piso-paso-a-paso", "calculadora-ahorro-comprar-piso", "calculadora-cuanto-me-presta-el-banco", "gastos-compra-vivienda", "calculadora-itp",
      "calculadora-gastos-vivienda-nueva", "calculadora-comprar-o-alquilar"],
     ["guia-contrato-arras", "guia-valor-de-referencia-catastro"]),
    ("hipoteca", "Elegir o mejorar la hipoteca", "La cuota, la próxima revisión y si compensa adelantar dinero o cambiar de banco.",
     ["calculadora-hipoteca", "calculadora-euribor-hipoteca", "calculadora-amortizacion-anticipada", "calculadora-cambiar-hipoteca-de-banco"],
     ["guia-hipoteca-fija-variable-mixta", "guia-glosario-hipotecario"]),
    ("invertir", "Invertir en un piso para alquilar", "La rentabilidad real antes de comprar.",
     ["", "calculadora-precio-maximo", "calculadora-alquiler-por-habitaciones", "calculadora-alquiler-turistico-o-larga-duracion", "calculadora-reforma-alquiler",
      "calculadora-rentabilidad-garaje-trastero"],
     ["guia-rentabilidad-alquiler", "guia-comprar-piso-para-alquilar"]),
    ("casero", "Llevar un piso alquilado", "Subir la renta, declarar el alquiler y saber qué gastos te tocan.",
     ["calculadora-subida-alquiler", "calculadora-irpf-alquiler"],
     ["guia-quien-paga-gastos-alquiler", "guia-gastos-deducibles-alquiler", "guia-actualizacion-alquiler-ipc-irav", "guia-seguro-impago-alquiler"]),
    ("inquilino", "Vivir de alquiler", "Qué renta puedes pagar, cuánto dura el contrato y qué te pueden cobrar.",
     ["calculadora-cuanto-alquiler-puedo-pagar", "calculadora-subida-alquiler", "calculadora-devolucion-fianza-alquiler"],
     ["guia-prorroga-alquiler", "guia-duracion-contrato-alquiler", "guia-quien-paga-gastos-alquiler", "guia-fianza-alquiler"]),
    ("vender", "Vender un piso", "Lo que te queda después de impuestos y gastos.",
     ["calculadora-cuanto-me-queda-al-vender-piso", "calculadora-plusvalia-municipal", "calculadora-venta-piso-hacienda"],
     ["guia-vender-piso-documentos-gastos", "guia-exencion-reinversion-vivienda"]),
]
# Menú de la cabecera
NAV = [("", "Rentabilidad"), ("calculadora-hipoteca", "Hipoteca"), ("gastos-compra-vivienda", "Gastos de compra"),
       ("calculadora-comprar-o-alquilar", "Comprar o alquilar"), ("calculadoras", "Más calculadoras"), ("guias", "Guías"), ("tienda", "Tienda")]
EXTRA_SITEMAP = ["tienda", "insertar-calculadora", "guia-seguro-impago-alquiler", "aviso-legal", "privacidad", "cookies", "condiciones-de-venta"]

# Google AdSense (el identificador de editor no es secreto). Va en el <head> de todas las páginas.
ADSENSE = '<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-2923855278815770" crossorigin="anonymous"></script>'
# Cloudflare Web Analytics (sin cookies). Va pegado a ADSENSE para que salga en todas las páginas generadas.
# Contador manual de Cloudflare Web Analytics quitado el 14/12/2026: junto al automático de Cloudflare (mismo token) dejaba de contar visitas.
CF_BEACON = ''
ADSENSE += CF_BEACON

# Datos del titular para las páginas legales (src/legal/). Los dio el propietario el 01/12/2026.
TITULAR = {
    "nombre": "José Manuel Álvarez Fernández",
    "nif": "79038625E",
    "domicilio": "Málaga (España)",
    "correo": "josemaa123456789@gmail.com",
}
LEGALES = [("aviso-legal", "Aviso legal"), ("privacidad", "Privacidad"), ("cookies", "Cookies"), ("condiciones-de-venta", "Condiciones de venta")]
PIE_LEGAL = (" · ".join(f'<a href="/{s}">{n}</a>' for s, n in LEGALES)
             # AdSense pide una forma de contacto visible en todas las páginas.
             + f' · <a href="mailto:{TITULAR["correo"]}">Contacto</a>'
             # Reabre el aviso de cookies de Google (AdSense); si no ha cargado, lleva a la política de cookies.
             + ' · <a href="/cookies" onclick="if(window.googlefc){googlefc.callbackQueue=googlefc.callbackQueue||[];'
               'googlefc.callbackQueue.push({CONSENT_DATA_READY:function(){googlefc.showRevocationMessage()}});return false}">Configurar cookies</a>')

ICONO = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E"
         "%3Crect width='32' height='32' rx='7' fill='%231F5F4A'/%3E"
         "%3Cpath d='M8 16l8-7 8 7v8h-5v-5h-6v5H8z' fill='%23F2BE4A'/%3E%3C/svg%3E")
CASA = ("<svg width='16' height='16' viewBox='0 0 24 24' aria-hidden='true'>"
        "<path d='M3 11l9-8 9 8v10h-6v-6H9v6H3z' fill='#1F5F4A'/></svg>")


def fachada():
    """Tres ventanas con persiana verde a medio bajar y balcón; en el del centro, el cartel de SE ALQUILA."""
    v = []
    for i, x in enumerate((24, 156, 288)):
        baja = (46, 70, 34)[i]  # cuánto está bajada la persiana
        v.append(
            f'<rect x="{x-8}" y="22" width="104" height="8" fill="#E2A936"/>'  # dintel
            f'<rect x="{x}" y="34" width="88" height="150" fill="#fff"/>'
            f'<rect x="{x+6}" y="40" width="76" height="138" fill="#BFDCE6"/>'
            f'<rect x="{x+6}" y="40" width="76" height="{baja}" fill="#1F5F4A"/>'
            + "".join(f'<rect x="{x+6}" y="{40+k}" width="76" height="1.6" fill="#174A3A"/>' for k in range(6, baja, 6))
            + f'<rect x="{x+42}" y="{40+baja}" width="4" height="{138-baja}" fill="#fff"/>'  # parteluz
            f'<rect x="{x-10}" y="184" width="108" height="7" fill="#1B2A28"/>'  # suelo del balcón
            f'<rect x="{x-10}" y="150" width="108" height="3" fill="#1B2A28"/>'
            + "".join(f'<rect x="{x-10+k}" y="150" width="2.4" height="36" fill="#1B2A28"/>' for k in range(0, 109, 9))
        )
    maceta = ('<rect x="40" y="136" width="22" height="15" fill="#B5402E"/>'
              '<circle cx="45" cy="130" r="6" fill="#D9534F"/><circle cx="56" cy="128" r="7" fill="#E26A5A"/>'
              '<circle cx="50" cy="122" r="5" fill="#D9534F"/><rect x="42" y="132" width="18" height="4" fill="#2F7D55"/>')
    cartel = ('<g transform="rotate(-4 200 162)"><rect x="168" y="150" width="64" height="26" rx="2" fill="#fff" stroke="#1B2A28" stroke-width="1.5"/>'
              '<text x="200" y="168" text-anchor="middle" font-family="Bitter,Georgia,serif" font-weight="700" font-size="11" fill="#1F5F4A">SE ALQUILA</text></g>')
    return ('<svg viewBox="0 0 400 200" preserveAspectRatio="xMidYMax slice" aria-hidden="true" focusable="false">'
            + "".join(v) + maceta + cartel + '</svg>')


def url(slug):
    return f"{DOMINIO}/{slug}"


def cabecera(slug):
    actual = ' aria-current="page"'
    marca = slug
    if slug not in [s for s, _ in NAV]:
        if slug.startswith("gastos-compr"):
            marca = "gastos-compra-vivienda"
        elif slug in DESC_CORTA:
            marca = "calculadoras"
        elif slug.startswith("guia"):
            marca = "guias"
    enlaces = "".join('<a href="/{}"{}>{}</a>'.format(s, actual if s == marca else "", n) for s, n in NAV)
    return (f'<header class="hdr"><div class="wrap"><a class="logo" href="/"><i>{CASA}</i>'
            f'<span>calculadora<b>pisos</b></span></a><nav class="nav" aria-label="Menú">{enlaces}</nav></div></header>')


PLANTILLA = """
<section class="band" id="plantilla"><div class="wrap tpl">
<div>
<h2 class="s">¿Ya tienes pisos alquilados? Llévalos en una hoja</h2>
<p>La plantilla de gestión de alquileres para Excel y Google Sheets apunta cada cobro y cada gasto, y calcula sola la rentabilidad real de cada piso, el cashflow, la ocupación y los contratos que vencen.</p>
<ul><li>Hasta 10 inmuebles</li><li>Cobros mes a mes y registro de gastos por categoría</li><li>Resumen anual con gráfico y aviso de fin de contrato</li></ul>
<a class="buy" href="#plantilla">Comprar la plantilla · 9 €</a>
<p class="note">Pago seguro con Stripe. Descarga inmediata, sin suscripción. <a href="/tienda">Ver todos los detalles</a>.</p>
</div>
<div class="sheet scroll" aria-hidden="true">
<div class="tabs"><span>Resumen</span><span>Inmuebles</span><span>Cobros</span><span>Gastos</span></div>
<table><tr><th>Piso</th><th>Ingresos</th><th>Gastos</th><th>Neta</th><th>Ocup.</th></tr>
<tr><td>P1 · Calle Mayor</td><td>10.200 €</td><td>978 €</td><td>5,3 %</td><td>100 %</td></tr>
<tr><td>P2 · Av. del Puerto</td><td>6.050 €</td><td>385 €</td><td>5,3 %</td><td>92 %</td></tr></table>
<p class="note" style="padding:8px 9px;margin:0">Datos de ejemplo.</p>
</div>
</div></section>"""


def ver(nombre):
    """Versión de un CSS o JS de public/ según su contenido: al cambiar el archivo, el navegador pide el nuevo."""
    return hashlib.md5((PUB / nombre).read_bytes()).hexdigest()[:8]


FUENTES = "".join(f'<link rel="preload" href="/fonts/{f}.woff2" as="font" type="font/woff2" crossorigin>' for f in ("figtree", "bitter"))


def estilos():
    return (f'{FUENTES}\n<link rel="stylesheet" href="/estilo.css?v={ver("estilo.css")}">\n'
            f'<link rel="stylesheet" href="/cabecera.css?v={ver("cabecera.css")}">')


_nombres = {}


def nombre_y_desc(slug):
    """(nombre, descripción) de cualquier calculadora o guía."""
    if not _nombres:
        _nombres.update({s: (n, d) for s, n, d in CALCULADORAS + GUIAS_EXTERNAS})
        _nombres.update({s: (n, m.get("corta") or d) for s, n, d, m, _ in leer_guias()})
    return _nombres[slug]


def grupo_de(slug):
    if slug.startswith("gastos-compr"):
        return GRUPOS[0]
    return next((g for g in GRUPOS if slug in g[3] + g[4]), None)


def relacionadas(slug, n=6):
    """Páginas del mismo tema: calculadoras y guías de su grupo, alternadas, y de los siguientes si faltan."""
    g = grupo_de(slug)
    orden = ([g] if g else []) + [x for x in GRUPOS if x is not g and slug in x[3] + x[4]]
    out = []
    for x in orden:
        c, gu = [s for s in x[3] if s != slug], [s for s in x[4] if s != slug]
        gu_max = gu[:max(2, n - len(c))]
        out += [s for s in c[:n - len(gu_max)] + gu_max if s not in out]
    for x in GRUPOS:
        if len(out) >= n:
            break
        out += [s for s in x[3][:1] if s != slug and s not in out]
    return out[:n]


def otras(slug):
    items = [(s, *nombre_y_desc(s)) for s in relacionadas(slug)]
    return (f'<section class="band alt"><div class="wrap"><h2 class="s">Sigue por aquí</h2>{tarjetas(items)}'
            '<p class="note" style="margin-top:14px"><a href="/calculadoras">Todas las calculadoras</a> · <a href="/gastos-compra-por-comunidad">Gastos de compra en cada comunidad</a> · <a href="/guias">Todas las guías</a></p></div></section>')


def que_quieres_hacer():
    """Portada: seis tarjetas por lo que quiere hacer el visitante."""
    out = ""
    for id_, titulo, frase, calc, gui in GRUPOS:
        filas = "".join(f'<li><a href="/{s}">{nombre_y_desc(s)[0]}</a></li>' for s in (calc[:4] + gui[:max(1, 5 - len(calc[:4]))]) if s)
        out += f'<div class="tema"><h3><a href="/calculadoras#{id_}">{titulo}</a></h3><p>{frase}</p><ul>{filas}</ul></div>'
    return ('<section class="band alt"><div class="wrap"><h2 class="s">¿Qué quieres hacer?</h2>'
            f'<div class="temas">{out}</div></div></section>')


def migas(slug, nombre):
    """Ruta de navegación visible y su BreadcrumbList. La portada no lleva."""
    if not slug:
        return "", None
    if slug.startswith("gastos-comprar-piso-"):
        medio = [("gastos-compra-por-comunidad", "Gastos por comunidad")]
    elif slug in DESC_CORTA or slug == "gastos-compra-por-comunidad" or slug == "insertar-calculadora":
        medio = [("calculadoras", "Calculadoras")]
    elif slug.startswith("guia-"):
        medio = [("guias", "Guías")]
    else:
        medio = []
    ruta = [("", "Inicio")] + medio
    vis = ('<nav class="migas" aria-label="Ruta">' + "".join(f'<a href="/{s}">{n}</a><i aria-hidden="true">›</i>' for s, n in ruta)
           + f'<span aria-current="page">{nombre}</span></nav>')
    ld = {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": url(s)} for i, (s, n) in enumerate(ruta + [(slug, nombre)])]}
    return vis, ld


def compartir(slug):
    """Botones bajo la calculadora. El enlace lleva las cifras tras la almohadilla: no llegan a ningún servidor."""
    ins = f' <a href="/insertar-calculadora#{slug or "rentabilidad"}">Ponla en tu web</a>'
    return ('<div class="compartir"><b>Comparte este cálculo</b><button type="button" id="cp-link">Copiar enlace</button>'
            '<a id="cp-wa" href="https://wa.me/" target="_blank" rel="noopener nofollow">WhatsApp</a>'
            f'{ins}<span id="cp-ok" role="status"></span></div>')


def faq_html(faq):
    qs = "".join(f"<details class=\"q\"><summary>{q}</summary><p>{a}</p></details>" for q, a in faq)
    return f'<section class="band"><div class="wrap"><h2 class="s">Preguntas frecuentes</h2>{qs}</div></section>'


def nombre_miga(m):
    return m.get("miga") or (nombre_y_desc(m["slug"])[0] if m["slug"] in DESC_CORTA else m["h1"])


def jsonld(m):
    grafo = [{"@type": "WebApplication", "name": m["h1"], "url": url(m["slug"]),
              "applicationCategory": "FinanceApplication", "operatingSystem": "Web", "inLanguage": "es",
              "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"}}]
    if not m["slug"]:
        grafo += [{"@type": "WebSite", "name": "calculadorapisos.com", "alternateName": "Calculadora de Pisos", "url": url(""), "inLanguage": "es"},
                  {"@type": "Organization", "name": "calculadorapisos.com", "url": url(""), "logo": url("img/portada.png")}]
    miga = migas(m["slug"], nombre_miga(m))[1]
    if miga:
        grafo.append(miga)
    if m.get("faq"):
        grafo.append({"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub("<[^>]+>", "", a)}}
            for q, a in m["faq"]]})
    return json.dumps({"@context": "https://schema.org", "@graph": grafo}, ensure_ascii=False)


# Enlace a la web hermana con el precio oficial del alquiler por municipio (SERPAVI), solo donde ayuda al cálculo.
PRECIO_REAL = "https://preciorealdelalquiler.com/"
INDEXNOW_KEY = "c81f5e2a9b4d7360e1a8f3c5d9b2e74a"
CON_PRECIO_REAL = {"", "calculadora-alquiler-turistico-o-larga-duracion", "calculadora-alquiler-por-habitaciones", "calculadora-comprar-o-alquilar", "calculadora-cuanto-alquiler-puedo-pagar",
                   "calculadora-subida-alquiler", "calculadora-precio-maximo", "calculadora-reforma-alquiler", "calculadora-irpf-alquiler",
                   # guías en las que hace falta saber la renta de la zona
                   "guia-rentabilidad-alquiler", "guia-comprar-piso-para-alquilar", "guia-actualizacion-alquiler-ipc-irav"}
# Última fecha en que cambió cada página, si no es FECHA (para que IndexNow avise solo de lo cambiado).
CAMBIOS = {**dict.fromkeys(["", "calculadoras", "guias", "insertar-calculadora", "calculadora-ahorro-comprar-piso", "calculadora-gastos-vivienda-nueva",
                            "calculadora-cuanto-me-queda-al-vender-piso", "calculadora-irpf-alquiler", "calculadora-subida-alquiler",
                            "calculadora-alquiler-por-habitaciones", "calculadora-plusvalia-municipal", "calculadora-itp", "gastos-compra-vivienda",
                            "guia-seguro-impago-alquiler", "privacidad"], "2026-12-22"),
           "guia-rentabilidad-alquiler": "2026-12-18", "guia-comprar-piso-para-alquilar": "2026-12-18", "guia-actualizacion-alquiler-ipc-irav": "2026-12-18",
           "guia-duracion-contrato-alquiler": "2026-12-18", "guia-fianza-alquiler": "2026-12-18", "guia-gastos-deducibles-alquiler": "2026-12-18",
           "calculadora-alquiler-turistico-o-larga-duracion": "2026-12-19",
           "calculadora-cambiar-hipoteca-de-banco": "2026-12-22",
           "guia-hipoteca-fija-variable-mixta": "2026-12-21", "guia-glosario-hipotecario": "2026-12-21"}


# Tiene su propio sistema para compartir y no se puede insertar suelto.
SIN_COMPARTIR = {"comprar-piso-paso-a-paso"}


def precio_real(slug):
    if slug not in CON_PRECIO_REAL:
        return ""
    return ('<section class="band"><div class="wrap"><h2 class="s">¿Cuánto se paga de alquiler en tu municipio?</h2>'
            '<p class="lead">Para poner una renta realista, mira el precio de referencia de tu municipio, sacado de los contratos '
            f'declarados a Hacienda (SERPAVI, Ministerio de Vivienda), en <a href="{PRECIO_REAL}">Precio Real del Alquiler</a>.</p></div></section>')


def pagina(m, cuerpo, script):
    e = html.escape
    u = url(m["slug"])
    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(m['title'])}</title>
<meta name="description" content="{e(m['desc'])}">
<link rel="canonical" href="{u}">
<meta name="theme-color" content="#1F5F4A">
<meta property="og:type" content="website">
<meta property="og:url" content="{u}">
<meta property="og:title" content="{e(m['h1'])}">
<meta property="og:description" content="{e(m['desc'])}">
<meta property="og:image" content="{DOMINIO}/img/portada.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{ICONO}">
{estilos()}
<script type="application/ld+json">{jsonld(m)}</script>
{ADSENSE}
</head>
<body>
{cabecera(m['slug'])}
<div class="mini" id="mini" aria-hidden="true"></div>
<section class="fachada band" style="padding-block:0"><div class="wrap">
<div class="txt">{migas(m['slug'], nombre_miga(m))[0]}<h1>{m['h1']}</h1>
<p class="lead">{m['lead']}</p></div>
{fachada()}
</div></section>
<section class="band calc"><div class="wrap">
{cuerpo}
{compartir(m['slug']) if m['slug'] not in SIN_COMPARTIR else ''}
</div></section>
{que_quieres_hacer() if not m['slug'] else ''}
{m.get('extra', '')}
{precio_real(m['slug'])}
{PLANTILLA}
{faq_html(m['faq']) if m.get('faq') else ''}
{otras(m['slug'])}
<footer class="band"><div class="wrap note"><span>Herramientas orientativas: no son asesoramiento financiero, fiscal ni legal. Los cálculos se hacen en tu navegador y no se guarda nada.</span><span>{PIE_LEGAL}</span></div></footer>
<script src="/comun.js?v={ver('comun.js')}"></script>
<script>{{
{script}
}}</script>
</body>
</html>
"""


def pagina_legal(m, cuerpo):
    e = html.escape
    u = url(m["slug"])
    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(m['title'])} · calculadorapisos.com</title>
<meta name="description" content="{e(m['desc'])}">
<link rel="canonical" href="{u}">
<meta name="theme-color" content="#1F5F4A">
<link rel="icon" href="{ICONO}">
{estilos()}
{ADSENSE}
</head>
<body>
{cabecera(m['slug'])}
<section class="fachada band" style="padding-block:0"><div class="wrap"><div class="txt" style="padding-block:clamp(24px,3.5vw,40px)"><h1>{m['h1']}</h1>
<p class="lead">Última actualización: {fecha_larga(m.get("revisada", FECHA))}.</p></div></div></section>
<section class="band legal"><div class="wrap">
{cuerpo}
</div></section>
<footer class="band"><div class="wrap note"><span>calculadorapisos.com</span><span>{PIE_LEGAL}</span></div></footer>
</body>
</html>
"""


def legales():
    for f in sorted((SRC / "legal").glob("*.html")):
        txt = f.read_text(encoding="utf-8")
        mm = re.match(r"\s*<!--meta\s*(\{.*?\})\s*-->", txt, re.S)
        m = json.loads(mm.group(1))
        cuerpo = txt[mm.end():].strip()
        for k, v in TITULAR.items():
            cuerpo = cuerpo.replace("{" + k + "}", html.escape(v))
        assert not re.search(r"\{[a-z]+\}", cuerpo), f"dato sin rellenar en {f.name}"
        (PUB / (m["slug"] + ".html")).write_text(pagina_legal(m, cuerpo), encoding="utf-8")
        print("generada", f"public/{m['slug']}.html")


def leer_guias():
    """Guías de src/guias/: lista de (slug, título, descripción, meta, cuerpo)."""
    out = []
    for f in sorted((SRC / "guias").glob("*.html")):
        txt = con_indices(f.read_text(encoding="utf-8"))
        mm = re.match(r"\s*<!--meta\s*(\{.*?\})\s*-->", txt, re.S)
        m = json.loads(mm.group(1))
        out.append((m["slug"], m["h1"], m["desc"], m, txt[mm.end():].strip()))
    return out


MESES = "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()


INDICES = json.loads((RAIZ / "data" / "indices.json").read_text(encoding="utf-8"))  # IRAV e IPC del INE: scripts/indices.py
CON_INDICES = {"calculadora-subida-alquiler", "guia-actualizacion-alquiler-ipc-irav"}


def mes_largo(k):
    return f"{MESES[int(k[5:]) - 1]} de {k[:4]}"


def tabla_indices(n=None):
    """Tabla mes a mes del IRAV y el IPC, del más reciente al más antiguo."""
    dec = lambda v, d: f"{v:.{d}f}".replace(".", ",")
    filas = "".join(
        f'<tr><td>{mes_largo(k).capitalize()}</td><td class="n">{dec(INDICES["irav"][k], 2)} %</td><td class="n">{dec(INDICES["ipc"][k], 1)} %</td>'
        f'<td class="n">{dec(1000 + INDICES["irav"][k] * 10, 2).replace("1", "1.", 1)} €</td></tr>'
        for k in sorted(INDICES["irav"], reverse=True)[:n])
    return ('<div class="scroll"><table class="t"><tr><th>Mes</th><th class="n">IRAV</th><th class="n">IPC</th><th class="n">1.000 € con el IRAV</th></tr>'
            + filas + '</table></div><p class="note">Fuente: <a href="https://www.ine.es" rel="noopener">INE</a>, variación anual de cada mes. '
            'La última columna no aplica el tope del 2 %.</p>')


def con_indices(txt):
    """Rellena las marcas [[...]] con el último IRAV e IPC publicados."""
    k = max(INDICES["irav"])
    for marca, valor in {"[[MES]]": mes_largo(k), "[[IRAV]]": f'{INDICES["irav"][k]:.2f} %'.replace(".", ","), "[[IPC]]": f'{INDICES["ipc"][k]:.1f} %'.replace(".", ","),
                         "[[TABLA_ANO]]": tabla_indices(13), "[[TABLA_TODA]]": tabla_indices(),
                         "__INDICES__": json.dumps({"irav": INDICES["irav"], "ipc": INDICES["ipc"]}, separators=(",", ":"))}.items():
        txt = txt.replace(marca, valor)
    return txt


def fecha_larga(iso):
    a, m, d = iso.split("-")
    return f"{int(d)} de {MESES[int(m) - 1]} de {a}"


def pagina_texto(m, cuerpo, *, con_extras=True, fecha=True, esquema=None):
    """Página de texto (guía o índice) con la fachada, cuerpo, plantilla y más calculadoras."""
    e = html.escape
    u = url(m["slug"])
    miga, miga_ld = migas(m["slug"], nombre_miga(m))
    if miga_ld:
        partes = esquema.get("@graph") or [{k: v for k, v in esquema.items() if k != "@context"}] if esquema else []
        esquema = {"@context": "https://schema.org", "@graph": partes + [miga_ld]}
    ld = f'<script type="application/ld+json">{json.dumps(esquema, ensure_ascii=False)}</script>' if esquema else ""
    sub = f'<p class="lead">{m["lead"]}</p>' if m.get("lead") else ""
    revisado = (f'<p class="note" style="margin-top:28px">Revisado el {fecha_larga(m.get("revisada", FECHA))}. Información general: no sustituye al consejo de un profesional.</p>'
                if fecha else "")
    return f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(m['title'])}</title>
<meta name="description" content="{e(m['desc'])}">
<link rel="canonical" href="{u}">
<meta name="theme-color" content="#1F5F4A">
<meta property="og:type" content="article">
<meta property="og:url" content="{u}">
<meta property="og:title" content="{e(m['h1'])}">
<meta property="og:description" content="{e(m['desc'])}">
<meta property="og:image" content="{DOMINIO}/img/portada.png">
<link rel="icon" href="{ICONO}">
{estilos()}
{ld}
{ADSENSE}
</head>
<body>
{cabecera(m['slug'])}
<section class="fachada band" style="padding-block:0"><div class="wrap">
<div class="txt">{miga}<h1>{m['h1']}</h1>
{sub}</div>
{fachada()}
</div></section>
<section class="band legal"><div class="wrap">
{cuerpo}
{revisado}
</div></section>
{precio_real(m['slug'])}
{PLANTILLA if con_extras else ''}
{faq_html(m['faq']) if m.get('faq') else ''}
{otras(m['slug']) if con_extras else ''}
<footer class="band"><div class="wrap note"><span>Herramientas orientativas: no son asesoramiento financiero, fiscal ni legal.</span><span>{PIE_LEGAL}</span></div></footer>
<script src="/comun.js?v={ver('comun.js')}"></script>
</body>
</html>
"""


def lista_ld(m, items):
    """ItemList de schema.org para las páginas índice: dice a los buscadores qué páginas agrupa."""
    return {"@context": "https://schema.org", "@type": "CollectionPage", "name": m["h1"], "url": url(m["slug"]), "inLanguage": "es",
            "mainEntity": {"@type": "ItemList", "numberOfItems": len(items), "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "name": n, "url": url(sl)} for i, (sl, n, *_) in enumerate(items)]}}


def tarjetas(items):
    return '<div class="more">' + "".join(f'<a href="/{s}"><b>{n}</b><span>{d}</span></a>' for s, n, d in items) + "</div>"


def indices(guias):
    m = {"slug": "calculadoras", "title": "Calculadoras de vivienda y alquiler gratis", "h1": "Todas las calculadoras",
         "desc": "Calculadoras gratuitas para comprar, financiar y alquilar vivienda: rentabilidad, hipoteca, impuestos, gastos y subida del alquiler.",
         "lead": "Gratis, sin registro y con el cálculo hecho en tu navegador."}
    todas = CALCULADORAS + [("gastos-compra-por-comunidad", "Gastos de compra por comunidad", "Una calculadora con el ITP de cada comunidad ya puesto.")]
    vistas, cuerpo = set(), '<p class="saltos">' + "".join(f'<a href="#{g[0]}">{g[1]}</a>' for g in GRUPOS) + "</p>"
    for id_, titulo, frase, calc, _ in GRUPOS:
        cuerpo += f'<h2 id="{id_}">{titulo}</h2><p>{frase}</p>' + tarjetas([(s, *nombre_y_desc(s)) for s in calc if s not in vistas] + (todas[-1:] if id_ == "comprar" else []))
        vistas |= set(calc)
    assert vistas == set(DESC_CORTA), f"calculadoras sin grupo: {set(DESC_CORTA) - vistas}"
    cuerpo += '<p style="margin-top:28px">¿Tienes una web o un blog? Puedes <a href="/insertar-calculadora">insertar cualquiera de estas calculadoras</a> gratis.</p>'
    (PUB / "calculadoras.html").write_text(pagina_texto(m, cuerpo, con_extras=False, fecha=False, esquema=lista_ld(m, todas)), encoding="utf-8")
    lista = [(s, t, d) for s, t, d, _, _ in guias] + GUIAS_EXTERNAS
    m = {"slug": "guias", "title": "Guías de vivienda: comprar, alquilar, hipoteca y vender", "h1": "Guías",
         "desc": "Guías claras para comprar, hipotecarte, alquilar y vender un piso: impuestos, contratos, plazos y gastos, con la normativa de diciembre de 2026.",
         "lead": "Lo que conviene saber antes de comprar, alquilar o vender."}
    vistas, cuerpo = set(), ""
    for _, titulo, _, _, gui in GRUPOS:
        cuerpo += f"<h2>{titulo}</h2>" + tarjetas([(s, *nombre_y_desc(s)) for s in gui if s not in vistas])
        vistas |= set(gui)
    assert vistas == {s for s, *_ in lista}, f"guías sin grupo: {vistas ^ {s for s, *_ in lista}}"
    (PUB / "guias.html").write_text(pagina_texto(m, cuerpo, con_extras=False, fecha=False, esquema=lista_ld(m, lista)), encoding="utf-8")
    print("generadas public/calculadoras.html y public/guias.html")


# --- Páginas de gastos de compra por comunidad autónoma ---------------------------------
# Los tipos se leen de base-calculadoras/calc.js (la misma fuente que la calculadora de ITP),
# para que solo haya una copia de los datos fiscales.
import ast, unicodedata

def datos_fiscales():
    js = (RAIZ / "base-calculadoras" / "calc.js").read_text(encoding="utf-8")
    bloque = lambda nombre: re.search(r"const " + nombre + r"=(\{.*?\});", js, re.S).group(1)
    itp = ast.literal_eval(bloque("ITP").replace("Infinity", "1e400"))
    ajd = ast.literal_eval(bloque("AJD"))
    return itp, ajd


def fiscal_json():
    """ITP y AJD de base-calculadoras/calc.js en JSON, para las calculadoras de src/ que los necesitan."""
    itp, ajd = datos_fiscales()
    datos = {"itp": {ca: {"t": [[None if h == float("inf") else h, t] for h, t in tramos],
                          "nota": re.sub(r"\s*\(?verificar[^)]*\)?", "", nota).strip(),
                          "dudoso": "verificar" in nota, "slug": slug_ca(ca)}
                     for ca, (tramos, nota) in itp.items()},
             "ajd": ajd}
    return json.dumps(datos, ensure_ascii=False)


def slug_ca(nombre):
    s = unicodedata.normalize("NFKD", nombre).encode("ascii", "ignore").decode().lower()
    return "gastos-comprar-piso-" + re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def escala(v, tramos):
    c, prev = 0.0, 0.0
    for hasta, tipo in tramos:
        if v > prev:
            c += (min(v, hasta) - prev) * tipo / 100
        prev = hasta
    return c


def notaria(p): return min(max(p * 0.003, 600), 1500)
def registro(p): return min(max(p * 0.0015, 400), 900)
def eur(v): return f"{v:,.0f}".replace(",", ".") + " €"
def pc(v): return (f"{v:.2f}".rstrip("0").rstrip(".")).replace(".", ",") + " %"


def tramos_html(tramos):
    if len(tramos) == 1:
        return f"<p>Tipo único: <b>{pc(tramos[0][1])}</b> sobre todo el valor.</p>"
    filas, prev = "", 0
    for hasta, tipo in tramos:
        rango = f"Desde {eur(prev)}" if hasta == float("inf") else (f"Hasta {eur(hasta)}" if prev == 0 else f"De {eur(prev)} a {eur(hasta)}")
        filas += f'<tr><td>{rango}</td><td class="n">{pc(tipo)}</td></tr>'
        prev = hasta
    return f'<div class="scroll"><table class="t"><tr><th>Parte del valor</th><th class="n">Tipo</th></tr>{filas}</table></div><p class="note">Cada tipo se aplica solo a la parte del valor que cae en su tramo.</p>'



def frase_itp(ca, tramos, nota):
    """Frase con el tipo general de ITP de la comunidad, a partir de los tramos de calc.js."""
    if "bonificación" in nota:
        return f"tiene un tipo del {nota.split(' ')[0]} % con una bonificación del 50 %, así que se paga un {pc(tramos[0][1])} efectivo"
    if len(tramos) == 1:
        return f"tiene un tipo general del {pc(tramos[0][1])} sobre el valor de compra"
    if len(tramos) == 2:
        return f"es del {pc(tramos[0][1])} hasta {eur(tramos[0][0])} y del {pc(tramos[1][1])} sobre lo que pase de esa cifra"
    return (f"va por tramos: {pc(tramos[0][1])} hasta {eur(tramos[0][0])} y sube hasta el {pc(tramos[-1][1])} "
            f"por encima de {eur(tramos[-2][0])}")


def tipo_corto(tramos, nota):
    """Tipo de ITP en pocas palabras para el título y la descripción."""
    if "bonificación" in nota:
        return f"{pc(tramos[0][1])} efectivo"
    if len(tramos) == 1:
        return pc(tramos[0][1])
    return f"del {pc(tramos[0][1]).replace(' %', '')} al {pc(tramos[-1][1])}"


def desc_ccaa(ca, tramos, nota):
    d = f"ITP de vivienda de segunda mano en {ca}: {tipo_corto(tramos, nota)}. Calcula los gastos de compra (notaría, registro y tasación) y el ahorro que necesitas."
    return d if len(d) <= 155 else d.replace(" (notaría, registro y tasación) y el ahorro que necesitas", ", con notaría, registro y tasación, y el ahorro")


def titulo_ccaa(ca):
    for t in (f"Calculadora de ITP en {ca} 2026 y gastos de compra", f"Calculadora ITP {ca} 2026 y gastos de compra",
              f"Calculadora ITP {ca} 2026: gastos de compra", f"Calculadora ITP {ca} 2026"):
        if len(t) <= 65:
            return t
    return t

def paginas_ccaa():
    itp, ajd = datos_fiscales()
    media = sum(escala(200000, t) for t, _ in itp.values()) / len(itp)
    hechas = []
    for ca, (tramos, nota) in itp.items():
        slug = slug_ca(ca)
        nota_publica = re.sub(r"\s*\(?verificar[^)]*\)?", "", nota).strip()
        dudoso = "verificar" in nota
        filas = ""
        for p in (120000, 200000, 300000):
            imp = escala(p, tramos)
            tot = imp + notaria(p) + registro(p) + 350
            filas += f'<tr><td>{eur(p)}</td><td class="n">{eur(imp)}</td><td class="n">{eur(tot)}</td><td class="n">{eur(p*0.2+tot)}</td></tr>'
        a200 = escala(200000, tramos)
        comp = "más barato" if a200 < media * 0.97 else ("más caro" if a200 > media * 1.03 else "parecido")
        especial = ""
        if ca == "Canarias":
            especial = "<p>En obra nueva, en Canarias no se paga IVA sino <b>IGIC</b>, con sus propios tipos, además del AJD.</p>"
        elif ca in ("Ceuta", "Melilla"):
            especial = f"<p>En obra nueva, en {ca} no se paga IVA sino <b>IPSI</b>, con sus propios tipos, además del AJD.</p>"
        elif ca in ("País Vasco", "Navarra"):
            especial = f"<p>{ca} tiene hacienda foral propia{' (Álava, Bizkaia y Gipuzkoa tienen la suya cada una)' if ca == 'País Vasco' else ''}: los tipos y las bonificaciones pueden variar según el territorio.</p>"
        nueva = (f"<p>Si compras <b>obra nueva</b>, no pagas ITP: pagas IVA (en general, el 10 % en vivienda) y el impuesto de Actos Jurídicos Documentados, que en {ca} es del <b>{pc(ajd[ca])}</b>.</p>"
                 if ca not in ("Canarias", "Ceuta", "Melilla") else f"<p>El AJD de la obra nueva en {ca} es del <b>{pc(ajd[ca])}</b>.</p>")
        tot200 = a200 + notaria(200000) + registro(200000) + 350
        aviso = " (hay fuentes que dan otro tipo: compruébalo antes de firmar)" if dudoso else ""
        vigencia = ", vigente desde el 1 de junio de 2026" if "desde el 1 de junio de 2026" in nota else ""
        nueva_faq = (f"No pagas ITP: pagas IVA (en general, el 10 % en vivienda) y el impuesto de Actos Jurídicos Documentados, que en {ca} es del {pc(ajd[ca])}."
                     if ca not in ("Canarias", "Ceuta", "Melilla") else
                     f"No pagas ITP: pagas {'IGIC' if ca == 'Canarias' else 'IPSI'} en lugar de IVA, con sus propios tipos, y el AJD, que en {ca} es del {pc(ajd[ca])}.")
        m = {"slug": slug, "title": titulo_ccaa(ca),
             "h1": f"Calculadora de ITP y gastos de compra en {ca}",
             "desc": desc_ccaa(ca, tramos, nota),
             "lead": (f"En {'la ' if ca == 'Comunidad Valenciana' else ''}{ca}{' (Catalunya)' if ca == 'Cataluña' else ''}, el ITP de una vivienda de segunda mano {frase_itp(ca, tramos, nota)}{vigencia}{aviso}. "
                      f"Para un piso de 200.000 € son {eur(a200)} de impuesto, a los que se suman notaría, registro y, si hay hipoteca, la tasación.").replace(" %", "\u00a0%"),
             "faq": [[f"¿Cuánto es el ITP en {ca}?", f"El tipo general para vivienda usada es: {nota_publica}. Hay tipos reducidos para algunos compradores (jóvenes, familias numerosas, personas con discapacidad o vivienda habitual de menor precio), con requisitos que fija la comunidad."],
                     [f"¿Cuánto cuesta en total comprar una vivienda de segunda mano en {ca}?", f"Con el tipo general, para un piso de 200.000 € comprado con hipoteca, unos {eur(tot200)} de gastos: {eur(a200)} de ITP y el resto en notaría y registro (estimados) y 350 € de tasación. Además necesitas la entrada que no financia el banco, normalmente el 20 % del precio."],
                     [f"¿Y si compro obra nueva en {ca}?", nueva_faq],
                     ["¿Sobre qué valor se paga?", "Sobre el mayor entre el precio de la escritura y el valor de referencia del Catastro. Puedes consultar el valor de referencia de tu inmueble en la Sede Electrónica del Catastro."],
                     ["¿Cuándo se paga el ITP?", "Normalmente en los 30 días hábiles siguientes a la firma de la escritura, con el modelo de autoliquidación de tu comunidad."],
                     ["¿Quién paga los gastos de la hipoteca?", "El banco paga el AJD de la escritura de hipoteca, su notaría, su registro y la gestoría. Al comprador le corresponden la tasación y los gastos de la escritura de compraventa."]],
             "extra": f"""<section class="band alt"><div class="wrap cols">
<div><h2 class="s">El ITP en {ca}</h2>{tramos_html(tramos)}
<p>En comparación, para un piso de 200.000 € el ITP en {ca} es {comp} que la media de las comunidades ({eur(a200)} frente a {eur(media)}).</p>
{'<p class="warn">Las fuentes que hemos consultado no coinciden del todo sobre este tipo. Compruébalo en la agencia tributaria de ' + ca + ' antes de firmar.</p>' if dudoso else '<p class="note">Comprueba el tipo vigente y si tienes derecho a uno reducido en la agencia tributaria de ' + ca + '.</p>'}
{nueva}{especial}</div>
<div><h2 class="s">Ejemplos en {ca}</h2>
<p>Vivienda usada, comprada con hipoteca del 80 %. Notaría y registro estimados; tasación, 350 €.</p>
<div class="scroll"><table class="t"><tr><th>Precio</th><th class="n">ITP</th><th class="n">Gastos totales</th><th class="n">Ahorro necesario</th></tr>{filas}</table></div>
<p class="note">Ahorro necesario: el 20 % del precio más todos los gastos. Para obra nueva o con tus datos exactos usa la <a href="/gastos-compra-vivienda">calculadora de gastos de compra</a>.</p></div>
</div></section>"""}
        cuerpo = f"""<div class="top">
<form id="f" autocomplete="off">
<div class="presets" aria-label="Ejemplos"><button type="button" data-p="0">Piso de 150.000 €</button><button type="button" data-p="1">Piso de 250.000 €</button><button type="button" data-p="2">Al contado, 120.000 €</button></div>
<fieldset><legend>Vivienda usada en {ca}</legend>
<label>Precio de compra<div class="in"><input id="precio" inputmode="decimal"><span>€</span></div></label>
<label>Financiación del banco (%)<div class="in"><input id="fin" inputmode="decimal"><span>%</span></div></label>
<label>Tasación<div class="in"><input id="tas" inputmode="decimal"><span>€</span></div></label>
<label>Gestoría<div class="in"><input id="ges" inputmode="decimal"><span>€</span></div></label>
</fieldset>
<p class="note">ITP con el tipo general de {ca}. Notaría y registro, estimados según el precio. Pon 0 en financiación si pagas al contado.</p>
<p class="err" id="err" role="alert"></p>
</form>
<div class="side" aria-live="polite">
<div class="res"><div class="k">Gastos de compra en {ca}</div><div class="big" id="tot">–</div><p class="sub" id="sub"></p>
<div class="kpis"><div>ITP<strong id="itp">–</strong></div><div>Sobre el precio<strong id="pp">–</strong></div><div>Entrada<strong id="ent">–</strong></div><div>Necesitas ahorrado<strong id="nec">–</strong></div></div></div>
<div class="card"><h3>En qué se van los gastos</h3><div class="bar" id="bar"></div><div class="leg" id="leg"></div></div>
</div></div>"""
        tr = json.dumps([[None if h == float("inf") else h, t] for h, t in tramos])
        script = f"""const {{$, eur, pct, leer, iniciar, barra}} = CP;
const TR = {tr}.map(x => [x[0] === null ? Infinity : x[0], x[1]]);
const esc = v => {{ let c = 0, prev = 0; for (const [h, r] of TR) {{ if (v > prev) c += (Math.min(v, h) - prev) * r / 100; prev = h; }} return c; }};
const ids = ['precio','fin','tas','ges'];
const P = [{{precio:150000,fin:80,tas:350,ges:350}},{{precio:250000,fin:80,tas:400,ges:350}},{{precio:120000,fin:0,tas:0,ges:300}}];
function calc(){{
  const v = leer(ids, 'err', v => !(v.precio > 0) ? 'Pon el precio de compra.' : v.fin >= 100 ? 'La financiación debe ser menor del 100 %.' : '');
  if (!v) return;
  const itp = esc(v.precio), not = Math.min(Math.max(v.precio * 0.003, 600), 1500), reg = Math.min(Math.max(v.precio * 0.0015, 400), 900);
  const tas = v.fin > 0 ? v.tas : 0, tot = itp + not + reg + v.ges + tas, ent = v.precio * (1 - v.fin / 100);
  $('tot').textContent = eur(tot); $('sub').textContent = 'Además de los ' + eur(v.precio) + ' del precio.';
  $('itp').textContent = eur(itp); $('pp').textContent = pct(tot / v.precio * 100); $('ent').textContent = eur(ent); $('nec').textContent = eur(ent + tot);
  $('mini').innerHTML = '<span>Gastos ' + eur(tot) + '</span><span>Ahorro ' + eur(ent + tot) + '</span>';
  barra('bar', 'leg', [['ITP', itp, 'var(--ac)'], ['Notaría (estimado)', not, 'var(--g3)'], ['Registro (estimado)', reg, 'var(--g2)'], ['Gestoría', v.ges, 'var(--g1)'], ['Tasación', tas, '#c9b8ae']], tot, 'Total gastos');
}}
iniciar(ids, calc, P);"""
        (PUB / (slug + ".html")).write_text(pagina(m, cuerpo, script), encoding="utf-8")
        hechas.append((slug, ca, nota_publica))
    # índice por comunidad
    filas = "".join(f'<tr><td><a href="/{s}">{ca}</a></td><td>{n}</td></tr>' for s, ca, n in hechas)
    m = {"slug": "gastos-compra-por-comunidad", "title": "ITP por comunidad autónoma y gastos de comprar un piso", "h1": "Gastos de compra por comunidad",
         "desc": "Tabla con el ITP de vivienda usada de cada comunidad autónoma y una calculadora de los gastos de compra (notaría, registro, gestoría) con su tipo ya puesto.",
         "lead": "Elige tu comunidad para ver su ITP, ejemplos de gastos y una calculadora con su tipo ya puesto."}
    cuerpo = f'<div class="scroll"><table class="t"><tr><th>Comunidad</th><th>ITP de vivienda usada (tipo general)</th></tr>{filas}</table></div><p class="note">Tipos generales para personas físicas. Comprueba el vigente y los reducidos en la agencia tributaria de tu comunidad.</p>'
    (PUB / "gastos-compra-por-comunidad.html").write_text(pagina_texto(m, cuerpo, esquema=lista_ld(m, [(sl, f"Gastos de comprar un piso en {ca}") for sl, ca, _ in hechas])), encoding="utf-8")
    print("generadas", len(hechas), "páginas por comunidad")
    return ["gastos-compra-por-comunidad"] + [s for s, *_ in hechas]


def insertar(paginas):
    """Versión de cada calculadora para insertar en otras webs (sin anuncios ni menú, noindex) y la página que da el código."""
    d = PUB / "insertar"
    d.mkdir(exist_ok=True)
    for viejo in d.glob("*.html"):
        viejo.unlink()
    opciones = ""
    for m, cuerpo, script in paginas:
        s = m["slug"] or "rentabilidad"
        nombre = nombre_y_desc(m["slug"])[0]
        opciones += f'<option value="{s}">{nombre}</option>'
        (d / f"{s}.html").write_text(f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<title>{html.escape(m['h1'])}</title>
<base target="_blank">
{estilos()}
</head>
<body class="insertada">
<main>
<h1>{m['h1']}</h1>
{cuerpo}
<p class="note">Cálculo orientativo de <a href="{url(m['slug'])}">calculadorapisos.com</a>.</p>
</main>
<div id="mini" hidden></div>
<script src="/comun.js?v={ver('comun.js')}"></script>
<script>{{
{script}
}}</script>
</body>
</html>
""", encoding="utf-8")
    m = {"slug": "insertar-calculadora", "title": "Inserta gratis una calculadora de vivienda en tu web", "h1": "Pon una calculadora en tu web",
         "miga": "Insertar en tu web",
         "desc": "Elige una calculadora de hipoteca, gastos de compra o alquiler, copia el código y pégalo en tu web o blog. Gratis, sin registro y sin anuncios.",
         "lead": "Elige una, copia el código y pégalo en tu página. Es gratis, no lleva anuncios y se actualiza sola cuando cambian los impuestos."}
    cuerpo = f"""<form id="ins" autocomplete="off"><label>Calculadora<div class="in"><select id="cual">{opciones}</select></div></label>
<label>Código para pegar<div class="in"><textarea id="codigo" rows="4" readonly spellcheck="false"></textarea></div></label></form>
<p><button type="button" class="buy" id="copiar" style="border:0;font:inherit;font-weight:700;cursor:pointer">Copiar el código</button> <span id="cp-ok" role="status"></span></p>
<h2>Así se verá</h2>
<iframe id="vista" title="Vista previa de la calculadora" loading="lazy" style="width:100%;height:900px;border:1px solid var(--line);border-radius:10px"></iframe>
<h2>Condiciones</h2>
<ul><li>Puedes usarla en webs personales y de empresa.</li><li>Deja visible la línea que indica de dónde sale el cálculo.</li><li>Los resultados son orientativos y los cálculos se hacen en el navegador del visitante.</li><li>En WordPress, pega el código en un bloque «HTML personalizado».</li></ul>
<script>{{
const $ = id => document.getElementById(id), base = '{DOMINIO}/insertar/';
const pinta = () => {{
  const s = $('cual').value, n = $('cual').selectedOptions[0].text;
  $('codigo').value = `<iframe src="${{base}}${{s}}" title="${{n}}" loading="lazy" style="width:100%;height:900px;border:0"></iframe>`;
  $('vista').src = '/insertar/' + s; $('cp-ok').textContent = '';
}};
const h = location.hash.slice(1); if ([...$('cual').options].some(o => o.value === h)) $('cual').value = h;
$('cual').addEventListener('change', pinta); pinta();
$('copiar').addEventListener('click', async () => {{
  try {{ await navigator.clipboard.writeText($('codigo').value); $('cp-ok').textContent = 'Copiado'; }}
  catch (e) {{ $('codigo').select(); $('cp-ok').textContent = 'Selecciona el código y cópialo'; }}
}});
}}</script>"""
    (PUB / "insertar-calculadora.html").write_text(pagina_texto(m, cuerpo, con_extras=False, fecha=False), encoding="utf-8")
    print("generadas", len(paginas), "calculadoras para insertar")


def pagina_404():
    m = {"slug": "404", "title": "Página no encontrada", "h1": "Esta página no existe", "miga": "No encontrada",
         "desc": "La página que buscas no existe o ha cambiado de dirección.", "lead": "Puede que haya cambiado de dirección. Prueba con una de estas."}
    items = [(s, *nombre_y_desc(s)) for s in ("", "calculadora-hipoteca", "gastos-compra-vivienda", "calculadora-subida-alquiler")]
    items += [("calculadoras", "Todas las calculadoras", "Ordenadas por lo que quieres hacer."), ("guias", "Todas las guías", "Comprar, alquilar, hipotecas y vender.")]
    h = pagina_texto(m, tarjetas(items), con_extras=False, fecha=False)
    h = re.sub(r'<link rel="canonical"[^>]*>', '<meta name="robots" content="noindex">', h).replace(ADSENSE, "")
    (PUB / "404.html").write_text(h, encoding="utf-8")


def llms_txt(guias, ccaa):
    """public/llms.txt: descripción del sitio y lista de calculadoras y guías para asistentes de IA (llmstxt.org)."""
    itp, _ = datos_fiscales()
    nombres = {slug_ca(ca): ca for ca in itp}
    lineas = ["# calculadorapisos.com", "",
              "> Calculadoras gratuitas de vivienda y alquiler en España: rentabilidad de un piso de alquiler, hipoteca, "
              "ITP y gastos de compra por comunidad autónoma, plusvalía municipal, IRPF del alquiler y subida del alquiler. "
              "Los cálculos se hacen en el navegador, sin registro. Datos fiscales revisados en diciembre de 2026; "
              "resultados orientativos, no son asesoramiento.", "",
              "## Calculadoras", ""]
    lineas += [f"- [{n}]({url(s)}): {d}" for s, n, d in CALCULADORAS]
    lineas += ["", "## ITP y gastos de compra por comunidad autónoma", "",
               f"- [Gastos de compra por comunidad]({url('gastos-compra-por-comunidad')}): el ITP de cada comunidad y enlaces a cada una."]
    lineas += [f"- [Calculadora de ITP en {nombres[s]}]({url(s)})" for s in ccaa if s in nombres]
    lineas += ["", "## Guías", ""]
    lineas += [f"- [{t}]({url(s)}): {d}" for s, t, d, _, _ in guias]
    lineas += [f"- [{t}]({url(s)}): {d}" for s, t, d in GUIAS_EXTERNAS]
    lineas += ["", "## Otros", "", f"- [Plantilla de gestión de alquileres (de pago)]({url('tienda')}): hoja de Excel y Google Sheets para llevar cobros, gastos y rentabilidad de hasta 10 pisos.", ""]
    (PUB / "llms.txt").write_text("\n".join(lineas), encoding="utf-8")
    print("generada public/llms.txt")


def main():
    legales()
    ccaa = paginas_ccaa()
    guias = leer_guias()
    for slug, titulo, desc, m, cuerpo in guias:
        esquema = {"@context": "https://schema.org", "@type": "Article", "headline": titulo, "description": desc,
                   "inLanguage": "es", "datePublished": m.get("publicada", FECHA), "dateModified": m.get("revisada", FECHA), "url": url(slug),
                   "author": {"@type": "Person", "name": TITULAR["nombre"]}}
        esquema["dateModified"] = max(esquema["dateModified"], CAMBIOS.get(slug, FECHA), INDICES["actualizado"] if slug in CON_INDICES else FECHA)
        if m.get("faq"):  # la FAQ ya se ve en la página: se declara también como FAQPage
            esquema = {"@context": "https://schema.org", "@graph": [{k: v for k, v in esquema.items() if k != "@context"}, {"@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub("<[^>]+>", "", a)}} for q, a in m["faq"]]}]}
        (PUB / (slug + ".html")).write_text(pagina_texto(m, cuerpo, esquema=esquema), encoding="utf-8")
        print("generada", f"public/{slug}.html")
    indices(guias)
    llms_txt(guias, ccaa)
    para_insertar = []
    for f in sorted(SRC.glob("*.html")):
        txt = con_indices(f.read_text(encoding="utf-8"))
        mm = re.match(r"\s*<!--meta\s*(\{.*?\})\s*-->", txt, re.S)
        m = json.loads(mm.group(1))
        resto = txt[mm.end():]
        extra = re.search(r"<!--extra-->(.*?)<!--/extra-->", resto, re.S)
        if extra:
            m["extra"] = extra.group(1)
            resto = resto.replace(extra.group(0), "")
        cuerpo, script = resto.split("<!--script-->", 1)
        if "__FISCAL__" in script:
            script = script.replace("__FISCAL__", fiscal_json())
        destino = PUB / ((m["slug"] or "index") + ".html")
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(pagina(m, cuerpo.strip(), script.strip()), encoding="utf-8")
        if m["slug"] not in SIN_COMPARTIR:
            para_insertar.append((m, cuerpo.strip(), script.strip()))
        print("generada", destino.relative_to(RAIZ))
    insertar(sorted(para_insertar, key=lambda x: list(DESC_CORTA).index(x[0]["slug"])))
    pagina_404()
    urls = ([url(s) for s, _ in PAGINAS] + [url("calculadoras"), url("guias")]
            + [url(s) for s, *_ in guias] + [url(s) for s in ccaa] + [url(s) for s in EXTRA_SITEMAP])
    lastmod = {u.replace(DOMINIO + "/", ""): CAMBIOS.get(u.replace(DOMINIO + "/", ""), FECHA) for u in urls}
    for s, _, _, m, _ in guias:
        lastmod[s] = max(lastmod[s], m.get("revisada", FECHA))
    for s in CON_INDICES:
        lastmod[s] = max(lastmod[s], INDICES["actualizado"])
    (PUB / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{u}</loc><lastmod>{lastmod[u.replace(DOMINIO + '/', '')]}</lastmod></url>\n" for u in urls)
        + "</urlset>\n", encoding="utf-8")
    # IndexNow (Bing, Yandex…): fichero de clave público; scripts/indexnow.py avisa de las páginas nuevas.
    (PUB / f"{INDEXNOW_KEY}.txt").write_text(INDEXNOW_KEY, encoding="utf-8")


if __name__ == "__main__":
    main()
