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

# Cabecera y menú comunes: los define scripts/generar.py.
_g = importlib.util.spec_from_file_location('generar', os.path.join(HERE, 'generar.py'))
gen = importlib.util.module_from_spec(_g); _g.loader.exec_module(gen)
SLUGS = [p['slug'] for p in m.PAGES] + [g['slug'] for g in m.GUIDES] + ['calculadora-hipoteca']

def cabecera(actual):
    return gen.cabecera(actual.strip('/'))


PIE = ('<footer class="pie"><span>Herramientas orientativas: no son asesoramiento financiero, fiscal ni legal.</span>'
       '<span><a href="/guia-seguro-impago-alquiler">Guía del seguro de impago</a> · ' + gen.PIE_LEGAL + '</span></footer>')


def adaptar(htm, slug):
    htm = re.sub(r'<header class="top">.*?</header>', cabecera('/' + slug), htm, count=1, flags=re.S)
    htm = re.sub(r'<footer[^>]*>.*?</footer>', PIE, htm, count=1, flags=re.S)
    for s in SLUGS:
        htm = htm.replace(f'href="{s}.html"', f'href="/{s}"')
    htm = htm.replace('href="style.css"', 'href="/secciones.css?v=3"><link rel="stylesheet" href="/cabecera.css?v=2"').replace('src="calc.js"', 'src="/calc.js"')
    htm = htm.replace('<link rel="stylesheet"', '<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="preconnect" href="https://fonts.googleapis.com">'
                      '<link href="https://fonts.googleapis.com/css2?family=Bitter:wght@600;700&family=Figtree:wght@400;600;700&display=swap" rel="stylesheet"><link rel="stylesheet"', 1)
    htm = htm.replace('</head>', gen.ADSENSE + '</head>', 1)
    assert '.html"' not in re.sub(r'href="https?://[^"]+"', '', htm), f'enlace sin adaptar en {slug}'
    return htm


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
'''

if __name__ == '__main__':
    for p in m.PAGES:
        open(os.path.join(PUB, p['slug'] + '.html'), 'w').write(adaptar(m.page(p), p['slug']))
    for g in m.GUIDES:
        open(os.path.join(PUB, g['slug'] + '.html'), 'w').write(adaptar(m.guide(g), g['slug']))
    open(os.path.join(PUB, 'secciones.css'), 'w').write(m.CSS + MARCA)
    shutil.copy(os.path.join(SRC, 'calc.js'), PUB)
    # El sitemap lo escribe scripts/generar.py (ejecutarlo después de este).
    print('OK:', ', '.join(SLUGS))
