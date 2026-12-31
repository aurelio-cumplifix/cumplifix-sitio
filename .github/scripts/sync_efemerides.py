"""Efemérides del Cumplimiento: páginas públicas generadas desde el portal.

Lee https://app.cumplifix.com/publico/efemerides.json (solo ediciones que el equipo marcó como
publicadas) y escribe:
  efemerides/index.html                 portada con la edición más reciente y el archivo
  efemerides/AAAA-MM-DD/index.html      una página por edición
  assets/img/efemerides/AAAA-MM-DD.jpg  imagen del día (JPEG ligero, también es la vista previa al compartir)
  sitemap.xml                           bloque entre <!-- efemerides --> y <!-- /efemerides -->

Si el portal no responde, no toca nada. Uso: python .github/scripts/sync_efemerides.py
"""
import html
import io
import json
import os
import re
import sys
import urllib.parse
import urllib.request

import navegacion  # menú y pie de todo el sitio: una sola fuente

ORIGEN = os.environ.get("EFEMERIDES_ORIGEN", "https://app.cumplifix.com")
RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SITIO = "https://cumplifix.com"
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre",
         "noviembre", "diciembre"]
DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
FECHA_RE = re.compile(r"^\d{4}-\d{2}-\d{2}(-noche)?$")  # la edición de la noche: "2026-10-19-noche"
SECCIONES = [("radar", "Radar del cumplimiento", "Sistema financiero y regulación"),
             ("finanzas", "Finanzas personales", "Educación financiera"),
             ("dof", "Diario Oficial", "Publicaciones del día"),
             ("opinion", "Opinión y perspectivas", "")]
INDICADORES = [("dolar", "Dólar", "$"), ("udis", "UDIS", ""), ("tiie28", "TIIE 28 días", ""),
               ("tiie91", "TIIE 91 días", ""), ("tiie182", "TIIE 182 días", ""), ("fondeo", "TIIE de fondeo", "")]
FORMULARIO = "https://docs.google.com/forms/d/e/1FAIpQLScCgcjU_SuPwckUzqtYeDw71TXQvBY4b-7y8-2gVvBJ-ZXTwQ/viewform"
# «¿Cómo conociste a la Red?» (entry.552876612) llega marcado, para medir cuántos se suman desde aquí
SUMATE = FORMULARIO + "?usp=pp_url&entry.552876612=" + urllib.parse.quote("Efemérides del Cumplimiento")
LINKEDIN = "https://www.linkedin.com/newsletters/efem%C3%A9rides-del-cumplimiento-7399972818269982720/"
WHATSAPP = "https://wa.me/525571462367?text=" + urllib.parse.quote("Hola, quiero recibir las Efemérides del Cumplimiento.")
# Liga del canal de WhatsApp (https://whatsapp.com/channel/…); vacía, el botón del canal no aparece
CANAL_WHATSAPP = os.environ.get("EFEMERIDES_CANAL_WA", "")
VERSION_CSS = "20261231a"
VERSION_JS = "20261230a"
# Sectores de la agenda regulatoria. El tercer dato es la opción de «Tipo de Institución» del formulario de la
# Red (entry.1454990650), que llega marcada; SOFIPO y SOCAP son opciones distintas, así que ahí no se marca nada
SECTORES = [("banca", "Banca", "Banco"), ("sofom_enr", "SOFOM E.N.R.", "SOFOM ENR"), ("sofom_er", "SOFOM E.R.", "SOFOM ER"),
            ("seguros", "Seguros", "Aseguradora"), ("eacp", "SOFIPO / SOCAP", ""), ("uniones", "Uniones de Crédito", "Unión de Crédito"),
            ("ifpe", "IFPE", "IFPE"), ("ifc", "IFC", "IFC"), ("bolsa", "Casas de Bolsa", "Casa de Bolsa")]
IDS_SECTOR = {s[0] for s in SECTORES}
DIAS_POR_SECTOR = 14  # al elegir sector se suman sus notas de las ediciones de las últimas dos semanas

# Guías propias que salen en la portada y en cada edición: (id para el conteo de clics, nombre, dirección, para qué
# sirve, etiqueta, último día en que se muestra). La que tiene fecha límite deja de salir sola al pasar ese día.
GUIAS = [
    ("mae", "Guía del MAE de Banxico", "/recursos/mae-banxico/",
     "Alta paso a paso, a quién nombrar y las fechas de la Circular 16/2026.", "Fecha límite, según nuestro cómputo: 13 de abril de 2027", "2027-04-13"),
    ("inhabiles", "Días inhábiles de la CONDUSEF 2027", "/recursos/dias-inhabiles-condusef/",
     "Calendario por mes y consulta por fecha para contar tus plazos.", "", "2027-12-31"),
    ("autodiagnostico", "Autodiagnóstico de cumplimiento", "/autodiagnostico/",
     "Predictamen orientativo por área, con fundamento y plan de 30 días.", "", ""),
    ("multas", "Guía de multas de la CONDUSEF", "/recursos/multas-condusef/",
     "Rangos en UMA por conducta y calculadora en pesos.", "", ""),
    ("pui", "Guía de la PUI", "https://pui.cumplifix.com/?utm_source=cumplifix.com&utm_medium=efemerides",
     "Simulador de un reporte de búsqueda y checklist de 28 puntos.", "", ""),
]

e = lambda t: html.escape(str(t or ""), quote=True)  # noqa: E731


def liga(u):
    u = str(u or "").strip()
    p = urllib.parse.urlsplit(u)
    return u if p.scheme in ("http", "https") and p.netloc else ""


def bajar(url, limite=6_000_000):
    req = urllib.request.Request(url, headers={"User-Agent": "cumplifix-sitio/efemerides"})
    with urllib.request.urlopen(req, timeout=60) as r:
        datos = r.read(limite + 1)
    if len(datos) > limite:
        raise RuntimeError("respuesta demasiado grande")
    return datos


