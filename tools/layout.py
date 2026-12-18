"""Layout compartido (head, header, footer) y componentes HTML reutilizables.

Regla de escapado (una sola):
- Todo parámetro de TEXTO (título, lead, etiqueta, alt, atributos...) se escapa con esc(). Se escribe normal:
  "I+D & BPO" sale como "I+D &amp; BPO".
- Si un texto lleva HTML a propósito, se marca con Safe(...) o se arma con hl(...). Safe no se vuelve a escapar,
  y al sumarlo con texto normal ("Wi " + hl("IAudit")) la parte normal se escapa sola.
- Los parámetros que son bloques de HTML ya armado (inner, body, media, copy, ctas, extra, value) no se escapan:
  reciben lo que devuelven otros componentes.
"""
import re
from urllib.parse import quote
from functools import wraps
from html import escape as _escape

from data import ANALYTICS, CONTACT, CONTACT_IAUDIT, FLOATING, PRIVACY_URL, PRODUCTS, SITE, SOLUTIONS


class Safe(str):
    """Cadena que ya es HTML válido: esc() la deja tal cual."""
    __slots__ = ()

    def __html__(self):
        return self

    def __add__(self, other):
        return Safe(str.__add__(self, esc(other)))

    def __radd__(self, other):
        return Safe(esc(other) + str(self))


def esc(text, quote=True):
    """Escapa texto para HTML (también comillas, por si va en un atributo). No toca lo marcado con Safe."""
    if isinstance(text, Safe):
        return text
    return _escape(str(text), quote=quote)


def html(fn):
    """Decorador: lo que devuelve el componente es HTML ya armado (Safe), así se puede sumar con otros sin reescapar."""
    @wraps(fn)
    def wrapper(*args, **kwargs):
        return Safe(fn(*args, **kwargs))
    return wrapper


def hl(text):
    """Resalta una parte de un título: hl("operación") -> <span class="hl">operación</span>."""
    return Safe(f'<span class="hl">{esc(text)}</span>')


@html
def ic(name):
    return f'<i class="ph-bold ph-{esc(name)}" aria-hidden="true"></i>'


def root_for(path):
    """Prefijo relativo hacia la raíz del sitio desde una ruta como 'catalogo/productos/wi-iaudit/'."""
    clean = path.strip("/")
    return "../" * (clean.count("/") + 1) if clean else ""


# ---------------------------------------------------------------- header / footer

@html
def _menu_links(items, base, root):
    return "".join(
        f'<a class="menu__link" href="{root}{base}{i["slug"]}/"><span class="menu__icon">{ic(i["icon"])}</span>'
        f'<span><span class="menu__title">{esc(i["name"])}</span><span class="menu__desc">{esc(i["menu"])}</span></span></a>'
        for i in items
    )


@html
def header(root, section="", home=False):
    def link(key, label, href, menu=""):
        current = ' aria-current="page"' if section == key else ""
        caret = f' {ic("caret-down")}' if menu else ""
        return (f'<li class="nav__item{" has-menu" if menu else ""}"><a class="nav__link" href="{href}"{current}>{label}{caret}</a>{menu}</li>')

    brand = "#inicio" if home else (root or "./")
    cls = "site-header is-visible"
    products_menu = f'<div class="menu menu--wide">{_menu_links(PRODUCTS, "catalogo/productos/", root)}</div>'
    solutions_menu = f'<div class="menu">{_menu_links(SOLUTIONS, "catalogo/soluciones/", root)}</div>'
    return f"""<header class="{cls}" id="header">
    <div class="container header__inner">
      <a class="brand" href="{brand}" aria-label="Wimprove, ir al inicio">
        <img src="{root}assets/brand/logo-wimprove.svg" alt="Wimprove" width="92" height="44" />
      </a>

      <nav class="nav" id="nav" aria-label="Principal">
        <ul class="nav__list">
          {link("productos", "Productos", root + "productos/", products_menu)}
          {link("soluciones", "Soluciones", root + "soluciones/", solutions_menu)}
          {link("nosotros", "Nosotros", root + "nosotros/")}
          {link("servicios", "Servicios", root + "servicios/")}
          <li class="nav__item nav__item--cta"><a class="btn btn--sm" href="{root}contactanos/">Contáctanos</a></li>
        </ul>
      </nav>

      <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="nav" aria-label="Abrir menú">
        <span></span><span></span>
      </button>
    </div>
  </header>"""


