# Queratocono · Enlace Visual

Landing page informativa de Enlace Visual sobre queratocono, síntomas, valoración y tratamientos. Incluye imágenes WebP, galerías de tratamientos, enlaces de contacto y reseñas con sus fuentes.

Sitio: https://queratocono.enlacevisual.com.mx

## Sitio estático

Los archivos de producción están en `dist/`: HTML, CSS, JavaScript e imágenes WebP. No requiere compilación ni dependencias para servir el sitio.

Para revisarlo localmente:

```sh
python3 -m http.server 8000 --directory dist
```

Abre http://localhost:8000. El directorio público del alojamiento es `dist/`.

## Cloudflare Workers

- Worker: `enlace-visual-queratocono`.
- Ruta: `queratocono.enlacevisual.com.mx/*`, en la zona `enlacevisual.com.mx`.
- `worker.js` sirve los archivos mediante el binding `ASSETS`.
- `wrangler.jsonc` define la configuración reproducible; los archivos estáticos están en `./dist`.

Con acceso autorizado a la cuenta y zona de Cloudflare, el despliegue puede realizarse desde la raíz del repositorio con `npx wrangler deploy`. La autenticación se administra fuera del repositorio. No hay integración de despliegue continuo configurada aquí.

## Reversión

Para volver al alojamiento anterior, desasocia únicamente la ruta de este subdominio del Worker y restaura su configuración previa desde el registro administrativo privado. Conserva los registros TXT y las demás rutas y registros DNS sin cambios. Los valores operativos del alojamiento anterior no se almacenan en este repositorio público.

La información del sitio es educativa y no sustituye una valoración oftalmológica personalizada.