def fecha_larga(f, con_dia=False):
    """f es la clave de la edición: "2026-10-19" (mañana) o "2026-10-19-noche"."""
    import datetime
    d = datetime.date.fromisoformat(f[:10])
    texto = f"{d.day} de {MESES[d.month - 1]} de {d.year}"
    texto = (DIAS[d.weekday()].capitalize() + " " + texto) if con_dia else texto
    return texto + (" · edición de la noche" if f.endswith("-noche") else "")


def cuando_evento(f, fecha_texto):
    """"Hoy", "Mañana", "Este jueves" o "Jueves 22 de octubre" según la fecha del evento y la de la edición."""
    import datetime
    hoy = datetime.date.fromisoformat(f[:10])
    m = re.search(r"(\d{1,2})\s+de\s+([a-záéíóúñ]+)(?:\s+(?:de|del)\s+(\d{4}))?", (fecha_texto or "").lower())
    if not m or m.group(2) not in MESES:
        return "Hoy"
    try:
        d = datetime.date(int(m.group(3) or hoy.year), MESES.index(m.group(2)) + 1, int(m.group(1)))
    except ValueError:
        return "Hoy"
    if not m.group(3) and d < hoy - datetime.timedelta(days=180):
        d = d.replace(year=d.year + 1)
    dias = (d - hoy).days
    if dias == 0:
        return "Hoy"
    if dias == 1:
        return "Mañana"
    if 1 < dias < 7:
        return "Este " + DIAS[d.weekday()]
    return f"{DIAS[d.weekday()].capitalize()} {d.day} de {MESES[d.month - 1]}"


def escribir(ruta, contenido):
    ruta = os.path.join(RAIZ, ruta)
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    if os.path.exists(ruta):
        with open(ruta, encoding="utf-8") as f:
            if f.read() == contenido:
                return False
    with open(ruta, "w", encoding="utf-8") as f:
        f.write(contenido)
    return True


# ---------------------------------------------------------------- plantilla común

def cierre_red():
    return f"""    <section class="contact sp-cta" aria-labelledby="ef-cta">
      <div class="sp-wrap sp-narrow">
        <h2 id="ef-cta" class="contact-title">Recibe las Efemérides cada mañana</h2>
        <p class="contact-sub">Únete gratis a la Red CUMPLIFIX: lo más importante del sistema financiero, los vencimientos ante la CONDUSEF y la lectura de nuestro equipo, en tu WhatsApp o tu correo.</p>
        <div class="sp-ctas">
          <a class="btn btn-light" href="{e(SUMATE)}" target="_blank" rel="noopener">Únete a la Red CUMPLIFIX</a>
          <a class="btn btn-ghost-dark" href="{e(CANAL_WHATSAPP or WHATSAPP)}" target="_blank" rel="noopener">{"Sigue el canal de WhatsApp" if CANAL_WHATSAPP else "Escríbenos por WhatsApp"}</a>
          <a class="btn btn-ghost-dark" href="{e(LINKEDIN)}" target="_blank" rel="noopener">Suscríbete en LinkedIn</a>
        </div>
      </div>
    </section>"""


def pagina(titulo, descripcion, canonica, og_imagen, cuerpo, ld_json, clase="", fin=""):
    return f"""<!doctype html>
<html lang="es-MX">
<head>
  <meta charset="utf-8">
  <meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self' https://static.cloudflareinsights.com/beacon.min.js; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self' https://cloudflareinsights.com {navegacion.CLICS}; manifest-src 'self'; base-uri 'none'; form-action 'none'; object-src 'none'; upgrade-insecure-requests">
  <meta name="referrer" content="strict-origin-when-cross-origin">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(titulo)}</title>
  <meta name="description" content="{e(descripcion)}">
  <meta property="og:site_name" content="CUMPLIFIX, S.C.">
  <meta property="og:title" content="{e(titulo)}">
  <meta property="og:description" content="{e(descripcion)}">
  <meta property="og:type" content="article">
  <meta property="og:url" content="{e(canonica)}">
  <meta property="og:image" content="{e(og_imagen)}">
  <meta property="og:locale" content="es_MX">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="theme-color" content="#FBFBFD" media="(prefers-color-scheme: light)">
  <meta name="theme-color" content="#060A18" media="(prefers-color-scheme: dark)">
  <meta name="color-scheme" content="light dark">
  <link rel="canonical" href="{e(canonica)}">
  <link rel="icon" type="image/png" href="/assets/img/logo-128.png">
  <link rel="apple-touch-icon" href="/assets/img/logo-128.png">
  <script type="application/ld+json">{json.dumps(ld_json, ensure_ascii=False).replace("</", "<\\/")}</script>
  <script src="/assets/js/boot.js?v=20261231a"></script>
  <script src="/assets/js/legal.js?v=20261008c" defer></script>
  <link rel="preload" href="/assets/fonts/raleway-var.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="/assets/fonts/inter-var.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="/assets/css/main.css?v=20261016c">
  <link rel="stylesheet" href="/assets/css/efemerides.css?v={VERSION_CSS}">
  <script src="/assets/js/efemerides.js?v={VERSION_JS}" defer></script>
{navegacion.cabeza()}</head>
<body class="svc-page ef-page{clase}">
  <a class="skip" href="#contenido">Saltar al contenido</a>
  <header class="nav is-scrolled">
    <div class="nav-inner">
      <a class="brand" href="/" aria-label="CUMPLIFIX, S.C., inicio"><img src="/assets/img/logo-128.png" alt="" width="32" height="32"><span>CUMPLIFIX, S.C.</span></a>
      <button class="menu-btn" type="button" aria-expanded="false" aria-controls="nav-links" aria-label="Abrir menú" data-menu><span></span></button>
      {navegacion.menu("/efemerides/")}
      <button class="theme-btn" type="button" data-theme-toggle aria-label="Cambiar a modo oscuro"><span aria-hidden="true"></span></button>
      <a class="btn btn-sm" href="/#contacto">Agenda 20 min</a>
    </div>
  </header>

  <main id="contenido">
{cuerpo}
  </main>

  <footer class="foot">
    <div class="foot-inner">
      <div class="foot-brand">
        <img src="/assets/img/logo-128.png" alt="" width="40" height="40">
        <div><b>CUMPLIFIX, S.C.</b><span>Cumple tus metas, nosotros tu cumplimiento</span></div>
      </div>
      {navegacion.pie()}
      <p class="foot-legal">© 2026 CUMPLIFIX, S.C. · Firma de consultoría en cumplimiento normativo. No desarrolla software ni presta servicios de tecnología. CUMPLIFIX, S.C. no forma parte ni actúa en nombre de la CONDUSEF, la CNBV, el Banco de México ni otra autoridad.</p>
    </div>
  </footer>{fin}
</body>
</html>
"""