@html
def footer(root):
    prods = "".join(f'<li><a href="{root}catalogo/productos/{p["slug"]}/">{esc(p["name"])}</a></li>' for p in PRODUCTS)
    sols = "".join(f'<li><a href="{root}catalogo/soluciones/{s["slug"]}/">{esc(s["name"])}</a></li>' for s in SOLUTIONS)
    return f"""<footer class="site-footer on-dark">
    <div class="container">
      <div class="footer__grid">
        <div class="footer__brand">
          <img src="{root}assets/brand/logo-footer.svg" alt="Wimprove" width="150" height="60" loading="lazy" />
          <p>Soluciones BPO y Contact Center con tecnología omnicanal e inteligencia artificial.</p>
          <div class="social">
            <a href="{esc(CONTACT['facebook'])}" target="_blank" rel="noopener" aria-label="Wimprove en Facebook"><i class="ph-bold ph-facebook-logo"></i></a>
            <a href="{esc(CONTACT['linkedin'])}" target="_blank" rel="noopener" aria-label="Wimprove en LinkedIn"><i class="ph-bold ph-linkedin-logo"></i></a>
          </div>
        </div>
        <nav class="footer__col" aria-label="Productos">
          <h3>Productos</h3>
          <ul>{prods}</ul>
        </nav>
        <nav class="footer__col" aria-label="Soluciones">
          <h3>Soluciones</h3>
          <ul>{sols}</ul>
        </nav>
        <nav class="footer__col" aria-label="Compañía">
          <h3>Compañía</h3>
          <ul>
            <li><a href="{root}nosotros/">Nosotros</a></li>
            <li><a href="{root}servicios/">Servicios</a></li>
            <li><a href="{root}contactanos/">Contacto</a></li>
            <li><a href="{root}{PRIVACY_URL}">Política de privacidad</a></li>
          </ul>
        </nav>
      </div>
      <div class="footer__bottom">
        <p>© <span id="year">2026</span> Wimprove. Todos los derechos reservados.</p>
        <p>Para fines de calidad y por su seguridad la llamada puede ser grabada (voz).</p>
      </div>
    </div>
  </footer>"""


# ---------------------------------------------------------------- página completa

HEAD_JS = """<script>
    // Marca JS activo antes del primer pintado (evita parpadeos en las animaciones de entrada).
    (function (d) {
      var c = d.documentElement.classList;
      c.add('js');
      if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) c.add('reduced');
      // Si los scripts externos no cargan, se muestra todo el contenido.
      setTimeout(function () { if (!window.__wimproveReady) c.add('show-all'); }, 4000);
    })(document);
  </script>"""


def _analytics_id(key, pattern):
    value = ANALYTICS.get(key, "").strip()
    if value and not re.fullmatch(pattern, value):
        raise SystemExit(f"ANALYTICS['{key}'] = {value!r} no parece un ID válido (formato esperado: {pattern})")
    return value


