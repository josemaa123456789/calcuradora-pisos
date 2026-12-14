# Calculadora de pisos (calculadorapisos.com)

Proyecto en producción: calculadoras gratuitas para propietarios de pisos de alquiler (atraen visitas desde Google) y una plantilla de pago para gestionar los alquileres (genera ingresos).

## Qué hay

| Carpeta | Qué es |
|---|---|
| `src/` | Calculadoras propias (rentabilidad, hipoteca, cuánto me presta el banco, amortización anticipada, comprar o alquilar, precio máximo, cuánto alquiler puedo pagar, subida del alquiler). `src/guias/`: guías. `src/legal/`: páginas legales. |
| `scripts/secciones.py` | Genera ITP, gastos de compra, plusvalía y la guía a partir de `base-calculadoras/` (ejecutar primero). |
| `scripts/generar.py` | Genera las páginas de `src/`, el sitemap completo y `llms.txt` (ejecutar después). Define el menú, la lista de calculadoras (`CALCULADORAS`), los índices `/calculadoras` y `/guias`, AdSense y los datos del titular. |
| `public/` | La web generada. `estilo.css` y `comun.js` son de las páginas de `src/`; `secciones.css` y `calc.js` de las de `secciones.py`; `cabecera.css` es común a todas. `tienda.html` se edita a mano. |
| `worker/` | Entrega cada producto en `/descarga` solo si Stripe confirma el pago. El producto sale de `metadata.producto` del Payment Link (`kit`, `plantillas`, `pack`; sin dato, la plantilla de gestión). |
| `producto/` | Plantilla `.xlsx`, portada y textos de venta. `producto/kit/` y `producto/plantillas/`: archivos del Kit del inversor y las Plantillas para caseros, copiados de `kit-inversor/` y `plantillas-caseros/` del repositorio precio-real-del-alquiler (se regeneran allí con sus scripts). Todo va dentro del Worker, nunca en `public/`. |
| `scripts/plantilla.py` | Regenera la plantilla: `python3 scripts/plantilla.py producto/plantilla-gestion-alquileres.xlsx` (desde la raíz) |
| `wrangler.jsonc` | Configuración de Cloudflare. |
| `base-calculadoras/` | Lógica y textos de ITP, gastos de compra, plusvalía y la guía del seguro de impago (copia de `web-calculadoras/src` del repositorio youtube-autopilot, del 01/12/2026). Los tipos fiscales viven en `calc.js`. |

## Regenerar la web

Desde la raíz del repositorio: `python3 scripts/secciones.py && python3 scripts/generar.py`. Diseño (01/12/2026, a petición del propietario: ni todo blanco ni todo oscuro): calle residencial española. Cabecera verde persiana `#1F5F4A`, banda del título ocre `#F2BE4A` con una fachada dibujada (ventanas con persianas y cartel de SE ALQUILA), fondo cielo `#EEF3F2`, resultados en panel verde. Tipos: Bitter (títulos) y Figtree (texto). Sin modo oscuro.

## Cómo funciona la venta

1. El visitante pulsa «Descargar la plantilla · 9 €» y paga en un Payment Link de Stripe.
2. Stripe le redirige a `https://TU-DOMINIO/descarga?session_id={CHECKOUT_SESSION_ID}`.
3. El Worker pregunta a Stripe si esa sesión está pagada y, solo entonces, le deja descargar los archivos de ese producto.

| Producto | Precio | Payment Link | Archivos |
|---|---|---|---|
| Plantilla de gestión de alquileres | 9 € | https://buy.stripe.com/9B6aEZeb4c475My1i85Ne00 | `plantilla-gestion-alquileres.xlsx` |
| Kit del inversor | 24 € | https://buy.stripe.com/bJe3cx1oi1pt5Myf8Y5Ne01 | analizador y guía en PDF |
| Plantillas para caseros | 9 € | https://buy.stripe.com/bJeeVf8QKecf3Eq8KA5Ne02 | contrato, inventario, recibo y control |
| Pack completo | 29 € | https://buy.stripe.com/eVqeVfff82txa2Ogd25Ne03 | los seis archivos |

Los tres enlaces nuevos se crearon el 13/12/2026 en pausa: hay que activarlos en Stripe (Payment Links → Activar) al publicar.

## Puesta en marcha

1. **Publicar la web.** Cloudflare → Workers y Pages → Crear → Importar un repositorio → `rentabilidad-alquiler`. Sin comando de compilación. Anota la dirección que te da (`…workers.dev`) o asigna tu dominio.
2. **Clave de Stripe en Cloudflare.** Debe ser una clave secreta o restringida (`rk_live_…` / `sk_live_…`), nunca la publicable (`pk_live_…`). Si se guarda como variable de compilación, `scripts/copiar-clave.sh` la copia al Worker en cada publicación. Stripe → Desarrolladores → Claves de API → Crear clave restringida con permiso de **lectura** en «Checkout Sessions» (nada más). En Cloudflare → el Worker → Ajustes → Variables y secretos → Añadir → tipo *Secreto*, nombre `STRIPE_SECRET_KEY`, pegar la clave.
3. **Producto y Payment Link.** Stripe → Catálogo de productos → Añadir producto, con los textos de `producto/ficha-venta.md`, precio único 9 €. Crear Payment Link → pestaña «Después del pago» → «No mostrar página de confirmación» → redirigir a `https://TU-DOMINIO/descarga?session_id={CHECKOUT_SESSION_ID}`.
4. **Botón de compra.** Pegar el Payment Link en `public/index.html`, línea `const COMPRA='';`.
5. **Probar** en modo de prueba de Stripe (tarjeta 4242 4242 4242 4242) antes de activar el modo real; en modo prueba la clave debe ser también de prueba.
6. **Google.** Dar de alta el dominio en Google Search Console.

## Fiscalidad

Con Stripe el vendedor eres tú: debes cobrar IVA (21 % en España) y, si vendes a particulares de otros países de la UE por encima de 10.000 € al año, aplicar el IVA de su país mediante la ventanilla única (OSS). Stripe Tax puede calcularlo automáticamente. Consulta con un asesor si hace falta darse de alta como autónomo.