def organizacion():
    return {"@type": "Organization", "@id": f"{SITIO}/#organizacion", "name": "CUMPLIFIX, S.C.",
            "logo": {"@type": "ImageObject", "url": f"{SITIO}/assets/img/logo-1000.png"}}


# ---------------------------------------------------------------- compartir y la Red

ICONOS = {
    "wa": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.8-1.4.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.4.8 3.2.6.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2-.1-.1-.2-.2-.5-.3Z"/></svg>',
    "in": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5ZM3 9.5h4V21H3V9.5Zm6.5 0h3.8v1.6h.1c.5-1 1.8-2 3.8-2 4 0 4.8 2.6 4.8 6V21h-4v-5.2c0-1.2 0-2.8-1.7-2.8s-2 1.3-2 2.7V21h-4V9.5Z"/></svg>',
    "liga": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/></svg>',
    "compartir": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" d="M12 3v12M7 8l5-5 5 5M5 13v6a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-6"/></svg>',
    "bajar": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" d="M12 3v12M7 10l5 5 5-5M5 21h14"/></svg>',
}


def wa_liga(texto):
    return "https://wa.me/?text=" + urllib.parse.quote(texto)


def compartir(url, texto, clase="", imagen=""):
    """WhatsApp, LinkedIn y copiar liga; en el celular, el menú de compartir del teléfono (efemerides.js)."""
    li = "https://www.linkedin.com/sharing/share-offsite/?url=" + urllib.parse.quote(url)
    bajar_img = (f'<a class="ef-sh" href="{e(imagen)}" download>{ICONOS["bajar"]}<span>Descargar imagen</span></a>'
                 if imagen else "")
    return f"""<div class="ef-compartir {clase}" role="group" aria-label="Compartir">
          <a class="ef-sh ef-sh-wa" href="{e(wa_liga(texto + chr(10) + url))}" target="_blank" rel="noopener">{ICONOS["wa"]}<span>WhatsApp</span></a>
          <a class="ef-sh" href="{e(li)}" target="_blank" rel="noopener">{ICONOS["in"]}<span>LinkedIn</span></a>
          <button class="ef-sh" type="button" data-copiar="{e(url)}">{ICONOS["liga"]}<span>Copiar liga</span></button>
          <button class="ef-sh" type="button" data-compartir="{e(url)}" data-titulo="{e(texto)}" hidden>{ICONOS["compartir"]}<span>Compartir</span></button>
          {bajar_img}
        </div>"""


def banda_red(titulo="¿Te compartieron las Efemérides?"):
    canal = (f'<a class="btn btn-ghost" href="{e(CANAL_WHATSAPP)}" target="_blank" rel="noopener">Sigue el canal de WhatsApp</a>'
             if CANAL_WHATSAPP else "")
    return f"""    <section class="sp-sec ef-sec ef-red" aria-labelledby="ef-red">
      <div class="sp-wrap ef-red-grid">
        <div>
          <p class="ef-kicker">Red CUMPLIFIX · Gratis</p>
          <h2 id="ef-red" class="sp-h2">{e(titulo)}</h2>
          <p class="sp-lead">Súmate a la red de oficiales y encargados de cumplimiento que cada día leen lo que pasa en el sistema financiero mexicano antes que nadie.</p>
          <div class="sp-ctas">
            <a class="btn" href="{e(SUMATE)}" target="_blank" rel="noopener">Únete a la Red CUMPLIFIX</a>
            {canal}
            <a class="btn btn-ghost" href="{e(LINKEDIN)}" target="_blank" rel="noopener">Suscríbete en LinkedIn</a>
          </div>
        </div>
        <ul class="ef-beneficios">
          <li><b>Las Efemérides, cada mañana</b><span>Noticias del sector, vencimientos ante la CONDUSEF e indicadores, en tu WhatsApp o tu correo.</span></li>
          <li><b>Alertas regulatorias</b><span>Suplantaciones de identidad, cambios a disposiciones y lo que la autoridad acaba de publicar.</span></li>
          <li><b>Jueves CUMPLIFIX</b><span>Sesiones para oficiales y encargados de cumplimiento con nuestro equipo.</span></li>
          <li><b>Herramientas</b><span>Tu calendario de vencimientos en <a href="https://agenda.cumplifix.com/">agenda.cumplifix.com</a>.</span></li>
        </ul>
      </div>
    </section>"""


def guias_html():
    import datetime
    hoy = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=6)).date().isoformat()  # Ciudad de México
    filas = "".join(
        f'<li data-origen="guia-{i}"><h3><a href="{e(u)}" data-clic="guia">{e(n)}</a></h3><p>{e(d)}</p>'
        f'{f"<p class=\'ef-limite\'>{e(aviso)}</p>" if aviso else ""}</li>'
        for i, n, u, d, aviso, hasta in GUIAS if not hasta or hoy <= hasta)
    return f"""    <section class="ef-guias" id="guias" aria-labelledby="ef-t-guias">
      <div>
        <h2 id="ef-t-guias">Guías para cumplir a tiempo</h2>
        <p>Gratis, con su fundamento y sin dejar tus datos.</p>
      </div>
      <ul class="ef-lista">{filas}</ul>
    </section>"""


# ---------------------------------------------------------------- piezas de una edición