def analytics_head():
    """Scripts de seguimiento para el <head>. Cada uno solo sale si su ID está en data.ANALYTICS."""
    gtm = _analytics_id("gtm", r"GTM-[A-Z0-9]+")
    ads = _analytics_id("google_ads", r"AW-\d+")
    clarity = _analytics_id("clarity", r"[a-z0-9]+")
    hubspot = _analytics_id("hubspot", r"\d+")
    banner = _analytics_id("hubspot_banner", r"\d+")
    out = ""
    if banner:
        out += (f'<!-- HubSpot aviso de cookies (el aviso lo configura HubSpot) -->\n  <script type="text/javascript" id="cookieBanner-{banner}" '
                f'src="https://js.hs-banner.com/v2/{banner}/banner.js" data-cookieconsent="ignore" data-hs-ignore="true" '
                f'data-loader="hs-scriptloader" data-hsjs-portal="{banner}" data-hsjs-env="prod" data-hsjs-hublet="na1"></script>\n  ')
    if gtm:
        out += ("<!-- Google Tag Manager -->\n  <script>(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':new Date().getTime(),event:'gtm.js'});"
                "var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;"
                f"j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','{gtm}');</script>\n  "
                "<!-- End Google Tag Manager -->\n  ")
    if ads:
        out += (f'<!-- Google Ads -->\n  <script async src="https://www.googletagmanager.com/gtag/js?id={ads}"></script>\n  '
                f"<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','{ads}');</script>\n  ")
    if clarity:
        out += ("<!-- Microsoft Clarity -->\n  <script>(function(c,l,a,r,i,t,y){c[a]=c[a]||function(){(c[a].q=c[a].q||[]).push(arguments)};"
                "t=l.createElement(r);t.async=1;t.src=\"https://www.clarity.ms/tag/\"+i;y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);"
                f"}})(window,document,\"clarity\",\"script\",\"{clarity}\");</script>\n  ")
    if hubspot:
        out += f'<!-- HubSpot seguimiento -->\n  <script type="text/javascript" id="hs-script-loader" async defer src="https://js.hs-scripts.com/{hubspot}.js"></script>\n  '
    return Safe(out)


@html
def floating_actions(root=""):
    """Botones flotantes de la web actual: Messenger, WhatsApp, videollamada y chat. Solo WhatsApp está conectado:
    los demás son maqueta (ventana de datos y avisos) hasta conectarlos con WISA. Los maneja js/main.js."""
    wa = (f"https://api.whatsapp.com/send?phone={esc(FLOATING['whatsapp'])}"
          f"&amp;text={esc(quote(FLOATING['whatsapp_text'], safe=''))}")
    return f"""<div class="float-actions" role="group" aria-label="Contacto rápido">
    <button type="button" class="float-btn float-btn--messenger" data-float-note="Messenger" aria-label="Messenger"><i class="ph-fill ph-messenger-logo" aria-hidden="true"></i></button>
    <a class="float-btn float-btn--whatsapp" href="{wa}" target="_blank" rel="noopener" aria-label="WhatsApp"><i class="ph-fill ph-whatsapp-logo" aria-hidden="true"></i></a>
    <button type="button" class="float-btn float-btn--video" data-float-open="call" aria-label="Videollamada" aria-haspopup="dialog"><i class="ph-bold ph-video-camera" aria-hidden="true"></i></button>
    <button type="button" class="float-btn float-btn--chat" data-float-note="Chat web" aria-label="Chat web"><i class="ph-fill ph-chat-circle-dots" aria-hidden="true"></i></button>
  </div>
  <p class="float-note" role="status" aria-live="polite" hidden></p>
  <div class="call-modal" id="call-modal" role="dialog" aria-modal="true" aria-labelledby="call-title" hidden>
    <div class="call-modal__card">
      <button type="button" class="call-modal__close" data-float-close aria-label="Cerrar"><i class="ph-bold ph-x" aria-hidden="true"></i></button>
      <i class="ph-bold ph-headset call-modal__icon" aria-hidden="true"></i>
      <h2 id="call-title">Ingresa tus datos</h2>
      <form class="call-form" novalidate>
        <div class="call-field"><input name="nombre" type="text" placeholder="Nombre y apellido" autocomplete="name" aria-label="Nombre y apellido" required /></div>
        <div class="call-field"><input name="telefono" type="tel" placeholder="Teléfono" autocomplete="tel" aria-label="Teléfono" required /></div>
        <div class="call-field"><input name="documento" type="text" placeholder="Documento" aria-label="Documento" required /></div>
        <label class="check"><input type="checkbox" name="acepto" required /><span>Sí, acepto la <a href="{root}{PRIVACY_URL}" target="_blank" rel="noopener">política de privacidad</a></span></label>
        <button class="btn btn--call" type="submit">EMPECEMOS <i class="ph-bold ph-arrow-right" aria-hidden="true"></i></button>
        <p class="call-form__status" role="status" aria-live="polite"></p>
        <p class="call-form__note">* Para fines de calidad y por su seguridad la llamada puede ser grabada (voz)</p>
      </form>
    </div>
  </div>"""


