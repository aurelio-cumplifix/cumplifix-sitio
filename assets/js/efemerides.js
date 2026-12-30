/* Efemérides del Cumplimiento: copiar la liga y el menú de compartir del teléfono */
(function () {
  "use strict";

  // «Compartir» solo aparece donde el navegador tiene menú propio (celulares)
  if (navigator.share) {
    document.querySelectorAll("[data-compartir]").forEach(function (b) { b.hidden = false; });
  }

  function avisar(boton, texto) {
    var etiqueta = boton.querySelector("span");
    if (!etiqueta) return;
    var antes = etiqueta.textContent;
    etiqueta.textContent = texto;
    boton.classList.add("is-hecho");
    setTimeout(function () { etiqueta.textContent = antes; boton.classList.remove("is-hecho"); }, 1800);
  }

  document.addEventListener("click", function (ev) {
    var copiar = ev.target.closest("[data-copiar]");
    if (copiar) {
      var url = copiar.getAttribute("data-copiar");
      if (navigator.clipboard && window.isSecureContext) {
        navigator.clipboard.writeText(url).then(function () { avisar(copiar, "¡Copiada!"); },
          function () { window.prompt("Copia la liga:", url); });
      } else {
        window.prompt("Copia la liga:", url);
      }
      return;
    }
    var compartir = ev.target.closest("[data-compartir]");
    if (compartir && navigator.share) {
      navigator.share({ title: compartir.getAttribute("data-titulo") || document.title, url: compartir.getAttribute("data-compartir") })
        .catch(function () { /* la persona cerró el menú */ });
    }
  });
})();

/* Portada por sector: acomoda las notas, las fechas ante la CONDUSEF y la liga de alta. El sector solo viaja en la
   dirección de la página (?sector=); no se guarda ni se envía a ningún lado. */