def nota_html(n, i=0, pagina_url=""):
    url = liga(n.get("url"))
    titulo = f'<a href="{e(url)}" target="_blank" rel="noopener nofollow">{e(n.get("titulo"))}</a>' if url else e(n.get("titulo"))
    lectura = f'<p class="ef-lectura"><b>Lectura CUMPLIFIX, S.C.:</b> {e(n["lectura"])}</p>' if n.get("lectura") else ""
    etiqueta = f'<span class="ef-tag">{e(n.get("etiqueta"))}</span>' if n.get("etiqueta") else ""
    # Se comparte la nota con la liga de la edición: quien la recibe llega a las Efemérides
    wa = (f'<a class="ef-nota-wa" href="{e(wa_liga(n.get("titulo", "") + chr(10) + "Vía Efemérides del Cumplimiento: " + pagina_url + "#nota-" + str(i)))}"'
          f' target="_blank" rel="noopener" aria-label="Compartir esta nota por WhatsApp">{ICONOS["wa"]}</a>') if pagina_url else ""
    return f"""<li class="ef-nota" id="nota-{i}">
            <div class="ef-meta">{etiqueta}<span>{e(n.get("medio"))}</span>{wa}</div>
            <h3>{titulo}</h3>{lectura}
          </li>"""


def medidas(f):
    """Ancho y alto reales de la imagen publicada (la cuadrada mide 1080 × 1080)."""
    try:
        from PIL import Image
        with Image.open(os.path.join(RAIZ, f"assets/img/efemerides/{f}.jpg")) as im:
            return im.size
    except Exception:
        return (1080, 1350)


def fila_agenda(i):
    detalle = f"<span>{e(i.get('detalle'))}</span>" if i.get("detalle") else ""
    return f'<li><span class="ef-cuando">{e(i.get("cuando"))}</span><b>{e(i.get("titulo"))}</b>{detalle}</li>'


def nombre_indicador(k, nombre, ind):
    """El dólar de Banxico es el FIX; lleva su fecha si es de otro día que los demás indicadores."""
    if k != "dolar" or ind.get("fuente") != "Banxico":
        return nombre
    return "Dólar FIX" + (f" ({str(ind['fecha_dolar'])[:5]})" if ind.get("fecha_dolar") else "")


def fuente_indicadores(ind):
    if ind.get("fuente") == "Banxico":
        return '<a href="https://www.banxico.org.mx/">Banco de México</a>'
    return '<a href="https://dof.gob.mx/">Diario Oficial de la Federación</a>'


