#!/bin/sh
# Se ejecuta en cada publicación de Cloudflare (Workers Builds).
# Si STRIPE_SECRET_KEY está guardada como variable de compilación, la copia
# como secreto del Worker para que la web pueda leerla. Nunca imprime la clave.
if [ -n "$STRIPE_SECRET_KEY" ] && [ -n "$CLOUDFLARE_API_TOKEN" ] && [ -z "$CLAVE_COPIADA" ]; then
  export CLAVE_COPIADA=1
  printf %s "$STRIPE_SECRET_KEY" | npx --yes wrangler@4 secret put STRIPE_SECRET_KEY >/dev/null 2>&1 \
    && echo "Clave de Stripe copiada como secreto del Worker." \
    || echo "Aviso: no se pudo copiar la clave de Stripe como secreto."
else
  echo "Sin clave de Stripe en la compilación: no se copia nada."
fi
exit 0