(function () {
  "use strict";
  var selector = document.querySelector("[data-selector]");
  if (!selector) return;
  var MES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"];
  var SINGULAR = { banca: "un banco", sofom_enr: "una SOFOM E.N.R.", sofom_er: "una SOFOM E.R.", seguros: "una aseguradora o afianzadora",
    eacp: "una SOFIPO o SOCAP", uniones: "una unión de crédito", ifpe: "una IFPE", ifc: "una IFC", bolsa: "una casa de bolsa" };
  var $ = function (s) { return document.querySelector(s); };
  var todos = function (s) { return Array.prototype.slice.call(document.querySelectorAll(s)); };
  var el = function (t, clase, texto) { var n = document.createElement(t); if (clase) n.className = clase; if (texto != null) n.textContent = texto; return n; };
  var botones = todos("[data-selector] button");
  var lista = $("#ef-lista"), generales = $("#ef-generales"), corte = $("#ef-t-todos"), rotulo = $("#ef-t-notas");
  var notas = todos("#ef-lista > li"), rotuloTodos = rotulo ? rotulo.textContent : "";
  var datos = $("#ef-agenda-datos"), agenda = null;
  try { agenda = datos && JSON.parse(datos.textContent); } catch (e) { agenda = null; }
  var hoy = window.__FECHA_SIMULADA || new Date(Date.now() - 6 * 3600000).toISOString().slice(0, 10); // Ciudad de México
  var sector = new URLSearchParams(location.search).get("sector") || "";
  if (!Object.prototype.hasOwnProperty.call(SINGULAR, sector)) sector = "";

  function pintarNotas() {
    if (!lista) return;
    var propias = [], otras = [];
    notas.forEach(function (li) {
      var s = li.dataset.s ? li.dataset.s.split(" ") : [];
      var deHoy = li.hasAttribute("data-hoy"), suya = sector && s.indexOf(sector) >= 0;
      li.hidden = !(deHoy && !sector) && !suya && !(sector && deHoy && !s.length);
      if (li.hidden) return;
      (sector && !suya ? otras : propias).push(li);
    });
    var hay = propias.length > 0;
    if (!hay) { propias = otras; otras = []; }
    var ocultas = notas.filter(function (li) { return li.hidden; });
    lista.replaceChildren.apply(lista, propias);
    generales.replaceChildren.apply(generales, otras.concat(ocultas));
    corte.hidden = !otras.length;
    rotulo.textContent = !sector ? rotuloTodos
      : hay ? propias.length + (propias.length === 1 ? " nota reciente para " : " notas recientes para ") + SINGULAR[sector]
      : "Sin notas propias de " + SINGULAR[sector] + " estos días. Esto es lo que aplica a todos:";
  }

  var dia = function (f) { return +f.slice(8); };
  var diaMes = function (f) { return dia(f) + " de " + MES[+f.slice(5, 7) - 1]; };
  var habil = function (f) { var d = new Date(f + "T12:00:00Z").getUTCDay(); return d > 0 && d < 6 && agenda.inhabiles.indexOf(f) < 0; };
  function cuando(i, c) {
    if (i === c) return diaMes(c);
    return "Del " + (i.slice(0, 7) === c.slice(0, 7) ? dia(i) : diaMes(i)) + " al " + diaMes(c);
  }

  var marca = function (grupos, f) { return function (t) { return grupos.some(function (g) { return g.t === t && g.i <= f && f <= g.c; }); }; };

  function pintarFechas() {
    var caja = $("[data-vence]");
    if (!caja || !agenda) return;
    var suyas = agenda.obligaciones.filter(function (o) { return o.c >= hoy && (!sector || o.s.indexOf(sector) >= 0); });
    var resumen = $("[data-vence-resumen]"), cal = $("[data-vence-mes]"), ol = $("[data-vence-fechas]");
    cal.replaceChildren(); ol.replaceChildren();
    if (!suyas.length) return;   // datos viejos: queda el texto general y la liga a la agenda
    var mes = suyas.map(function (o) { return o.c; }).sort()[0].slice(0, 7), grupos = {};
    // Mes completo (también lo que ya pasó, para que el calendario se lea entero); en la lista, solo lo que falta
    agenda.obligaciones.forEach(function (o) {
      if (o.c.slice(0, 7) !== mes || (sector && o.s.indexOf(sector) < 0)) return;
      var k = o.i + o.c; (grupos[k] = grupos[k] || { i: o.i, c: o.c, o: [] }).o.push(o);
    });
    var lista = Object.keys(grupos).map(function (k) {
      var g = grupos[k]; g.t = g.i === g.c ? "q" : g.o.length >= 4 ? "v" : "r"; return g;
    }).sort(function (a, b) { return a.c < b.c ? -1 : a.c > b.c ? 1 : a.i < b.i ? -1 : 1; });
    $("#ef-t-vence").textContent = MES[+mes.slice(5) - 1].replace(/^./, function (x) { return x.toUpperCase(); }) + " ante la CONDUSEF";
    resumen.textContent = sector ? "Si eres " + SINGULAR[sector] + ", esto es lo que presentas o validas."
      : "Las fechas de todos los sectores. Elige el tuyo para ver solo lo que te toca.";
    "LMMJVSD".split("").forEach(function (d) { cal.appendChild(el("span", "d", d)); });
    var a = +mes.slice(0, 4), m = +mes.slice(5), vacios = (new Date(Date.UTC(a, m - 1, 1)).getUTCDay() + 6) % 7, largo = new Date(Date.UTC(a, m, 0)).getUTCDate();
    while (vacios--) cal.appendChild(el("span"));
    for (var d = 1; d <= largo; d++) {
      var f = mes + "-" + (d < 10 ? "0" : "") + d, clase = "";
      var en = marca(lista, f);
      if (habil(f)) clase = en("v") ? "v" : en("r") ? "r" : "";
      if (en("q")) clase += " q";
      if (f === hoy) clase += " hoy";
      cal.appendChild(el("span", clase.trim(), d));
    }
    lista.filter(function (g) { return g.c >= hoy; }).forEach(function (g) {
      var li = el("li"), b = el("b"), i = el("i", g.t), regs = [];
      g.o.forEach(function (o) { if (regs.indexOf(o.r) < 0) regs.push(o.r); });
      b.append(i, cuando(g.i, g.c) + (g.c === hoy ? ", vence hoy" : ""));
      li.append(b, el("span", "", g.t === "v" ? "Validación mensual: " + g.o.length + " obligaciones en " + regs.join(", ")
        : g.o.map(function (o) { return o.r + ": " + o.o + (o.p ? " (" + o.p.charAt(0).toLowerCase() + o.p.slice(1) + ")" : ""); }).join("; ")));
      ol.appendChild(li);
    });
  }

  function pintar() {
    var nombre = "", red = "";
    botones.forEach(function (b) {
      var si = b.dataset.sector === sector;
      b.setAttribute("aria-pressed", String(si));
      if (si) { nombre = sector ? b.textContent : ""; red = b.dataset.red; }
    });
    pintarNotas();
    pintarFechas();
    // El tipo de institución llega marcado al formulario de la Red
    todos("[data-alta]").forEach(function (a) {
      var u = new URL(a.href);
      if (red) u.searchParams.set("entry.1454990650", red); else u.searchParams.delete("entry.1454990650");
      a.href = u.href;
    });
    var wa = $("[data-wa-sector]");
    if (wa) wa.href = "https://wa.me/?text=" + encodeURIComponent("Efemérides del Cumplimiento" + (nombre ? " para " + nombre : "") + ", de CUMPLIFIX, S.C.: https://cumplifix.com/efemerides/" + (sector ? "?sector=" + sector : ""));
  }

  botones.forEach(function (b) {
    b.addEventListener("click", function () {
      if (b.dataset.sector === sector) return;
      sector = b.dataset.sector;
      var u = new URL(location.href);
      if (sector) u.searchParams.set("sector", sector); else u.searchParams.delete("sector");
      history.replaceState(null, "", u);
      pintar();
    });
  });

  // En celular, la barra fija aparece tras el primer scroll y se quita al llegar al alta
  var barra = $("[data-movil]"), alta = $("#suscribete"), enAlta = false;
  if (barra && alta && window.IntersectionObserver) {
    var ver = function () { barra.classList.toggle("is-visible", window.scrollY > 420 && !enAlta); };
    new IntersectionObserver(function (e) { enAlta = e[0].isIntersecting; ver(); }).observe(alta);
    window.addEventListener("scroll", ver, { passive: true });
  }
  selector.hidden = false;
  todos("#ef-lista h3").forEach(function (h) { if (h.textContent.length > 95) h.classList.add("ef-largo"); });
  pintar();
})();