def edicion_html(ed, anterior, siguiente):
    f = ed["fecha"]
    partes = []
    img = f"/assets/img/efemerides/{f}.jpg" if os.path.exists(os.path.join(RAIZ, f"assets/img/efemerides/{f}.jpg")) else ""
    dia = next((n for n in ed.get("notas", []) if n.get("nota_del_dia")), None)

    partes.append(f"""    <section class="sp-hero ef-hero" aria-labelledby="ef-title">
      <div class="sp-wrap ef-hero-grid">
        <div>
          <nav class="sp-crumbs" aria-label="Ruta de navegación"><a href="/">Inicio</a> <span aria-hidden="true">/</span> <a href="/efemerides/">Efemérides</a> <span aria-hidden="true">/</span> <span aria-current="page">{e(fecha_larga(f))}</span></nav>
          <h1 id="ef-title" class="sp-title">Efemérides del Cumplimiento <span>{e(fecha_larga(f, True))}</span></h1>
          <p class="sp-sub">Lo más importante del sistema financiero mexicano, los vencimientos ante la CONDUSEF y la lectura del equipo de CUMPLIFIX, S.C.</p>
          {compartir(f"{SITIO}/efemerides/{f}/", f"Efemérides del Cumplimiento · {fecha_larga(f)}", "ef-compartir-hero", img)}
        </div>
        {f'<figure class="ef-imagen"><img src="{e(img)}" alt="Imagen de las Efemérides del Cumplimiento del {e(fecha_larga(f))}" width="{medidas(f)[0]}" height="{medidas(f)[1]}"></figure>' if img else ""}
      </div>
    </section>""")

    destacados = []
    if dia:
        destacados.append(f"""<article class="ef-card ef-dia"><h2>Nota del día</h2>
          <p class="ef-card-titulo"><a href="{e(liga(dia.get("url")))}" target="_blank" rel="noopener nofollow">{e(dia.get("titulo"))}</a></p>
          {f'<p class="ef-lectura"><b>Lectura CUMPLIFIX, S.C.:</b> {e(dia["lectura"])}</p>' if dia.get("lectura") else ""}
          <p class="ef-fuente">{e(dia.get("medio"))}</p></article>""")
    ev = ed.get("evento")
    if ev:
        destacados.append(f"""<article class="ef-card ef-evento"><h2>{e(cuando_evento(f, ev.get("fecha_texto")))} · {e(ev.get("organizador")) or "Evento"}</h2>
          <p class="ef-card-titulo">{e(ev.get("titulo"))}</p>{f'<p>{e(ev.get("bajada"))}</p>' if ev.get("bajada") else ""}
          <p class="ef-fuente">{e(ev.get("fecha_texto"))}{" · " + e(ev.get("hora")) if ev.get("hora") else ""}{" · " + e(ev.get("expositor")) if ev.get("expositor") else ""}</p>
          {f'<a class="btn btn-sm" href="{e(liga(ev.get("liga")))}" target="_blank" rel="noopener">Regístrate</a>' if liga(ev.get("liga")) else ""}</article>""")
    al = ed.get("alerta")
    if al:
        destacados.append(f"""<article class="ef-card ef-alerta"><h2>Alerta regulatoria{" · " + e(al.get("autoridad")) if al.get("autoridad") else ""}</h2>
          <p class="ef-card-titulo">{e(al.get("titulo"))}</p><p class="ef-texto">{e(al.get("texto"))}</p></article>""")
    if destacados:
        partes.append(f"""    <section class="sp-sec ef-sec" aria-label="Lo destacado">
      <div class="sp-wrap ef-destacados">{"".join(destacados)}</div>
    </section>""")

    ag = ed.get("agenda")
    if ag and (ag.get("items") or ag.get("inhabiles")):
        filas = "".join(fila_agenda(i) for i in ag.get("items", []) if i.get("titulo"))
        partes.append(f"""    <section class="sp-sec sp-alt ef-sec" aria-labelledby="ef-agenda">
      <div class="sp-wrap sp-narrow">
        <h2 id="ef-agenda" class="sp-h2">Agenda regulatoria</h2>
        <p class="sp-lead">Próximos vencimientos ante la CONDUSEF según la Disposición en Materia de Registros.</p>
        <ul class="ef-agenda">{filas}</ul>
        {f'<p class="sp-note">{e(ag.get("inhabiles"))}</p>' if ag.get("inhabiles") else ""}
        <p class="sp-note">Consulta tu calendario completo en <a href="https://agenda.cumplifix.com/">agenda.cumplifix.com</a>.</p>
      </div>
    </section>""")

    pagina_url = f"{SITIO}/efemerides/{f}/"
    resto = [(i, n) for i, n in enumerate(ed.get("notas", [])) if not n.get("nota_del_dia")]
    for clave, nombre, sub in SECCIONES:
        notas = [(i, n) for i, n in resto if n.get("seccion") == clave]
        if not notas:
            continue
        partes.append(f"""    <section class="sp-sec ef-sec" aria-labelledby="ef-{clave}">
      <div class="sp-wrap sp-narrow">
        <h2 id="ef-{clave}" class="sp-h2">{e(nombre)}</h2>{f'<p class="sp-lead">{e(sub)}</p>' if sub else ""}
        <ul class="ef-notas">
          {"".join(nota_html(n, i, pagina_url) for i, n in notas)}
        </ul>
      </div>
    </section>""")

    ind = ed.get("indicadores") or {}
    celdas = "".join(f'<div><dt>{e(nombre_indicador(k, nombre, ind))}</dt><dd>{e((pre if not str(ind[k]).startswith(pre) else "") + str(ind[k]))}</dd></div>'
                     for k, nombre, pre in INDICADORES if str(ind.get(k) or "").strip())
    if celdas:
        partes.append(f"""    <section class="sp-sec sp-alt ef-sec" aria-labelledby="ef-ind">
      <div class="sp-wrap sp-narrow">
        <h2 id="ef-ind" class="sp-h2">Indicadores financieros</h2>
        <dl class="ef-indicadores">{celdas}</dl>
        <p class="sp-note">Fuente: {fuente_indicadores(ind)}{", " + e(ind.get("fecha")) if ind.get("fecha") else ""}.</p>
      </div>
    </section>""")

    hi = ed.get("historia")
    if hi:
        import datetime
        d = datetime.date.fromisoformat(f[:10])
        cuando = f"{d.day} de {MESES[d.month - 1]}" + (f" de {e(hi.get('anio'))}" if hi.get("anio") else "")
        partes.append(f"""    <section class="sp-sec ef-sec" aria-labelledby="ef-hist">
      <div class="sp-wrap sp-narrow">
        <h2 id="ef-hist" class="sp-h2">Un día como hoy</h2>
        <p class="sp-lead"><b>{cuando}.</b> {e(hi.get("texto"))}</p>
        {f'<p class="sp-note"><a href="{e(liga(hi.get("fuente")))}" target="_blank" rel="noopener">Fuente</a></p>' if liga(hi.get("fuente")) else ""}
      </div>
    </section>""")

    partes.append(guias_html())
    partes.append(banda_red())
    nav = []
    if anterior:
        nav.append(f'<a href="/efemerides/{anterior}/">← {e(fecha_larga(anterior))}</a>')
    nav.append('<a href="/efemerides/">Todas las ediciones</a>')
    if siguiente:
        nav.append(f'<a href="/efemerides/{siguiente}/">{e(fecha_larga(siguiente))} →</a>')
    partes.append(f"""    <section class="sp-sec ef-sec ef-pie" aria-label="Otras ediciones">
      <div class="sp-wrap sp-narrow">
        <nav class="ef-nav">{"".join(nav)}</nav>
        <p class="sp-note">Los titulares enlazan a los medios que publicaron cada nota. La Lectura es la opinión del equipo de CUMPLIFIX, S.C., es información general y no constituye asesoría legal para un caso concreto.</p>
      </div>
    </section>""")

    partes.append(cierre_red())
    titulo = f"Efemérides del Cumplimiento · {fecha_larga(f)}"
    primeros = "; ".join(n.get("titulo", "") for n in ed.get("notas", [])[:3])
    descripcion = f"Lo más importante del sistema financiero el {fecha_larga(f)}: {primeros}"
    if len(descripcion) > 158:  # Google corta alrededor de ahí: mejor cortar en palabra completa
        descripcion = descripcion[:157].rsplit(" ", 1)[0].rstrip(" ,;:(") + "…"
    canonica = f"{SITIO}/efemerides/{f}/"
    og = f"{SITIO}{img}" if img else f"{SITIO}/assets/img/og-cumplifix.jpg"
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Article", "headline": titulo, "description": descripcion, "inLanguage": "es-MX",
         "datePublished": f[:10], "dateModified": f[:10], "author": organizacion(), "publisher": organizacion(),
         "mainEntityOfPage": canonica, "image": og},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Inicio", "item": f"{SITIO}/"},
            {"@type": "ListItem", "position": 2, "name": "Efemérides", "item": f"{SITIO}/efemerides/"},
            {"@type": "ListItem", "position": 3, "name": fecha_larga(f), "item": canonica}]}]}
    return pagina(titulo, descripcion, canonica, og, "\n".join(partes), ld)


def miniatura(f):
    return f"/assets/img/efemerides/{f}.jpg" if os.path.exists(os.path.join(RAIZ, f"assets/img/efemerides/{f}.jpg")) else ""