def analytics_body():
    """Parte del seguimiento que va justo después de <body> (el <noscript> de GTM)."""
    gtm = _analytics_id("gtm", r"GTM-[A-Z0-9]+")
    if not gtm:
        return Safe("")
    return Safe(f'\n  <!-- Google Tag Manager (noscript) -->\n  <noscript><iframe src="https://www.googletagmanager.com/ns.html?id={gtm}" '
                'height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>\n  <!-- End Google Tag Manager (noscript) -->')


def render(path, title, desc, body, section="", noindex=False, root=None):
    root = root if root is not None else root_for(path)
    full_title = title if title.startswith("Wimprove") else f"{title} | Wimprove"
    robots = '\n  <meta name="robots" content="noindex" />' if noindex else ""
    canonical = f"{SITE}/{path.strip('/')}/" if path.strip("/") else f"{SITE}/"
    return f"""<!DOCTYPE html>
<html lang="es">

<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{esc(full_title)}</title>
  <meta name="description" content="{esc(desc, quote=True)}" />
  <meta name="theme-color" content="#012832" />{robots}
  <link rel="canonical" href="{canonical}" />
  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="Wimprove" />
  <meta property="og:locale" content="es_MX" />
  <meta property="og:title" content="{esc(full_title, quote=True)}" />
  <meta property="og:description" content="{esc(desc, quote=True)}" />
  <meta property="og:url" content="{canonical}" />
  <meta property="og:image" content="{SITE}/assets/img/welcome-bg.webp" />
  <meta name="twitter:card" content="summary_large_image" />
  <link rel="icon" type="image/png" sizes="16x16" href="{root}assets/brand/favicon.png" />

  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Sora:wght@500;600;700&display=swap" rel="stylesheet" />

  {HEAD_JS}
  {analytics_head()}<link rel="preload" href="{root}assets/phosphor/Phosphor-Bold.woff2" as="font" type="font/woff2" crossorigin />
  <link rel="stylesheet" href="{root}assets/phosphor/bold.css" />
  <link rel="stylesheet" href="{root}assets/phosphor/fill.css" />
  <link rel="stylesheet" href="{root}css/styles.css" />
  <link rel="stylesheet" href="{root}css/pages.css" />
  <noscript>
    <style>
      [data-reveal] {{ opacity: 1 !important; transform: none !important; }}
    </style>
  </noscript>
</head>

<body>{analytics_body()}
  <a class="skip-link" href="#main">Saltar al contenido</a>
  <div class="progress" aria-hidden="true"><span></span></div>

  {header(root, section)}

  <main id="main">
{body}
  </main>

  {footer(root)}

  {floating_actions(root)}

  <a class="to-top" href="#main" aria-label="Volver arriba"><i class="ph-bold ph-arrow-up" aria-hidden="true"></i></a>

  <script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.2/gsap.min.js" integrity="sha384-d+vyQ0dYcymoP8ndq2hW7FGC50nqGdXUEgoOUGxbbkAJwZqL7h+jKN0GGgn9hFDS" crossorigin="anonymous"></script>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.2/ScrollTrigger.min.js" integrity="sha384-poC0r6usQOX2Ayt/VGA+t81H6V3iN9L+Irz9iO8o+s0X20tLpzc9DOOtnKxhaQSE" crossorigin="anonymous"></script>
  <script src="https://cdn.jsdelivr.net/npm/lenis@1.1.14/dist/lenis.min.js" integrity="sha384-O55L/6rhHr9CFvrxqv5luxOCcmVaBmETbZbJDP+Do8T0pztTACsFBD/IXCNkj7DV" crossorigin="anonymous"></script>
  <script src="{root}js/main.js"></script>
  <script src="{root}js/pages.js"></script>
</body>

</html>
"""


# ---------------------------------------------------------------- componentes

@html
def crumbs(root, trail):
    items = [("Inicio", root or "./")] + trail
    lis = []
    for i, (label, href) in enumerate(items):
        if i == len(items) - 1:
            lis.append(f'<li aria-current="page">{esc(label)}</li>')
        else:
            lis.append(f'<li><a href="{esc(href)}">{esc(label)}</a></li>')
    return f'<nav class="crumbs" aria-label="Ruta de navegación"><ol>{"".join(lis)}</ol></nav>'


