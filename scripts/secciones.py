#!/usr/bin/env python3
"""Genera las secciones de calculadorapisos.com a partir de base-calculadoras/ (misma lógica que web-calculadoras, otra marca).

Uso (desde la raíz del repositorio): python3 scripts/secciones.py
Escribe en public/: ITP, gastos de compra, plusvalía, la guía del seguro de impago,
secciones.css y calc.js. Después ejecuta scripts/generar.py (rentabilidad, hipoteca, subida del alquiler y sitemap). La tienda (tienda.html) se edita a mano.
"""
import importlib.util, os, re, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.join(HERE, '..', 'public')
SRC = os.path.join(HERE, '..', 'base-calculadoras')

spec = importlib.util.spec_from_file_location('calc', os.path.join(SRC, 'build.py'))
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
m.SITE = 'Calculadora de Pisos'
m.DOMAIN = 'https://calculadorapisos.com'
m.PAGES = [p for p in m.PAGES if p['cat'] == 'Vivienda']  # sueldo, autónomos y finiquito no van en esta web
# La hipoteca, la rentabilidad y la subida del alquiler salen de scripts/generar.py (src/).
m.PAGES = [p for p in m.PAGES if p['slug'] != 'calculadora-hipoteca']
# Título y descripción de la guía del seguro de impago a medida de esta web (el título original pasa de 65 caracteres).
for g in m.GUIDES:
    if g['slug'] == 'guia-seguro-impago-alquiler':
        g['title'] = 'Seguro de impago de alquiler: qué cubre y cuánto cuesta'
        g['short'] = ('Qué cubre un seguro de impago de alquiler, cuánto suele costar respecto a la renta anual, '
                      'qué comparar antes de contratarlo y qué alternativas hay.')

# Cabecera y menú comunes: los define scripts/generar.py.
_g = importlib.util.spec_from_file_location('generar', os.path.join(HERE, 'generar.py'))
gen = importlib.util.module_from_spec(_g); _g.loader.exec_module(gen)
SLUGS = [p['slug'] for p in m.PAGES] + [g['slug'] for g in m.GUIDES] + ['calculadora-hipoteca']

def cabecera(actual):
    return gen.cabecera(actual.strip('/'))


PIE = ('<footer class="pie"><span>Herramientas orientativas: no son asesoramiento financiero, fiscal ni legal.</span>'
       '<span><a href="/guia-seguro-impago-alquiler">Guía del seguro de impago</a> · ' + gen.PIE_LEGAL + '</span></footer>')


def og(htm):
    """Etiquetas para redes (Open Graph y X) a partir del título, la descripción y la URL canónica de la página."""
    t = re.search(r'<title>(.*?)</title>', htm, re.S); d = re.search(r'<meta name="description" content="([^"]*)"', htm)
    c = re.search(r'<link rel="canonical" href="([^"]+)"', htm)
    if 'og:title' in htm or not (t and d and c):
        return ''
    titulo = re.sub(r' \| [^|]+$', '', t.group(1))
    return (f'<meta property="og:type" content="website"><meta property="og:url" content="{c.group(1)}"><meta property="og:title" content="{titulo}">'
            f'<meta property="og:description" content="{d.group(1)}"><meta property="og:image" content="{m.DOMAIN}/img/portada.png">'
            '<meta name="twitter:card" content="summary_large_image">')


