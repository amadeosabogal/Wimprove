# Wimprove

Sitio web estático de Wimprove (HTML, CSS y JavaScript, sin framework).

## Ver el sitio en local

```bash
python -m http.server 8000
```

Luego abre `http://localhost:8000`. Hay que usar un servidor: las páginas internas son carpetas con `index.html`.

## Estructura

| Ruta | Qué es |
| --- | --- |
| `index.html` | Home (hand-written). Su header y footer se regeneran desde `tools/` |
| `productos/`, `soluciones/`, `nosotros/`, `servicios/`, `contactanos/` | Páginas generadas |
| `catalogo/productos/<producto>/`, `catalogo/soluciones/<solucion>/` | Fichas (mismas URLs que la web actual) |
| `css/styles.css` | Estilos compartidos · `css/pages.css` solo en páginas internas |
| `js/main.js` | Scroll suave, animaciones de entrada, menú, formularios · `js/pages.js` solo en páginas internas |
| `assets/` | Imágenes (WebP), logos y videos · `assets/phosphor/`: iconos Phosphor 2.1.1 (MIT), solo los pesos bold y fill, en woff2 |
| `tools/` | Generador de páginas y utilidades |

## Editar contenido

Las páginas internas se generan con Python 3 (sin dependencias):

```bash
python tools/build.py
```

- `tools/data.py`: productos, soluciones y datos de contacto.
- `tools/pages.py`: el texto de cada página.
- `tools/layout.py`: header, footer, `<head>` y componentes (tarjetas, pasos, tabs, FAQ…).

Cambiar el menú o el footer: edita `tools/layout.py` y ejecuta `build.py`; también actualiza la Home.
No edites a mano las páginas generadas, se sobrescriben. La Home sí se edita a mano (excepto lo que está
entre `<!-- build:header -->` y `<!-- build:footer -->`).

### Texto y HTML en `tools/pages.py`

Los textos se escriben normales: todo parámetro de texto (título, lead, etiquetas, `alt`…) se escapa solo, así
que `"I+D & BPO"` es válido. Si un texto lleva HTML a propósito:

- Para resaltar una parte de un título usa `hl("palabra")`: `"Wi " + hl("IAudit")`.
- Para negrita en una lista usa una tupla: `bullet_list([("Procesamiento rápido.", "Evalúa miles...")])`.
- Para cualquier otro HTML escrito a mano, envuélvelo en `Safe("<b>...</b>")`.

Los parámetros que reciben bloques ya armados (`inner`, `body`, `media`, `copy`, `ctas`, `extra`) no se escapan: ahí
va lo que devuelven otros componentes. Si ves `&lt;` o `&quot;` en una página, falta un `Safe(...)`.

Después de generar, revisa enlaces y anclas:

```bash
python tools/check_links.py
```

## Datos de contacto

Se escriben una sola vez, en `tools/data.py` (`CONTACT`; `CONTACT_IAUDIT` para la ficha de Wi IAudit). De ahí salen el
footer, la página Contáctanos, el bloque de contacto del Home (entre los marcadores `build:contact-info`,
`build:contact-map` y `build:contact-form`) y el correo del mensaje de error del formulario (`data-email`, que lee
`js/main.js`). Para cambiar un correo o un teléfono: edita `data.py` y ejecuta `python tools/build.py`.

## Formulario de contacto

Envía a HubSpot (portal y formulario en `js/main.js`, constante `HUBSPOT`). No envíes pruebas reales.

## Analítica y seguimiento

`ANALYTICS` en `tools/data.py` está **vacío: hoy no se carga ningún script de seguimiento**. Para activar uno, pega su ID
(GTM, Google Ads, Clarity o el portal de HubSpot) y ejecuta `python tools/build.py`; los scripts se añaden solos a las
21 páginas. Los IDs se validan al generar. Antes de activar cualquiera hay que decidir el aviso de cookies y actualizar
la política de privacidad, que hoy no menciona cookies.

## Favicon

`assets/brand/favicon.png` es el mismo archivo que usa wimprove.com (16×16 px). Si el cliente entrega uno más grande,
reemplázalo y ajusta el `<link rel="icon">` en `tools/layout.py` y en `index.html`.

## Pendiente antes de publicar

- Pegar los IDs en `ANALYTICS` (GTM, Google Ads, Clarity, seguimiento de HubSpot) y decidir el aviso de cookies.
- Integrar el chat WISA/WhatsApp flotante (la web actual carga dos widgets propios; confirmar cuál debe ir).
- Aprobar con el cliente el texto de Helpdesk (la web actual tiene "Lorem ipsum" en esa tarjeta).