@html
def page_hero(root, trail, eyebrow, title, lead="", ctas="", media=""):
    has_media = " has-media" if media else ""
    lead_html = f'<p class="lead">{esc(lead)}</p>' if lead else ""
    ctas_html = f'<div class="page-hero__ctas">{ctas}</div>' if ctas else ""
    media_html = f'<div class="page-hero__media">{media}</div>' if media else ""
    return f"""    <section class="page-hero on-dark">
      <span class="deco deco--a" aria-hidden="true"></span>
      <span class="deco deco--b" aria-hidden="true"></span>
      <div class="container page-hero__grid{has_media}">
        <div class="page-hero__copy">
          {crumbs(root, trail)}
          <span class="eyebrow">{esc(eyebrow)}</span>
          <h1 class="display">{esc(title)}</h1>
          {lead_html}
          {ctas_html}
        </div>
        {media_html}
      </div>
    </section>"""


@html
def section(inner, *, eyebrow="", title="", lead="", soft=False, sid="", center=False, cls=""):
    head = ""
    if eyebrow or title:
        parts = []
        if eyebrow:
            parts.append(f'<span class="eyebrow" data-reveal>{esc(eyebrow)}</span>')
        if title:
            parts.append(f'<h2 class="h2" data-split>{esc(title)}</h2>')
        if lead:
            parts.append(f'<p class="lead section__lead" data-reveal>{esc(lead)}</p>')
        head = f'<div class="section__head section__head--stack{" section__head--center" if center else ""}"><div>{"".join(parts)}</div></div>'
    id_attr = f' id="{esc(sid)}"' if sid else ""
    return f"""    <section class="section{" section--soft" if soft else ""}{(" " + esc(cls)) if cls else ""}"{id_attr}>
      <div class="container">
        {head}
        {inner}
      </div>
    </section>"""


@html
def feat_grid(items, cols=3):
    cards = "".join(
        f'<article class="feat" data-reveal><span class="feat__icon">{ic(icon)}</span><h3>{esc(t)}</h3><p>{esc(text)}</p></article>'
        for icon, t, text in items
    )
    return f'<div class="feat-grid feat-grid--{cols}">{cards}</div>'


@html
def steps(items, cols=3):
    lis = "".join(
        f'<li class="step" data-reveal><span class="step__n">{i}</span><p>{esc(text)}</p></li>'
        for i, text in enumerate(items, 1)
    )
    return f'<ol class="steps steps--{cols}">{lis}</ol>'


@html
def kpis(items):
    """items: (prefijo, numero | None, sufijo, etiqueta). Si numero es int se anima."""
    out = []
    for prefix, num, suffix, label in items:
        if isinstance(num, int):
            value = f'{esc(prefix)}<span data-count="{num}">{num:,}</span>{esc(suffix)}'
        else:
            value = esc(prefix + (num or "") + suffix)
        out.append(f'<div class="kpi" data-reveal><span class="kpi__num">{value}</span><span class="kpi__label">{esc(label)}</span></div>')
    return f'<div class="kpis kpis--{len(out)}">{"".join(out)}</div>'


@html
def split(media, copy, reverse=False):
    return f'<div class="split{" split--reverse" if reverse else ""}"><div class="split__media" data-reveal>{media}</div><div class="split__copy">{copy}</div></div>'


@html
def img(root, src, alt, w=None, h=None, cls=""):
    size = f' width="{esc(w)}" height="{esc(h)}"' if w and h else ""
    c = f' class="{esc(cls)}"' if cls else ""
    return f'<img{c} src="{root}assets/{esc(src)}" alt="{esc(alt, quote=True)}"{size} loading="lazy" />'


@html
def bullet_list(items):
    """items: texto, o (negrita, texto) para destacar el arranque: ("Procesamiento rápido.", "Evalúa miles...")."""
    def item(i):
        if isinstance(i, tuple):
            return f"<strong>{esc(i[0])}</strong> {esc(i[1])}"
        return esc(i)
    return '<ul class="ticks">' + "".join(f"<li>{ic('check-circle')}<span>{item(i)}</span></li>" for i in items) + "</ul>"


