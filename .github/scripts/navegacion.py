#!/usr/bin/env python3
"""Menú, pie y mapa del sitio de CUMPLIFIX, S.C.: UNA sola fuente para todas las páginas.

Para agregar, quitar o renombrar una página: se cambia SERVICIOS, RECURSOS o FIRMA aquí y se corre
    python3 .github/scripts/navegacion.py
Eso reescribe el menú y el pie de todas las páginas y rehace /mapa-del-sitio/. Las páginas de Efemérides
las genera sync_efemerides.py, que usa estas mismas funciones.
"""
import json
import os
import re
from html import escape as e

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
V = "20261231a"  # versión de navegacion.css y navegacion.js
AGENDA = "https://agenda.cumplifix.com/?utm_source=cumplifix.com&utm_medium=menu"
PUI = "https://pui.cumplifix.com/?utm_source=cumplifix.com&utm_medium=menu"
CLICS = "https://app.cumplifix.com/publico/clic"
RED = "https://docs.google.com/forms/d/e/1FAIpQLScCgcjU_SuPwckUzqtYeDw71TXQvBY4b-7y8-2gVvBJ-ZXTwQ/viewform"
LINKEDIN = "https://www.linkedin.com/in/cumplifix-cumplimiento-financiero-373a3933b/"
FACEBOOK = "https://www.facebook.com/524631634059173"

# (nombre, dirección, descripción corta)
SERVICIOS = [
    ("Cumplir cada mes", [
        ("CUMPLIFIX, S.C. 360", "/servicios/cumplifix-360/", "Validación mensual, notificaciones y evidencia"),
        ("PLD/FT", "/servicios/pld-ft/", "Alertas, reportes, Manual y actividades vulnerables"),
        ("Trámites en el MAE de Banxico", "/#svc-mae", "Registro de representantes y requerimientos"),
    ]),
    ("Revisar antes que la autoridad", [
        ("Checkup CUMPLIFIX, S.C.", "/servicios/checkup/", "Tus obligaciones de los últimos cinco años"),
        ("Checkup CAT", "/servicios/checkup-cat/", "CAT de contrato y de publicidad"),
        ("SIMULAFIX", "/servicios/simulafix/", "Simulacro de una visita de supervisión"),
        ("EVALUAFIX", "/servicios/evaluafix/", "Contratos, carátulas, comisiones y publicidad"),
        ("Auditorías y Compliance Docs", "/#svc-docs", "Sitio web, políticas y manuales"),
    ]),
    ("Responder, formar e iniciar", [
        ("CumpliLex", "/#svc-cumplilex", "Requerimientos y procedimientos de sanción"),
        ("Master UNE", "/#svc-master-une", "Capacitación para tu Unidad Especializada"),
        ("CUMPLIFIX, S.C. Incuba", "/#svc-incuba", "Constituye y pon en marcha tu SOFOM"),
        ("Asesoría para la PUI", "/#pui", "Plataforma Única de Identidad"),
    ]),
]
RECURSOS = [
    ("Evalúate", [
        ("Autodiagnóstico", "/autodiagnostico/", "Predictamen orientativo de tu institución, gratis"),
        ("Guía de multas de la CONDUSEF", "/recursos/multas-condusef/", "Rangos en UMA y calculadora en pesos"),
    ]),
    ("Consulta", [
        ("Agenda regulatoria 2027", AGENDA, "Qué vence este mes y cuántos días quedan"),
        ("Días inhábiles CONDUSEF 2027", "/recursos/dias-inhabiles-condusef/", "Calendario oficial y cómo contar tus plazos"),
        ("Efemérides del Cumplimiento", "/efemerides/", "Lo más importante del día, por sector"),
        ("Guía del MAE de Banxico", "/recursos/mae-banxico/", "Alta paso a paso y fecha límite de abril"),
        ("Guía de la PUI", PUI, "Simulador, plazos y checklist"),
    ]),
    ("Participa", [
        ("Próximos eventos", "/#eventos", "Webinars sin costo con asociaciones del sector"),
        ("Red CUMPLIFIX, S.C.", RED, "Avisos y Efemérides en tu correo o WhatsApp"),
        ("Preguntas frecuentes", "/#preguntas", "Con su fundamento"),
    ]),
]
FIRMA = [
    ("Quiénes somos", "/#equipo", "La firma, su fundador y sus alianzas"),
    ("Cómo trabajamos", "/#como-trabajamos", "De la primera conversación al acompañamiento"),
    ("Academia CUMPLIFIX, S.C.", "/academia/", "Temporada 2 · 2027, talleres y EduFix"),
    ("Contacto", "/#contacto", "Agenda 20 minutos con nuestro equipo"),
    ("Aviso de Privacidad", "/aviso-de-privacidad.html", "Integral y simplificado"),
    ("Mapa del sitio", "/mapa-del-sitio/", "Todas las páginas en un solo lugar"),
]


def liga(url, inicio=False):
    """En la portada, las secciones se abren en la misma página."""
    return e(url[1:] if inicio and url.startswith("/#") else url, quote=True)