def adaptar(htm, slug):
    # La marca al final del título solo si cabe: Google corta hacia los 60-65 caracteres.
    htm = re.sub(r'<title>(.*?) \| ' + re.escape(m.SITE) + '</title>',
                 lambda t: t.group(0) if len(t.group(0)) - 15 <= 65 else f'<title>{t.group(1)}</title>', htm, count=1)
    htm = re.sub(r'<header class="top">.*?</header>', cabecera('/' + slug), htm, count=1, flags=re.S)
    htm = re.sub(r'<footer[^>]*>.*?</footer>', PIE, htm, count=1, flags=re.S)
    for s in SLUGS:
        htm = htm.replace(f'href="{s}.html"', f'href="/{s}"')
    htm = htm.replace('href="style.css"', 'href="/secciones.css?v=' + gen.ver('secciones.css') + '"><link rel="stylesheet" href="/cabecera.css?v=' + gen.ver('cabecera.css') + '"').replace('src="calc.js"', 'src="/calc.js?v=' + gen.ver('calc.js') + '"')
    htm = htm.replace('<link rel="stylesheet"', '<link rel="icon" href="/favicon.svg" type="image/svg+xml">' + gen.FUENTES + '<link rel="stylesheet"', 1)
    # Migas de pan (visibles y para buscadores) y páginas relacionadas del mismo tema.
    vis, ld = gen.migas(slug, gen.nombre_y_desc(slug)[0])
    htm = re.sub(r'(<div class="intro">|<article class="txt guide">)<h1>', lambda x: x.group(1) + vis + '<h1>', htm, count=1)
    htm = htm.replace('</head>', '<script type="application/ld+json">' + gen.json.dumps({'@context': 'https://schema.org', **ld}, ensure_ascii=False) + '</script></head>', 1)
    enlaces = ''.join(f'<li><a href="/{s}">{gen.nombre_y_desc(s)[0]}</a></li>' for s in gen.relacionadas(slug))
    htm = re.sub(r'<aside class="rel">.*?</aside>', lambda _: f'<aside class="rel"><h2>Sigue por aquí</h2><ul>{enlaces}<li><a href="/calculadoras">Todas las calculadoras</a></li></ul></aside>', htm, count=1, flags=re.S)
    htm = htm.replace('</head>', og(htm) + gen.ADSENSE + '</head>', 1)
    if slug in CON_COMUNIDADES:
        htm = htm.replace('<h2>Preguntas frecuentes</h2>', por_comunidad() + '<h2>Preguntas frecuentes</h2>', 1)
    assert '.html"' not in re.sub(r'href="https?://[^"]+"', '', htm), f'enlace sin adaptar en {slug}'
    return htm


def por_comunidad():
    """Tabla con el ITP general de cada comunidad y enlace a su página (los datos salen de base-calculadoras/calc.js)."""
    itp, _ = gen.datos_fiscales()
    filas = ''.join(f'<tr><td><a href="/{gen.slug_ca(ca)}">Calculadora de ITP en {ca}</a></td><td>{re.sub(r"[ ]*[(]?verificar[^)]*[)]?", "", nota).strip()}</td></tr>'
                    for ca, (_, nota) in itp.items())
    return ('<h2>ITP y gastos de compra en cada comunidad</h2><p>Cada página tiene la calculadora con el tipo de esa comunidad ya puesto, ejemplos de gastos y el ahorro que necesitas.</p>'
            f'<div class="scroll"><table><thead><tr><th>Comunidad</th><th>ITP de vivienda usada (tipo general)</th></tr></thead><tbody>{filas}</tbody></table></div>')


CON_COMUNIDADES = {'calculadora-itp', 'gastos-compra-vivienda'}


# Marca de calculadorapisos.com: siempre en claro, mismos colores que estilo.css
MARCA = '''
/* Marca calculadorapisos.com: calle residencial (persiana verde, fachada ocre, cielo), siempre en claro */
:root{color-scheme:light;--red:#1F5F4A;--sl:#1B2A28;--pan:#E2EEE9;--rule:#D3DEDB;--bg:#EEF3F2;--ink:#1B2A28;--mut:#55625F;--line:#D3DEDB;--on:#fff;--or:#F2BE4A;--orInk:#1B2A28;--sans:Figtree,system-ui,sans-serif}
:root[data-theme=dark]{color-scheme:light}
body{font-family:var(--sans);background:var(--bg);color:var(--ink)}
h1,h2,h3,.big strong,.card b{font-family:Bitter,Georgia,serif;font-weight:700;letter-spacing:-.01em}
main input,main select{background:#fff;border-radius:8px;border:1px solid var(--rule)}
.aff .cta{background:var(--or);color:var(--orInk)}
input[type=number],select{font-family:var(--sans)}
.migas{color:var(--mut)}
main a{color:var(--red)}
'''

if __name__ == '__main__':
    # Antes que las páginas: la versión de los enlaces sale del contenido de estos archivos.
    open(os.path.join(PUB, 'secciones.css'), 'w').write(m.CSS + MARCA)
    shutil.copy(os.path.join(SRC, 'calc.js'), PUB)
    for p in m.PAGES:
        open(os.path.join(PUB, p['slug'] + '.html'), 'w').write(adaptar(m.page(p), p['slug']))
    for g in m.GUIDES:
        open(os.path.join(PUB, g['slug'] + '.html'), 'w').write(adaptar(m.guide(g), g['slug']))
    # El sitemap lo escribe scripts/generar.py (ejecutarlo después de este).
    print('OK:', ', '.join(SLUGS))