def notas_portada(ediciones):
    """Las notas de la edición más reciente y, detrás, las de las últimas dos semanas (solo se ven al elegir sector).
    La nota del día va primero; una misma liga no se repite."""
    import datetime
    limite = (datetime.date.fromisoformat(ediciones[0]["fecha"][:10]) - datetime.timedelta(days=DIAS_POR_SECTOR)).isoformat()
    salida, vistas = [], set()
    for ed in ediciones:
        if ed["fecha"][:10] < limite:
            break
        for n in sorted(ed.get("notas", []), key=lambda n: not n.get("nota_del_dia")):
            url = liga(n.get("url"))
            if url and n.get("titulo") and url not in vistas:
                vistas.add(url)
                salida.append((n, url, ed["fecha"], ed is ediciones[0]))
    return salida


def nota_portada(n, url, f, reciente):
    sect = " ".join(s for s in n.get("sectores") or [] if s in IDS_SECTOR)
    d = f"{int(f[8:10])} de {MESES[int(f[5:7]) - 1]}"
    lectura = f'<p class="ef-p-lectura"><b>Lectura CUMPLIFIX, S.C.:</b> {e(n["lectura"])}</p>' if n.get("lectura") else ""
    etiqueta = f'<b>{e(n.get("etiqueta"))}</b> ' if n.get("etiqueta") else ""
    return (f'<li data-s="{sect}"{" data-hoy" if reciente else " hidden"}><h3><a href="{e(url)}" target="_blank" rel="noopener nofollow">{e(n["titulo"])}</a></h3>'
            f'<p class="ef-dato">{etiqueta}{e(n.get("medio"))}{", " if n.get("medio") else ""}{d}</p>{lectura}</li>')


def dato_agenda(agenda):
    """Agenda del portal, revisada: solo campos conocidos, fechas válidas y sectores de la lista."""
    es_fecha = lambda v: isinstance(v, str) and re.match(r"^\d{4}-\d{2}-\d{2}$", v)  # noqa: E731
    if not isinstance(agenda, dict):
        return None
    obl = [{"r": str(o.get("sistema", ""))[:20], "o": str(o.get("obligacion", ""))[:160], "p": str(o.get("periodo", ""))[:80],
            "i": o["inicio"], "c": o["cierre"], "s": [s for s in o.get("sectores") or [] if s in IDS_SECTOR]}
           for o in agenda.get("obligaciones") or [] if es_fecha(o.get("inicio")) and es_fecha(o.get("cierre"))]
    return {"obligaciones": obl, "inhabiles": [f for f in agenda.get("inhabiles") or [] if es_fecha(f)]} if obl else None