@html
def tabs(tid, items):
    """items: (etiqueta, [(titulo, texto), ...])"""
    btns, panels = [], []
    for i, (label, entries) in enumerate(items):
        sel = "true" if i == 0 else "false"
        btns.append(f'<button class="tabs__btn" role="tab" id="{esc(tid)}-t{i}" aria-selected="{sel}" aria-controls="{esc(tid)}-p{i}" tabindex="{0 if i == 0 else -1}">{esc(label)}</button>')
        body = "".join(f"<div class=\"tabs__item\"><h3>{esc(t)}</h3><p>{esc(x)}</p></div>" for t, x in entries)
        hidden = "" if i == 0 else " hidden"
        panels.append(f'<div class="tabs__panel" role="tabpanel" id="{esc(tid)}-p{i}" aria-labelledby="{esc(tid)}-t{i}"{hidden}>{body}</div>')
    return f'<div class="tabs" data-tabs><div class="tabs__list" role="tablist" aria-orientation="vertical">{"".join(btns)}</div><div class="tabs__panels">{"".join(panels)}</div></div>'


@html
def faq(prefix, items):
    out = []
    for i, (q, a) in enumerate(items):
        opened = i == 0
        out.append(f"""<div class="acc__item{" is-open" if opened else ""}">
          <button class="acc__btn" type="button" aria-expanded="{str(opened).lower()}" aria-controls="{esc(prefix)}-{i}"><span class="acc__title acc__title--sm">{esc(q)}</span><span class="acc__icon" aria-hidden="true"></span></button>
          <div class="acc__panel" id="{esc(prefix)}-{i}"{"" if opened else " inert"}><div><p>{esc(a)}</p></div></div>
        </div>""")
    return f'<div class="acc acc--faq">{"".join(out)}</div>'


@html
def yt(video_id, title):
    return (f'<div class="yt" data-yt="{esc(video_id)}" data-title="{esc(title, quote=True)}">'
            f'<button class="yt__btn" type="button" aria-label="Reproducir video: {esc(title, quote=True)}">'
            f'<img src="https://i.ytimg.com/vi/{esc(video_id)}/hqdefault.jpg" alt="" loading="lazy" />'
            f'<span class="yt__play"><i class="ph-fill ph-play" aria-hidden="true"></i></span></button></div>')


@html
def video(root, src, poster, label):
    return (f'<video class="media-video" src="{root}assets/video/{esc(src)}" poster="{root}assets/{esc(poster)}" muted loop playsinline preload="none" '
            f'data-autoplay aria-label="{esc(label, quote=True)}"></video>')


@html
def contact_form(context="", root="", reveal=False):
    """Formulario de contacto. `root`: prefijo hacia la raíz (para el enlace a la política). `reveal`: anima la entrada."""
    ctx = f' data-context="{esc(context)}"' if context else ""
    return f"""<div class="form-card"{" data-reveal" if reveal else ""}>
          <form class="form js-contact-form" novalidate{ctx} data-email="{esc(CONTACT["email"])}">
            <div class="field"><label for="f-nombre">Nombre</label><input id="f-nombre" name="firstname" type="text" autocomplete="given-name" required /></div>
            <div class="field"><label for="f-apellido">Apellido</label><input id="f-apellido" name="lastname" type="text" autocomplete="family-name" required /></div>
            <div class="field"><label for="f-empresa">Empresa</label><input id="f-empresa" name="company" type="text" autocomplete="organization" required /></div>
            <div class="field"><label for="f-email">Email de empresa</label><input id="f-email" name="email" type="email" autocomplete="email" required /></div>
            <div class="field field--full"><label for="f-movil">Número de móvil <span class="opt">(opcional)</span></label><input id="f-movil" name="mobilephone" type="tel" autocomplete="tel" /></div>
            <div class="field field--full"><label for="f-mensaje">Mensaje</label><textarea id="f-mensaje" name="message" rows="4" required></textarea></div>
            <div class="field field--full field--trap" aria-hidden="true"><label for="f-web">No llenar este campo</label><input id="f-web" name="website" type="text" tabindex="-1" autocomplete="off" /></div>
            <label class="check field--full"><input type="checkbox" name="consent" required /><span>Acepto la <a href="__ROOT__{PRIVACY_URL}" target="_blank" rel="noopener">política de privacidad</a>.</span></label>
            <button class="btn btn--magnetic field--full" type="submit"><span class="btn__label">Enviar mensaje</span> <i class="ph-bold ph-paper-plane-tilt" aria-hidden="true"></i></button>
            <p class="form__status field--full" role="status" aria-live="polite"></p>
          </form>
        </div>""".replace("__ROOT__", root)


