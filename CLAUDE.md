# calculadorapisos.com

Repositorio exclusivo de la web https://calculadorapisos.com: calculadoras gratuitas de vivienda y alquiler, guías, páginas legales y la venta de la plantilla de gestión de alquileres. No metas aquí otros proyectos.

## Cómo está hecha

- `src/`: calculadoras propias (una por archivo: bloque `<!--meta {...} -->`, HTML y, tras `<!--script-->`, su JS). `src/guias/`: guías. `src/legal/`: páginas legales.
- `base-calculadoras/`: ITP, gastos de compra, plusvalía y la guía del seguro de impago. Los tipos fiscales (ITP y AJD por comunidad) están en `base-calculadoras/calc.js`; las páginas por comunidad también los leen de ahí.
- `scripts/secciones.py` y luego `scripts/generar.py` regeneran `public/`. Nunca edites a mano los HTML de `public/` que salen de los scripts (todos menos `tienda.html`).
- `scripts/generar.py` define el menú, la lista `CALCULADORAS`, los datos del titular, el código de AdSense y el sitemap.
- `scripts/indices.py` descarga del INE el IRAV y el IPC a `data/indices.json` (lo lanza cada mes `.github/workflows/indices.yml`, que regenera y publica solo si hay un mes nuevo). En `src/`, las marcas `[[MES]]`, `[[IRAV]]`, `[[IPC]]`, `[[TABLA_ANO]]` y `[[TABLA_TODA]]` se rellenan con esos datos: no escribas esas cifras a mano.
- `worker/`: entrega la plantilla en `/descarga` solo si Stripe confirma el pago. `producto/`: la plantilla (`scripts/plantilla.py` la regenera).
- Diseño: calle residencial española (verde persiana, fachada ocre, cielo), Bitter + Figtree, siempre en claro. Lo pidió el propietario el 01/12/2026: ni todo blanco ni todo oscuro.

## Reglas

1. Cada push a `main` se publica en producción (Cloudflare Workers, proyecto `rentabilidad-alquiler`). Antes de subir: `python3 scripts/secciones.py && python3 scripts/generar.py`, probar las páginas tocadas en ordenador y en móvil, y `npx wrangler@4 deploy --dry-run`.
2. Nunca guardes claves (Stripe, Cloudflare) en el repositorio. La clave de Stripe va en Cloudflare como `STRIPE_SECRET_KEY`.
3. Datos fiscales: solo cifras verificables; si las fuentes no coinciden, la página lo avisa y remite a la agencia tributaria. Revisados en diciembre de 2026.
4. Nada de datos inventados, testimonios falsos ni cifras de ventas.
5. La tienda (`public/tienda.html`) se edita a mano.