def indice_html(ediciones, agenda=None):
    """Portada por sector: notas, vencimientos ante la CONDUSEF y alta a la Red. Sin ediciones publicadas, los
    vencimientos y la Red siguen funcionando. Sin JavaScript se ve la edición completa, sin filtrar."""
    ultima = ediciones[0] if ediciones else None
    f = ultima["fecha"] if ultima else ""
    img = miniatura(f) if ultima else ""
    agenda = dato_agenda(agenda)
    ind = (ultima or {}).get("indicadores") or {}
    celdas = "".join(f'<div><dt>{e(nombre_indicador(k, nombre, ind))}</dt><dd>{e((pre if not str(ind[k]).startswith(pre) else "") + str(ind[k]))}</dd></div>'
                     for k, nombre, pre in INDICADORES if str(ind.get(k) or "").strip())
    botones = "".join(f'<button type="button" data-sector="{i}" data-red="{e(red)}" aria-pressed="{"false" if i else "true"}">{e(nombre)}</button>'
                      for i, nombre, red in [("", "Todos", "")] + SECTORES)
    partes = [f"""    <section class="ef-cabecera" aria-labelledby="ef-title">
      <h1 id="ef-title">Efemérides del Cumplimiento</h1>
      <div class="ef-bajada">
        <p class="ef-entrada">Lo que pasa en el sistema financiero mexicano y lo que te vence ante la CONDUSEF, ordenado para tu sector.</p>
        {f'<p class="ef-fecha">{e(fecha_larga(f, True))}</p>' if ultima else ""}
      </div>
      {f'<dl class="ef-cifras">{celdas}</dl>' if celdas else ""}
    </section>
    <section class="ef-selector" aria-labelledby="ef-pregunta" data-selector hidden>
      <h2 id="ef-pregunta">¿En qué sector trabajas?</h2>
      <div class="ef-sectores" role="group" aria-labelledby="ef-pregunta">{botones}</div>
    </section>"""]
    if ultima:
        filas = "".join(nota_portada(*x) for x in notas_portada(ediciones))
        izquierda = f"""<section class="ef-notas-hoy" aria-labelledby="ef-t-notas">
        <h2 id="ef-t-notas" class="ef-rotulo" aria-live="polite">La edición de hoy</h2>
        <ul class="ef-lista ef-lista-1" id="ef-lista">{filas}</ul>
        <h2 class="ef-corte" id="ef-t-todos" hidden>Para todos los sectores</h2>
        <ul class="ef-lista" id="ef-generales"></ul>
        <div class="ef-acciones"><a class="btn btn-ghost" href="/efemerides/{f}/">Leer la edición completa</a>
        {compartir(f"{SITIO}/efemerides/{f}/", f"Efemérides del Cumplimiento · {fecha_larga(f)}")}</div>
        <p class="ef-letra">Cada título lleva al medio que publicó la nota. La Lectura es la opinión del equipo de CUMPLIFIX, S.C.; es información general y no constituye asesoría legal para un caso concreto.</p>
      </section>""".replace("La edición de hoy", "Edición del " + fecha_larga(f, True).lower(), 1)
    else:
        izquierda = f"""<section class="ef-notas-hoy" aria-labelledby="ef-t-notas">
        <h2 id="ef-t-notas" class="ef-corte ef-corte-1">Qué trae cada edición</h2>
        <ul class="ef-lista">
          <li><h3>Lo que importa del sistema financiero</h3><p>CONDUSEF, CNBV, Banco de México, UIF y tu sector. Sin nota roja ni política.</p></li>
          <li><h3>Tus vencimientos ante la CONDUSEF</h3><p>Lo que toca validar o presentar según la Disposición en Materia de Registros.</p></li>
          <li><h3>Dólar, UDIS y TIIE</h3><p>Los indicadores que tu área consulta a diario.</p></li>
          <li><h3>Lectura CUMPLIFIX, S.C.</h3><p>Qué significa la nota del día para tu institución, en opinión de nuestro equipo.</p></li>
        </ul>
        <div class="ef-acciones"><a class="btn btn-ghost" href="{e(LINKEDIN)}" target="_blank" rel="noopener">Lee las ediciones en LinkedIn</a></div>
      </section>"""
    derecha = f"""<aside class="ef-vence" id="vencimientos" aria-labelledby="ef-t-vence" data-vence>
        <h2 id="ef-t-vence">Tus fechas ante la CONDUSEF</h2>
        <p data-vence-resumen>Consulta qué te toca validar o presentar este mes, según tu sector.</p>
        <div class="ef-calendario" data-vence-mes aria-hidden="true"></div>
        <ol class="ef-fechas" data-vence-fechas></ol>
        <p class="ef-fundamento">Conforme a la Disposición en Materia de Registros ante la CONDUSEF (DOF 14-oct-2022). Confirma lo que aplica a tu institución.</p>
        <a href="https://agenda.cumplifix.com/?utm_source=cumplifix.com&amp;utm_medium=web&amp;utm_campaign=efemerides">Ver el año completo en la agenda</a>
      </aside>"""
    partes.append(f"""    <div class="ef-edicion" id="noticias">
      {izquierda}
      {derecha}
    </div>""")
    if agenda:
        partes.append('    <script type="application/json" id="ef-agenda-datos">'
                      + json.dumps(agenda, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c") + "</script>")
    partes.append(guias_html())
    partes.append(f"""    <section class="ef-suscribe" id="suscribete" aria-labelledby="ef-t-sus">
      <div>
        <h2 id="ef-t-sus">Recíbelas cada mañana, gratis.</h2>
        <p>Únete a la Red CUMPLIFIX, S.C., con más de 1,000 profesionales del cumplimiento financiero en México.</p>
        <div class="sp-ctas">
          <a class="btn btn-light" href="{e(SUMATE)}" target="_blank" rel="noopener" data-alta>Únete a la Red</a>
          <a class="btn btn-ghost-dark" href="{e(CANAL_WHATSAPP or LINKEDIN)}" target="_blank" rel="noopener">{"Sigue el canal de WhatsApp" if CANAL_WHATSAPP else "Suscríbete en LinkedIn"}</a>
        </div>
        <p class="ef-letra">El registro se abre en Google Forms y toma menos de 2 minutos. Tus datos se tratan conforme al <a href="/aviso-de-privacidad.html">Aviso de Privacidad</a> y puedes pedir tu baja cuando quieras en <a href="mailto:info@cumplifix.com?subject=Baja%20de%20las%20Efem%C3%A9rides">info@cumplifix.com</a>.</p>
      </div>
      <ul>
        <li><b>Efemérides del Cumplimiento</b>Lo más relevante del DOF, la CONDUSEF, la CNBV y el sector, en tu WhatsApp o tu correo.</li>
        <li><b>Alertas regulatorias</b>Suplantaciones de identidad, cambios a disposiciones y plazos.</li>
        <li><b>Jueves CUMPLIFIX, S.C.</b>Charlas para oficiales y encargados de cumplimiento con nuestro equipo.</li>
      </ul>
    </section>
    <section class="ef-como" aria-labelledby="ef-t-como">
      <h2 id="ef-t-como">Una persona del equipo elige cada nota</h2>
      <div>
        <p>Revisamos el Diario Oficial, los comunicados de la CONDUSEF y los principales medios financieros del país. Dejamos fuera la nota roja, la política y lo que no toca al sistema financiero.</p>
        <p>Cada título lleva a la publicación original, para que la leas completa en su fuente.</p>
      </div>
    </section>""")
    if len(ediciones) > 1:
        meses = {}
        for ed in ediciones[1:]:
            meses.setdefault(ed["fecha"][:7], []).append(ed)
        archivo = []
        for clave, lista in meses.items():
            a, m = clave.split("-")
            items = []
            for x in lista:
                mini = miniatura(x["fecha"])
                primera = (x.get("notas") or [{}])[0].get("titulo", "")
                items.append(f"""<li><a class="ef-ed" href="/efemerides/{x["fecha"]}/">
              {f'<img src="{e(mini)}" alt="" width="{medidas(x["fecha"])[0]}" height="{medidas(x["fecha"])[1]}" loading="lazy">' if mini else '<span class="ef-ed-sin" aria-hidden="true"></span>'}
              <b>{e(fecha_larga(x["fecha"], True))}</b><span>{e(primera)}</span></a></li>""")
            archivo.append(f'<h3 class="ef-mes">{MESES[int(m) - 1].capitalize()} {a}</h3><ul class="ef-archivo">{"".join(items)}</ul>')
        partes.append(f"""    <section class="sp-sec sp-alt ef-sec" aria-labelledby="ef-archivo">
      <div class="sp-wrap">
        <h2 id="ef-archivo" class="sp-h2">Ediciones anteriores</h2>
        {"".join(archivo)}
      </div>
    </section>""")
    movil = f"""
  <div class="ef-movil" data-movil>
    <a class="btn" href="{e(SUMATE)}" target="_blank" rel="noopener" data-alta>Recíbelas gratis</a>
    <a class="btn ef-movil-wa" href="{e(wa_liga("Efemérides del Cumplimiento, de CUMPLIFIX, S.C.: " + SITIO + "/efemerides/"))}" target="_blank" rel="noopener" data-wa-sector>Compartir</a>
  </div>"""
    canonica = f"{SITIO}/efemerides/"
    og = f"{SITIO}{img}" if img else f"{SITIO}/assets/img/og-cumplifix.jpg"
    descripcion = "Boletín diario de CUMPLIFIX, S.C.: noticias del sistema financiero mexicano, vencimientos ante la CONDUSEF, indicadores y la lectura de nuestro equipo."
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Efemérides del Cumplimiento",
          "description": descripcion, "url": canonica, "inLanguage": "es-MX", "publisher": organizacion()}
    return pagina("Efemérides del Cumplimiento · CUMPLIFIX, S.C.", descripcion, canonica, og, "\n".join(partes), ld, " ef-portada", movil)

# ---------------------------------------------------------------- imágenes y sitemap

def guardar_imagen(ed):
    """Descarga el PNG publicado y lo guarda como JPEG ligero (≈200 KB)."""
    if not ed.get("imagen"):
        return False
    destino = os.path.join(RAIZ, f"assets/img/efemerides/{ed['fecha']}.jpg")
    try:
        from PIL import Image
        png = bajar(urllib.parse.urljoin(ORIGEN, ed["imagen"]))
        if not png.startswith(b"\x89PNG\r\n\x1a\n"):
            return False
        im = Image.open(io.BytesIO(png)).convert("RGB")
        im.thumbnail((1080, 1350))
        salida = io.BytesIO()
        im.save(salida, "JPEG", quality=84, optimize=True, progressive=True)
        datos = salida.getvalue()
    except Exception as err:  # sin imagen la página se publica igual
        print(f"Imagen {ed['fecha']}: {err}", file=sys.stderr)
        return False
    if os.path.exists(destino) and open(destino, "rb").read() == datos:
        return False
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    with open(destino, "wb") as f:
        f.write(datos)
    return True


def actualizar_sitemap(ediciones):
    ruta = os.path.join(RAIZ, "sitemap.xml")
    with open(ruta, encoding="utf-8") as f:
        texto = f.read()
    portada = f"<lastmod>{ediciones[0]['fecha'][:10]}</lastmod>" if ediciones else ""
    bloque = "  <!-- efemerides -->\n" + f"  <url><loc>{SITIO}/efemerides/</loc>{portada}</url>\n" + "".join(
        f"  <url><loc>{SITIO}/efemerides/{ed['fecha']}/</loc><lastmod>{ed['fecha'][:10]}</lastmod></url>\n" for ed in ediciones
    ) + "  <!-- /efemerides -->\n"
    if "<!-- efemerides -->" in texto:
        texto = re.sub(r"  <!-- efemerides -->\n.*?  <!-- /efemerides -->\n", lambda _: bloque, texto, flags=re.S)
    else:
        texto = texto.replace("</urlset>", bloque + "</urlset>")
    return escribir("sitemap.xml", texto)


def ultima_json(ediciones):
    """Lo más importante de la edición más reciente: la portada de cumplifix.com lo muestra en «Lo último»."""
    if not ediciones:
        return json.dumps({"fecha": "", "notas": []})
    ed = ediciones[0]
    dia = ed.get("notaDia") or {}
    notas, vistas = [], set()
    for n in ([dia] if dia.get("titulo") else []) + list(ed.get("notas") or []):
        url, titulo = liga(n.get("url")), str(n.get("titulo") or "").strip()
        if not titulo or not url or url in vistas:
            continue
        vistas.add(url)
        notas.append({"titulo": titulo, "medio": str(n.get("medio") or ""), "url": url})
    # Un medio distinto a la vez (el DOF suele ocupar las primeras seis); la nota del día siempre va primero
    primera, resto, turnos = notas[:1], {}, []
    for n in notas[1:]:
        resto.setdefault(n["medio"], []).append(n)
    if primera and primera[0]["medio"] in resto:
        resto[primera[0]["medio"]] = resto.pop(primera[0]["medio"])  # su medio pasa al final de la fila
    while any(resto.values()):
        turnos += [lista.pop(0) for lista in resto.values() if lista]
    notas = primera + turnos
    return json.dumps({"fecha": ed["fecha"][:10], "pagina": f"/efemerides/{ed['fecha']}/", "notas": notas[:6]},
                      ensure_ascii=False, indent=1) + "\n"


def main():
    try:
        datos = json.loads(bajar(f"{ORIGEN}/publico/efemerides.json"))
    except Exception as err:
        print(f"No se pudo leer el portal ({err}); no se cambia nada.")
        return 0
    for x in datos.get("ediciones", []):  # desde oct-2026 hay edición de la mañana y de la noche
        x["fecha"] = str(x.get("clave") or x.get("fecha", ""))
    ediciones = sorted((x for x in datos.get("ediciones", []) if FECHA_RE.match(x["fecha"])),
                       key=lambda x: x["fecha"], reverse=True)
    cambios = 0  # sin ediciones publicadas, la portada presenta el boletín (antes la página daba 404)
    for ed in ediciones:
        cambios += guardar_imagen(ed)
    fechas = [x["fecha"] for x in ediciones]
    for i, ed in enumerate(ediciones):
        anterior = fechas[i + 1] if i + 1 < len(fechas) else None
        siguiente = fechas[i - 1] if i > 0 else None
        cambios += escribir(f"efemerides/{ed['fecha']}/index.html", edicion_html(ed, anterior, siguiente))
    cambios += escribir("efemerides/index.html", indice_html(ediciones, datos.get("agenda")))
    cambios += escribir("efemerides/ultima.json", ultima_json(ediciones))
    cambios += actualizar_sitemap(ediciones)
    # Ediciones que el equipo quitó del sitio: se borran sus páginas e imágenes
    carpeta = os.path.join(RAIZ, "efemerides")
    for nombre in os.listdir(carpeta):
        if FECHA_RE.match(nombre) and nombre not in fechas:
            import shutil
            shutil.rmtree(os.path.join(carpeta, nombre))
            img = os.path.join(RAIZ, f"assets/img/efemerides/{nombre}.jpg")
            if os.path.exists(img):
                os.remove(img)
            cambios += 1
    print(f"{len(ediciones)} ediciones publicadas; {cambios} archivos cambiados.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