def externa(url):
    return ' target="_blank" rel="noopener"' if url == RED else (' rel="noopener"' if url.startswith("http") else "")


def _panel(grupos, inicio, actual):
    cols = []
    for titulo, paginas in grupos:
        filas = "".join(
            f'<li><a href="{liga(u, inicio)}"{externa(u)}{" aria-current=\"page\"" if u == actual else ""}>'
            f'<b>{e(n)}</b><span>{e(d)}</span></a></li>' for n, u, d in paginas)
        cols.append(f'<div class="nav-col"><p>{e(titulo)}</p><ul>{filas}</ul></div>')
    return f'<div class="nav-panel" data-lenis-prevent><div class="nav-panel-in">{"".join(cols)}</div></div>'


def menu(actual="", inicio=False, sangria="      "):
    def grupo(nombre, grupos, capitulo):
        dentro = actual and any(u == actual for _, ps in grupos for _, u, _ in ps)
        cap = f' data-chapter="{capitulo}"' if inicio else ""
        return (f'<details class="nav-g" name="menu"><summary{cap}{" class=\"is-active\"" if dentro else ""}>{e(nombre)}</summary>'
                f'{_panel(grupos, inicio, actual)}</details>')

    def suelta(nombre, url, capitulo=""):
        cap = f' data-chapter="{capitulo}"' if inicio and capitulo else ""
        act = ' class="is-active" aria-current="page"' if url == actual else ""
        return f'<a href="{liga(url, inicio)}"{cap}{act}>{e(nombre)}</a>'

    filas = [grupo("Servicios", SERVICIOS, "servicios"), grupo("Recursos gratis", RECURSOS, "recursos"),
             suelta("Efemérides", "/efemerides/"), suelta("Academia", "/academia/", "academia"),
             suelta("Nosotros", "/#equipo", "equipo")]
    cuerpo = "\n".join(f"{sangria}  {f}" for f in filas)
    return f'<nav class="nav-links" id="nav-links" aria-label="Principal">\n{cuerpo}\n{sangria}</nav>'


def pie(inicio=False, sangria="      "):
    def col(titulo, paginas):
        filas = "".join(f'<li><a href="{liga(u, inicio)}"{externa(u)}>{e(n)}</a></li>' for n, u, _ in paginas)
        return f'<div><p class="foot-t">{e(titulo)}</p><ul>{filas}</ul></div>'
    servicios = [p for _, ps in SERVICIOS for p in ps]
    recursos = [p for _, ps in RECURSOS for p in ps]
    contacto = ('<div><p class="foot-t">Contacto</p><ul>'
                '<li><a href="mailto:info@cumplifix.com">info@cumplifix.com</a></li>'
                '<li><a href="tel:+525571462367">55 7146 2367</a></li>'
                f'<li><a href="{LINKEDIN}" rel="noopener">LinkedIn</a></li>'
                f'<li><a href="{FACEBOOK}" rel="noopener">Facebook</a></li></ul></div>')
    cols = [col("Servicios", servicios), col("Recursos gratis", recursos), col("CUMPLIFIX, S.C.", FIRMA), contacto]
    cuerpo = "\n".join(f"{sangria}  {c}" for c in cols)
    return f'<nav class="foot-map" aria-label="Todo el sitio">\n{cuerpo}\n{sangria}</nav>'


def cabeza(sangria="  "):
    """Estilos y comportamiento del menú: van al final del <head> de cada página."""
    return (f'{sangria}<link rel="stylesheet" href="/assets/css/navegacion.css?v={V}">\n'
            f'{sangria}<script src="/assets/js/navegacion.js?v={V}" defer></script>\n'
            f'{sangria}<script src="/assets/js/clics.js?v={V}" defer></script>\n')


def aplicar(texto, actual="", inicio=False):
    """Pone el menú y el pie vigentes en el HTML de una página (se puede correr varias veces)."""
    texto = re.sub(r'<nav class="nav-links".*?\n\s*</nav>', lambda m: menu(actual, inicio), texto, count=1, flags=re.S)
    texto = re.sub(r'<ul class="foot-links">.*?</ul>|<nav class="foot-map".*?\n\s*</nav>', lambda m: pie(inicio), texto, count=1, flags=re.S)
    texto = re.sub(r'  <link rel="stylesheet" href="/assets/css/navegacion\.css[^\n]*\n|  <script src="/assets/js/(?:navegacion|clics)\.js[^\n]*\n', "", texto)
    if CLICS not in texto:  # el conteo de clics (clics.js) va al portal: permiso en la política de seguridad
        texto = texto.replace("connect-src 'self' https://cloudflareinsights.com", f"connect-src 'self' https://cloudflareinsights.com {CLICS}", 1)
    return texto.replace("</head>", cabeza() + "</head>", 1)


