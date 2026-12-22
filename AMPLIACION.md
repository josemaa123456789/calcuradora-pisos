# Plan de ampliación de calculadorapisos.com

Propuesto el 14/12/2026 por el chat principal de Jose (coordinador) y ajustado ese mismo día por el proyecto «calculadorapisos.com», que lo mantiene al día. Las reglas de `CLAUDE.md` siguen mandando (cifras fiscales verificables, nada inventado, regenerar y probar en ordenador y móvil antes de publicar).

## Bloques, por orden

1. **Asistente «comprar un piso de principio a fin»**: encadena precio máximo, gastos de compra e ITP, hipoteca y rentabilidad, con un resultado que se puede compartir por enlace e imprimir.
2. **Datos vivos**: euríbor del mes (Banco de España) e IPC/IRAV (INE) actualizados solos, con páginas «Euríbor hoy» e «IRAV de este mes» y su histórico. Que alimenten también la calculadora del euríbor, la de subida del alquiler y el tipo por defecto del asistente.
3. **Plusvalía municipal en las ciudades grandes**: las páginas de gastos de compra por comunidad ya existen (`gastos-comprar-piso-*`, 19 y su índice), así que este bloque queda en la plusvalía, que la fija cada ayuntamiento: tipo y coeficientes de la ordenanza de cada capital, solo con la ordenanza publicada como fuente.
4. **Calculadoras nuevas con demanda**: cambiar la hipoteca de banco (subrogación y novación), cancelar la hipoteca, vivienda nueva (IVA y AJD), alquiler turístico frente a larga duración, reducción del IRPF del casero.
5. **Comparador de hasta tres pisos** guardados en el navegador del visitante, sin datos personales.
6. **Guías de 8 a unas 25**, agrupadas por momento (comprar, hipotecarse, alquilar como casero, vender), cada una enlazada a su calculadora.
7. **Glosario hipotecario e inmobiliario** (TAE, TIN, FEIN, arras, nota simple…) en fichas cortas.
8. **Portada y navegación por «qué quieres hacer»**, rendimiento y accesibilidad, manteniendo el diseño de calle residencial, siempre en claro.
9. **Calculadoras incrustables** para otras webs, con enlace de vuelta.
10. **Dato oficial del alquiler del municipio** (de preciorealdelalquiler.com) dentro de la calculadora de rentabilidad.

## Ya hecho, para no repetir

- 14/12/2026, trabajo de visitas de Titus (PR 5, 6 y 7): «Calculadora de ITP en [comunidad] 2026» en 19 comunidades, subida del alquiler 2027, rentabilidad con hipoteca, `llms.txt`, etiquetas para redes e IndexNow.
- 14/12/2026: «¿Cuánto alquiler puedo pagar?» publicada (PR 4).
- La tienda con Stripe (PR 3) la lleva otra tarea del chat principal: no tocarla desde este plan.
- La calculadora nueva de los lunes puede salir de los bloques 3 y 4; la revisión de los jueves sigue igual.

## Reparto con Titus (visitas)

- Este proyecto lleva contenido, datos y herramientas nuevas.
- El trabajo «Aumentar visitas de las webs» de Titus lleva palabras clave, títulos, sitemaps, Bing, Search Console y la revisión de los lunes.
- Antes de crear un tipo de página nuevo, mirar el chat de Titus por si la búsqueda ya está estudiada. Cada publicación se le comunica a Titus en una línea. (Desde este proyecto no se puede leer ese chat: se sigue sin él y el chat principal le pasa el aviso.)
- El contador manual de Cloudflare se quitó el 14/12/2026 a propósito (duplicaba el automático): no volver a añadirlo.
- Lo que necesite una decisión de Jose (dinero, textos legales, datos suyos) se le pregunta a él.

## Registro

Al terminar un bloque, se marca aquí con la fecha y una línea de resumen.

- 14/12/2026, bloque 1: asistente «Comprar un piso, de principio a fin» en `/comprar-piso-paso-a-paso` (`src/comprar-piso-paso-a-paso.html`). Cinco pasos encadenados: precio máximo (con los gastos reales de la comunidad elegida), gastos e impuesto (ITP, o IVA/IGIC/IPSI y AJD en obra nueva, leídos de `base-calculadoras/calc.js`), hipoteca, vivir o alquilar (coste mensual o rentabilidad bruta, neta, cashflow y sobre tu dinero) y resumen para imprimir o compartir por enlace con las cifras en la dirección. Enlazado desde la guía de comprar para alquilar y desde «Cuánto me presta el banco».
- 22/12/2026, bloques 8 y 9, y parte del 4 y del 6: portada e índices por «qué quieres hacer» (`GRUPOS` en `scripts/generar.py`; toda calculadora o guía nueva tiene que estar en un grupo o el script se para), páginas relacionadas por tema, migas de pan, tipografías propias, caché (`public/_headers`), página 404, enlace para compartir cada cálculo y calculadoras para insertar (`/insertar-calculadora`). Calculadoras nuevas: ahorro para comprar, vivienda nueva (IVA y AJD) y cuánto me queda al vender. Seis guías nuevas: prórroga del alquiler, quién paga cada gasto, arras, valor de referencia, exención por reinversión y vender un piso. Datos al día con el Real Decreto-ley 29/2026 (coeficientes de plusvalía, reducciones del IRPF, tope del 2 % y prórroga). Quedan del bloque 4: cancelar la hipoteca.
- 22/12/2026, bloque 2 (parte del IPC y el IRAV, hecha por Titus): `scripts/indices.py` descarga del INE el IRAV y el IPC general a `data/indices.json`; la calculadora de subida del alquiler los trae puestos por mes y la guía IPC/IRAV lleva la tabla completa. Se actualiza sola con `.github/workflows/indices.yml`. Sin página nueva: Jose decidió el 22/12 mejorar lo que ya existe. Falta el euríbor.