@html
def cta_band(root, title, text, context, extra=""):
    """Bloque oscuro de cierre con el formulario de contacto."""
    form = contact_form(context, root)
    return f"""    <section class="section contact on-dark" id="contacto">
      <span class="deco deco--c" aria-hidden="true"></span>
      <div class="container contact__grid">
        <div class="contact__info">
          <span class="eyebrow" data-reveal>Contáctanos</span>
          <h2 class="h2" data-split>{esc(title)}</h2>
          <p class="lead" data-reveal>{esc(text)}</p>
          {extra}
        </div>
        <div data-reveal>{form}</div>
      </div>
    </section>"""


@html
def info_list(items):
    """items: (icono, rotulo, html_valor)"""
    lis = "".join(f'<li>{ic(i)}<div><strong>{esc(label)}</strong>{value}</div></li>' for i, label, value in items)
    return f'<ul class="info-list" data-reveal>{lis}</ul>'


@html
def contact_info_list(contact=CONTACT, with_address=True):
    """Lista de contacto (teléfono, correo y, opcional, dirección) a partir de un dict de data.py."""
    items = [
        ("phone", contact["name"], f'<a href="tel:{esc(contact["phone_href"])}">{esc(contact["phone"])}</a>'),
        ("envelope-simple", "Email", f'<a href="mailto:{esc(contact["email"])}">{esc(contact["email"])}</a>'),
    ]
    if with_address:
        lines = "<br />".join(esc(line) for line in contact["address_lines"])
        items.append(("map-pin", "Ubicación",
                      f'<a href="https://maps.google.com/?q={esc(contact["map_q"])}" target="_blank" rel="noopener">{lines}</a>'))
    return info_list(items)


@html
def contact_map():
    return f"""<div class="map" data-reveal>
            <iframe title="Ubicación de Wimprove en Monterrey" loading="lazy" referrerpolicy="no-referrer-when-downgrade"
              src="https://maps.google.com/maps?q={esc(CONTACT["map_q"])}&z=15&output=embed"></iframe>
          </div>"""


@html
def product_card(root, p):
    return (f'<a class="card card--thumb spot" data-reveal href="{root}catalogo/productos/{p["slug"]}/">'
            f'<div class="card__thumb"><img src="{root}assets/{p["img"]}" alt="" loading="lazy" width="400" height="278" /></div>'
            f'<div class="card__body"><span class="tag tag--soft">{esc(p["tag"])}</span><h3 class="card__title">{esc(p["name"])}</h3>'
            f'<p class="card__desc">{esc(p["short"])}</p></div>'
            f'<span class="card__go" aria-hidden="true"><i class="ph-bold ph-arrow-up-right"></i></span></a>')


@html
def solution_card(root, s):
    return (f'<a class="card card--thumb spot" data-reveal href="{root}catalogo/soluciones/{s["slug"]}/">'
            f'<div class="card__thumb"><img src="{root}assets/{s["img"]}" alt="" loading="lazy" width="1195" height="800" /></div>'
            f'<div class="card__body"><h3 class="card__title">{esc(s["name"])}</h3>'
            f'<p class="card__desc">{esc(s["short"])}</p></div>'
            f'<span class="card__go" aria-hidden="true"><i class="ph-bold ph-arrow-up-right"></i></span></a>')


@html
def related(root, kind, current_slug, slugs):
    items = PRODUCTS if kind == "productos" else SOLUTIONS
    chosen = [i for i in items if i["slug"] in slugs and i["slug"] != current_slug]
    card = product_card if kind == "productos" else solution_card
    return f'<div class="card-grid card-grid--{len(chosen)}">{"".join(card(root, i) for i in chosen)}</div>'