def mapa_html(base):
    """Página /mapa-del-sitio/ a partir de una página de servicio (mismo encabezado y pie)."""
    def bloque(titulo, ident, grupos):
        cols = "".join(
            f'<div class="mapa-col">{f"<h3>{e(t)}</h3>" if t else ""}<ul>' + "".join(
                f'<li><a href="{liga(u)}"{externa(u)}><b>{e(n)}</b><span>{e(d)}</span></a></li>' for n, u, d in ps)
            + "</ul></div>" for t, ps in grupos)
        return (f'    <section class="sp-sec mapa-sec" aria-labelledby="{ident}">\n      <div class="sp-wrap">\n'
                f'        <h2 id="{ident}" class="sp-h2">{e(titulo)}</h2>\n        <div class="mapa-cols">{cols}</div>\n      </div>\n    </section>')
    cuerpo = f"""<main id="contenido">
    <section class="sp-hero mapa-hero" aria-labelledby="sp-title">
      <div class="sp-wrap">
        <nav class="sp-crumbs" aria-label="Ruta de navegación"><a href="/">Inicio</a> <span aria-hidden="true">/</span> <span aria-current="page">Mapa del sitio</span></nav>
        <h1 id="sp-title" class="sp-title">Mapa del sitio</h1>
        <p class="sp-sub">Todo lo que publica CUMPLIFIX, S.C.: servicios, recursos gratuitos, Academia y sitios especiales.</p>
        <div class="sp-ctas"><a class="btn btn-light" href="/autodiagnostico/">Evalúa tu institución</a><a class="btn btn-ghost-dark" href="/#contacto">Agenda 20 minutos</a></div>
      </div>
    </section>
{bloque("Servicios", "mapa-servicios", SERVICIOS)}
{bloque("Recursos gratis", "mapa-recursos", RECURSOS)}
{bloque("La firma", "mapa-firma", [("", FIRMA[:3]), ("", FIRMA[3:])])}
  </main>"""
    t = re.sub(r'<main id="contenido">.*?</main>', lambda m: cuerpo, base, count=1, flags=re.S)
    url, titulo = "https://cumplifix.com/mapa-del-sitio/", "Mapa del sitio · CUMPLIFIX, S.C."
    desc = "Todas las páginas de CUMPLIFIX, S.C.: servicios de cumplimiento, autodiagnóstico, agenda regulatoria, Efemérides, guías, Academia y contacto."
    ld = json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Inicio", "item": "https://cumplifix.com/"},
        {"@type": "ListItem", "position": 2, "name": "Mapa del sitio", "item": url}]}, ensure_ascii=False)
    t = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: f'<script type="application/ld+json">{ld}</script>', t, count=1, flags=re.S)
    for patron, valor in [
        (r'(<title>).*?(</title>)', titulo), (r'(<meta name="description" content=").*?(">)', desc),
        (r'(<meta property="og:title" content=").*?(">)', titulo), (r'(<meta property="og:description" content=").*?(">)', desc),
        (r'(<meta property="og:url" content=").*?(">)', url), (r'(<link rel="canonical" href=").*?(">)', url),
        (r'(<meta property="og:image" content=").*?(">)', "https://cumplifix.com/assets/img/og-cumplifix.jpg"),
        (r'(<meta property="og:image:alt" content=").*?(">)', "CUMPLIFIX, S.C.: cumple tus metas, nosotros tu cumplimiento."),
    ]:
        t = re.sub(patron, lambda m: m.group(1) + e(valor) + m.group(2), t, count=1, flags=re.S)
    return aplicar(t, "/mapa-del-sitio/")


PAGINAS = {
    "index.html": "/", "aviso-de-privacidad.html": "/aviso-de-privacidad.html", "academia/index.html": "/academia/",
    "recursos/dias-inhabiles-condusef/index.html": "/recursos/dias-inhabiles-condusef/",
    "recursos/mae-banxico/index.html": "/recursos/mae-banxico/",
    "recursos/multas-condusef/index.html": "/recursos/multas-condusef/", "autodiagnostico/index.html": "/autodiagnostico/",
    "servicios/checkup/index.html": "/servicios/checkup/", "servicios/checkup-cat/index.html": "/servicios/checkup-cat/",
    "servicios/cumplifix-360/index.html": "/servicios/cumplifix-360/", "servicios/simulafix/index.html": "/servicios/simulafix/",
    "servicios/evaluafix/index.html": "/servicios/evaluafix/", "servicios/pld-ft/index.html": "/servicios/pld-ft/",
}


def main():
    def leer(r):
        with open(os.path.join(RAIZ, r), encoding="utf-8") as f:
            return f.read()

    def escribir(r, t):
        ruta = os.path.join(RAIZ, r)
        os.makedirs(os.path.dirname(ruta), exist_ok=True)
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(t)
    for ruta, url in PAGINAS.items():
        if os.path.exists(os.path.join(RAIZ, ruta)):
            escribir(ruta, aplicar(leer(ruta), url, ruta == "index.html"))
            print("menú y pie:", ruta)
    escribir("mapa-del-sitio/index.html", mapa_html(leer("servicios/checkup/index.html")))
    print("mapa-del-sitio/index.html")


if __name__ == "__main__":
    main()
