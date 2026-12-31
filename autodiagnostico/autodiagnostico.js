/* CUMPLIFIX, S.C. — Autodiagnóstico de cumplimiento.
   Todo se calcula en el navegador. Solo se envía algo si la persona llena el formulario del final.
   Regla del banco: cada pregunta cita un artículo ya verificado o se declara de control documental.
   «Disposición» = Disposición en Materia de Registros ante la CONDUSEF (DOF 14-10-2022). */
(function () {
  "use strict";
  var raiz = document.getElementById("autodiagnostico");
  if (!raiz) return;
  var CORREO = "info@cumplifix.com", TEL = "525571462367";
  var CLAVE = "386f27b8-8a7b-47e9-a0c4-2b96e7cc329d"; // Web3Forms, la misma llave pública del formulario de contacto
  var DISP = " de la Disposición", CONTROL = "Control documental (sin artículo específico)";
  var SECTORES = [["sofom_enr", "SOFOM E.N.R."], ["sofom_er", "SOFOM E.R."], ["eacp", "SOFIPO o SOCAP"], ["uniones", "Unión de crédito"],
    ["ifpe", "IFPE"], ["ifc", "IFC"], ["banca", "Banca"], ["seguros", "Aseguradora"], ["bolsa", "Casa de bolsa"], ["otro", "Otra o prefiero no decir"]];
  var COBRANZA = ["banca", "sofom_enr", "sofom_er", "eacp", "uniones", "ifc"];
  var CONTRATOS = COBRANZA.concat("ifpe");
  var RECO = ["sofom_enr", "eacp", "uniones"]; // art. 3, fr. V; el resto de los ámbitos sigue el art. 3 y la agenda regulatoria
  var S = {
    s360: ["CUMPLIFIX, S.C. 360", "/servicios/cumplifix-360/"], checkup: ["Checkup CUMPLIFIX, S.C.", "/servicios/checkup/"],
    cat: ["Checkup CAT", "/servicios/checkup-cat/"], simula: ["SIMULAFIX", "/servicios/simulafix/"], evalua: ["EVALUAFIX", "/servicios/evaluafix/"],
    docs: ["Compliance Docs", "/#svc-docs"], lex: ["CumpliLex", "/#svc-cumplilex"], une: ["Master UNE", "/#svc-master-une"], pui: ["Asesoría para la PUI", "/#pui"]
  };
  /* id · peso · pregunta · fundamento · hallazgo · acción · servicio · sec (sectores) · na (admite «No aplica») · inv (el «Sí» es la alerta) */
  var AREAS = [
    { id: "registros", n: "Registros y validaciones", d: "Lo que se valida cada mes, aunque nada haya cambiado.", q: [
      { id: "pur", w: 3, q: "¿Validaste cada uno de los últimos tres meses dentro de los primeros 5 días hábiles?", f: "Art. 12" + DISP, h: "Validaciones mensuales fuera de plazo o sin acreditar", a: "Descarga los acuses de los últimos tres periodos y documenta la causa de cualquier validación tardía.", s: "s360" },
      { id: "sipres", w: 2, q: "¿Informas en el SIPRES los cambios de funcionarios, poderes, capital o estatutos en máximo 10 días hábiles?", f: "Art. 47" + DISP, h: "Cambios corporativos sin informar a tiempo en el SIPRES", a: "Compara tu última escritura y tus poderes contra lo que hoy muestra el SIPRES.", s: "s360" },
      { id: "ifit", w: 2, q: "¿Validas tus fichas técnicas en el IFIT cada mes, aunque tus productos no hayan cambiado?", f: "Arts. 142 y 143" + DISP, h: "Fichas técnicas del IFIT sin validar", a: "Valida las fichas en la próxima ventana aunque no haya cambios y guarda el comprobante.", s: "s360" },
      { id: "cartera", w: 2, sec: RECO, q: "¿Registras cada mes en el RECO tu cartera total, vigente y vencida, y tu número de contratos?", f: "Arts. 12, fr. V, y 115" + DISP, h: "Cartera mensual sin registrar en el RECO", a: "Concilia la cartera con contabilidad y verifica el acuse de los últimos periodos.", s: "s360" },
      { id: "sic", w: 2, sec: ["sofom_enr"], q: "¿Tienes contrato vigente con una sociedad de información crediticia e ingresas cada mes su reporte de calidad en el SIPRES?", f: "Arts. 12, fr. II, y 59" + DISP, h: "Contrato con la SIC o reporte mensual sin acreditar", a: "Revisa la vigencia del contrato con la SIC y reúne los reportes mensuales.", s: "s360" }
    ] },
    { id: "une", n: "UNE y atención a usuarios", d: "Cómo atiende y reporta tu Unidad Especializada.", q: [
      { id: "reune", w: 3, q: "¿Presentas el informe trimestral del REUNE en los primeros 10 días hábiles de enero, abril, julio y octubre?", f: "Arts. 12 y 71" + DISP, h: "Informe trimestral del REUNE fuera de plazo", a: "Localiza el acuse del último informe y prepara el siguiente antes de que abra la ventana.", s: "une" },
      { id: "titular", w: 2, q: "Si cambia el titular o los datos de tu UNE, ¿lo actualizas en el REUNE en máximo 5 días hábiles?", f: "Art. 67" + DISP, h: "Datos de la UNE desactualizados en el REUNE", a: "Verifica hoy que el titular, los medios de recepción y los niveles de atención estén al día.", s: "une" },
      { id: "plazos", w: 3, q: "¿Puedes demostrar que respondes las reclamaciones en máximo 30 días hábiles y que cada asunto tiene su folio?", f: "Arts. 65 y 68" + DISP, h: "Plazos de respuesta a usuarios sin control", a: "Mide los días de respuesta de tus últimos asuntos y revisa que los folios sean consecutivos.", s: "une" },
      { id: "regional", w: 1, na: true, q: "¿Cada estado donde tienes sucursal cuenta con su propio encargado regional registrado en el REUNE?", f: "Art. 64" + DISP, h: "Encargados regionales incompletos o repetidos", a: "Cruza tus sucursales contra los encargados registrados: una persona no puede cubrir dos estados.", s: "une" }
    ] },
    { id: "cobranza", n: "Cobranza y REDECO", d: "Despachos, horarios y quejas.", sec: COBRANZA, q: [
      { id: "redeco", w: 2, q: "¿Presentas cada mes el informe de quejas por cobranza en el REDECO, también cuando no hubo ninguna?", f: "Arts. 12 y 124" + DISP, h: "Informe mensual del REDECO incompleto", a: "Verifica el reporte de los últimos meses, incluidos los que no tuvieron quejas.", s: "s360" },
      { id: "despachos", w: 2, q: "¿Tienes registrados a tus despachos de cobranza o informaste que no tienes?", f: "Art. 118" + DISP, h: "Despachos de cobranza sin registrar", a: "Compara tu lista de despachos vigentes contra la registrada en el REDECO.", s: "s360" },
      { id: "horario", w: 2, na: true, q: "¿Tu contrato con los despachos exige contactar solo de 8:00 a 21:00 horas y prohíbe los números ocultos?", f: "Arts. 127 y 132" + DISP, h: "Reglas de cobranza sin respaldo en el contrato", a: "Incluye horario, identificación y evidencia de llamadas en el contrato con cada despacho.", s: "evalua" }
    ] },
    { id: "contratos", n: "Contratos y comisiones", d: "Que lo registrado sea lo que de verdad usas y cobras.", sec: CONTRATOS, q: [
      { id: "reca", w: 3, na: true, q: "¿El contrato que firmas con tus clientes es idéntico al que tienes vigente en el RECA?", f: "Arts. 76 y 79" + DISP, h: "Contrato en uso distinto al registrado en el RECA", a: "Compara cláusula por cláusula el contrato que usas contra el registrado.", s: "evalua" },
      { id: "reco", w: 3, na: true, sec: RECO, q: "¿Has cruzado lo que realmente cobras contra las comisiones registradas en el RECO?", f: "Art. 102" + DISP, h: "Comisiones cobradas sin cruzar contra el RECO", a: "Toma una muestra de cobros del último mes y crúzala contra los montos registrados.", s: "evalua" },
      { id: "congruencia", w: 2, na: true, q: "¿Tu carátula, tus estados de cuenta y tu página de internet dicen lo mismo que tu contrato?", f: CONTROL, h: "Documentos que podrían no coincidir entre sí", a: "Revisa un producto completo: contrato, carátula, estado de cuenta y página de internet.", s: "evalua" }
    ] },
    { id: "publicidad", n: "Publicidad y página de internet", d: "A quién contactas, cuántas veces y qué publicas.", q: [
      { id: "cruce", w: 3, na: true, q: "Antes de cada campaña, ¿cruzas tu base de contactos contra el REUS?", f: "Art. 162, fr. III" + DISP, h: "Campañas sin cruce contra el REUS", a: "Cruza la base antes de la próxima campaña y conserva la evidencia.", s: "evalua" },
      { id: "frecuencia", w: 2, na: true, q: "¿Evitas que un usuario reciba más de dos mensajes del mismo producto, por el mismo medio, en 30 días naturales?", f: "Art. 162, fr. II" + DISP, h: "Sin control de frecuencia publicitaria", a: "Lleva un control por usuario, producto y medio.", s: "evalua" },
      { id: "reus", w: 2, q: "¿Informas al REUS cada quincena a los clientes que no aceptan que su información se use para publicidad?", f: "Art. 158" + DISP, h: "Reporte quincenal de no consentimiento sin enviar", a: "Revisa los acuses de los días 1 y 16, o el hábil siguiente, de los últimos meses.", s: "s360" },
      { id: "buro", w: 2, q: "¿Tu página de internet tiene el logotipo, la descripción y la leyenda del Buró de Entidades Financieras?", f: "Arts. 147 y 148" + DISP, h: "Buró de Entidades Financieras incompleto en tu página", a: "Abre tu página hoy y revisa que estén el logotipo, la descripción, tu información y la leyenda.", s: "docs" }
    ] },
    { id: "evidencia", n: "Evidencia y autoridad", d: "Lo que podrías demostrar si te lo piden mañana.", q: [
      { id: "acuses", w: 3, q: "¿Podrías localizar hoy el acuse de cada validación y reporte de los últimos 12 meses?", f: CONTROL, h: "Acuses sin localizar", a: "Integra un expediente por obligación y periodo con los acuses de los últimos 12 meses.", s: "docs" },
      { id: "sine", w: 3, q: "¿Hay una persona asignada para revisar todos los días las notificaciones electrónicas de la CONDUSEF (SINE)?", f: "Art. 51" + DISP, h: "Notificaciones electrónicas sin responsable", a: "Asigna a un responsable y a un suplente, y lleva una bitácora diaria.", s: "s360" },
      { id: "previos", w: 2, q: "¿Ya revisaste si quedaron obligaciones sin cumplir en años anteriores?", f: CONTROL, h: "Ejercicios anteriores sin revisar", a: "Identifica los años sin revisar y empieza por los periodos sin acuse.", s: "checkup" },
      { id: "req", w: 3, inv: true, q: "¿Tienes hoy un requerimiento, oficio o programa de cumplimiento forzoso sin concluir?", f: CONTROL, h: "Asunto abierto con la autoridad", a: "Ubica la fecha de notificación y el plazo de respuesta, y reúne la evidencia antes de contestar.", s: "lex" }
    ] },
    { id: "viene", n: "Lo que viene en 2027", d: "No cuenta para tu resultado: te dice qué preparar.", futuro: true, q: [
      { id: "cat", w: 0, na: true, sec: COBRANZA, q: "¿Ya empezaste a preparar el cálculo de tu CAT de publicidad con la nueva regla de Banco de México?", f: "Circular 14/2026 de Banco de México, en vigor el 16 de noviembre de 2027", h: "Nuevo CAT de publicidad", a: "Los créditos que coloques desde mayo de 2027 ya cuentan para el primer cálculo: revisa tu base antes.", s: "cat" },
      { id: "pui", w: 0, na: true, q: "¿Ya definiste si te aplica la Plataforma Única de Identidad y quién la atenderá?", f: "Lineamientos de la PUI (DOF 27-11-2025), art. 21", h: "Plataforma Única de Identidad", a: "Define si te aplica, qué bases de datos entran y quién responde.", s: "pui" }
    ] }
  ];
  var RESP = { si: "Sí", no: "No", ns: "No sé", na: "No aplica" };
  var NIVELES = {
    favorable: { o: "Favorable", t: "Vas bien. Ahora el reto es sostenerlo.", x: "Con tus respuestas, tu institución podría acreditar lo principal. Lo difícil no es cumplir un mes, es cumplir los doce y conservar la evidencia de cada uno." },
    observaciones: { o: "Con observaciones", t: "Tienes una buena base, con huecos que conviene cerrar.", x: "Hay obligaciones que hoy no podrías acreditar por completo. Atenderlas antes del siguiente periodo es más sencillo que explicarlas después." },
    atencion: { o: "Requiere atención", t: "Hay obligaciones importantes que hoy no podrías acreditar.", x: "No significa que tengas una sanción. Significa que, si mañana llegara una revisión, varias respuestas quedarían sin respaldo. Conviene empezar por las prioridades de abajo." }
  };
  var ABIERTO = { o: "Requiere atención", t: "Tienes un asunto abierto con la autoridad.", x: "En lo demás hay una buena base, pero un oficio sin concluir tiene plazo propio y va primero que cualquier otra mejora." };
  var est = { sector: "", paso: -1, r: {} };
  var GUARDADO = "cfx-autodiagnostico";
  try { var g = JSON.parse(sessionStorage.getItem(GUARDADO) || "null"); if (g && g.r && typeof g.paso === "number") est = g; } catch (e) {}
  var guardar = function () { try { sessionStorage.setItem(GUARDADO, JSON.stringify(est)); } catch (e) {} };
  var contar = function (ev) { if (window.cfxClic) window.cfxClic(ev); };
  var esc = function (t) { return String(t == null ? "" : t).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); };
  var aplica = function (x) { return !x.sec || !est.sector || est.sector === "otro" || x.sec.indexOf(est.sector) >= 0; };
  var areas = function () { return AREAS.filter(aplica).map(function (a) { return { a: a, q: a.q.filter(aplica) }; }); };
  var nomSector = function () { var s = SECTORES.filter(function (x) { return x[0] === est.sector; })[0]; return s && s[0] !== "otro" ? s[1] : "Institución financiera"; };
  var wa = function (t) { return "https://wa.me/" + TEL + "?text=" + encodeURIComponent(t); };

  function pintar(html, enfocar) {
    raiz.innerHTML = html;
    if (!enfocar) return;
    var h = raiz.querySelector("[data-foco]");
    if (h) { h.setAttribute("tabindex", "-1"); h.focus({ preventScroll: true }); }
    var y = raiz.getBoundingClientRect().top;
    if (y < 0 || y > innerHeight * .5) window.scrollTo({ top: y + scrollY - 76, behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
  }
  function radios(nombre, ops, valor, clase) {
    return '<div class="ad-ops ' + (clase || "") + '">' + ops.map(function (o) {
      return '<label><input type="radio" name="' + nombre + '" value="' + o[0] + '"' + (valor === o[0] ? " checked" : "") + "><span>" + esc(o[1]) + "</span></label>";
    }).join("") + "</div>";
  }
  function pasoSector(enf) {
    pintar('<form class="ad-form" novalidate><h2 class="ad-t" data-foco>¿Qué tipo de institución eres?</h2>' +
      '<p class="ad-d">Así solo te preguntamos lo que te aplica.</p><fieldset><legend class="sr">Tipo de institución</legend>' +
      radios("sector", SECTORES, est.sector, "ad-sectores") + '</fieldset><p class="ad-err" role="alert"></p>' +
      '<div class="ad-nav"><button class="btn" type="submit">Empezar</button></div></form>', enf);
    raiz.querySelector("form").addEventListener("submit", function (ev) {
      ev.preventDefault();
      var v = new FormData(this).get("sector");
      if (!v) { raiz.querySelector(".ad-err").textContent = "Elige una opción para empezar."; return; }
      est.sector = v; est.paso = 0; guardar(); contar("autodiag-inicio"); pasoArea(true);
    });
  }
  function pasoArea(enf) {
    var lista = areas(), n = lista.length, x = lista[est.paso];
    pintar('<form class="ad-form" novalidate><div class="ad-prog" role="progressbar" aria-label="Avance" aria-valuemin="0" aria-valuemax="' + n + '" aria-valuenow="' + est.paso + '"><i style="width:' + Math.round((est.paso + 1) / (n + 1) * 100) + '%"></i></div>' +
      '<p class="ad-paso">Área ' + (est.paso + 1) + " de " + n + '</p><h2 class="ad-t" data-foco>' + esc(x.a.n) + '</h2><p class="ad-d">' + esc(x.a.d) + "</p>" +
      x.q.map(function (q) {
        var ops = [["si", "Sí"], ["no", "No"], ["ns", "No sé"]]; if (q.na || (est.sector === "otro" && (q.sec || x.a.sec))) ops.push(["na", "No aplica"]);
        return '<fieldset class="ad-q" data-q="' + q.id + '"><legend>' + esc(q.q) + "</legend>" + radios(q.id, ops, est.r[q.id]) + '<p class="ad-f">' + esc(q.f) + "</p></fieldset>";
      }).join("") + '<p class="ad-err" role="alert"></p><div class="ad-nav"><button class="btn" type="submit">' + (est.paso === n - 1 ? "Ver mi predictamen" : "Siguiente") +
      '</button><button class="btn btn-ghost" type="button" data-atras>Anterior</button></div></form>', enf);
    var f = raiz.querySelector("form");
    f.addEventListener("change", function (ev) { est.r[ev.target.name] = ev.target.value; guardar(); var c = ev.target.closest(".ad-q"); if (c) c.classList.remove("is-falta"); });
    f.querySelector("[data-atras]").addEventListener("click", function () { est.paso--; guardar(); if (est.paso < 0) pasoSector(true); else pasoArea(true); });
    f.addEventListener("submit", function (ev) {
      ev.preventDefault();
      var faltan = x.q.filter(function (q) { return !est.r[q.id]; });
      x.q.forEach(function (q) { f.querySelector('[data-q="' + q.id + '"]').classList.toggle("is-falta", faltan.indexOf(q) >= 0); });
      if (faltan.length) {
        f.querySelector(".ad-err").textContent = faltan.length === 1 ? "Falta una respuesta. Si no estás seguro, elige «No sé»." : "Faltan " + faltan.length + " respuestas. Si no estás seguro, elige «No sé».";
        f.querySelector('[name="' + faltan[0].id + '"]').focus(); return;
      }
      est.paso++; guardar();
      if (est.paso >= n) { contar("autodiag-" + calcular().nivel); resultado(true); } else pasoArea(true);
    });
  }
  function calcular() {
    var total = 0, bien = 0, hall = [], fut = [], porArea = [];
    areas().forEach(function (x) {
      var t = 0, b = 0;
      x.q.forEach(function (q) {
        var v = est.r[q.id]; if (v === "na") return;
        var ok = q.inv ? v === "no" : v === "si";
        if (x.a.futuro) { if (!ok) fut.push(q); return; }
        t += q.w; if (ok) b += q.w; else hall.push(q);
      });
      total += t; bien += b;
      if (!x.a.futuro) porArea.push({ n: x.a.n, p: t ? Math.round(b / t * 100) : null });
    });
    var orden = []; AREAS.forEach(function (a) { a.q.forEach(function (q) { orden.push(q.id); }); });
    var abierto = est.r.req === "si";
    hall.sort(function (a, b) { return (b.id === "req" && abierto) - (a.id === "req" && abierto) || b.w - a.w || orden.indexOf(a.id) - orden.indexOf(b.id); });
    var p = total ? Math.round(bien / total * 100) : 0;
    var graves = hall.filter(function (q) { return q.w >= 3; }).length;
    // Un hueco importante impide la opinión favorable, aunque el promedio sea alto
    var nivel = p >= 85 && !graves ? "favorable" : p >= 55 && !abierto ? "observaciones" : "atencion";
    if (!total) nivel = "observaciones";
    return { p: p, nivel: nivel, hall: hall, fut: fut, areas: porArea, abierto: abierto };
  }
  function siguiente(R) {
    if (R.abierto) return { t: "Primero, el asunto que ya tienes abierto", x: "Los plazos corren desde la notificación. Compártenos el oficio y revisamos contigo qué pide, qué evidencia falta y en qué orden responder.", s: "lex", b: "Pide revisión de tu oficio" };
    if (R.nivel === "favorable") return { t: "Tienes el control. Ahora no lo pierdas de vista", x: "La validación se repite cada mes y el informe cada trimestre. Con CUMPLIFIX, S.C. 360 un equipo le da seguimiento a cada fecha, monitorea tus notificaciones y deja el acuse guardado, para que este resultado siga igual en diciembre.", s: "s360", b: "Platica cómo mantenerlo" };
    if (R.nivel === "observaciones") return { t: "Confirma qué tan grande es cada hueco", x: "Tus respuestas dicen dónde mirar; los documentos dicen cuánto falta. El Checkup CUMPLIFIX, S.C. revisa tus obligaciones de los últimos cinco años y te entrega un plan por prioridad.", s: "checkup", b: "Revisa tu resultado con nosotros" };
    return { t: "Empieza por ordenar lo más importante", x: "En una conversación de 20 minutos vemos contigo tus tres prioridades. Si hace falta, el Checkup CUMPLIFIX, S.C. confirma con documentos qué está pendiente y SIMULAFIX prepara a tu equipo para una revisión.", s: "checkup", b: "Agenda 20 minutos" };
  }
  function resultado(enf) {
    var R = calcular(), N = R.abierto && R.p >= 55 ? ABIERTO : NIVELES[R.nivel], top = R.hall.slice(0, 3), resto = R.hall.slice(3), sig = siguiente(R);
    var hoy = new Date().toLocaleDateString("es-MX", { timeZone: "America/Mexico_City", day: "numeric", month: "long", year: "numeric" });
    var item = function (q) { return "<li><h4>" + esc(q.h) + "</h4><p>" + esc(q.a) + '</p><p class="ad-f">' + esc(q.f) + ' · Te ayuda: <a href="' + S[q.s][1] + '">' + esc(S[q.s][0]) + "</a></p></li>"; };
    var texto = "Hola, hice el autodiagnóstico en cumplifix.com. Resultado: " + N.o + " (" + R.p + " de 100, orientativo)." + (top.length ? " Mis prioridades: " + top.map(function (q) { return q.h.toLowerCase(); }).join("; ") + "." : "") + " Me gustaría platicarlo.";
    var urg = R.hall.filter(function (q) { return q.w >= 3; }), seg = R.hall.filter(function (q) { return q.w < 3; });
    var plan = function (l, vacio) { return l.length ? "<ul>" + l.map(function (q) { return "<li>" + esc(q.a) + "</li>"; }).join("") + "</ul>" : "<p>" + vacio + "</p>"; };
    pintar('<article class="ad-doc" aria-labelledby="ad-op"><header class="ad-cab"><p><b>CUMPLIFIX, S.C.</b><br>Predictamen orientativo</p><p>' + esc(nomSector()) + "<br>" + hoy + "</p></header>" +
      '<div class="ad-op ad-' + R.nivel + '"><div><p class="ad-opk">Opinión preliminar</p><h2 id="ad-op" data-foco>' + N.o + '</h2></div><p class="ad-num"><b>' + R.p + "</b> de 100<span>de lo que respondiste se podría acreditar</span></p></div>" +
      '<h3 class="ad-h">' + N.t + "</h3><p>" + N.x + "</p>" +
      '<h3 class="ad-h">Resultado por área</h3><ul class="ad-areas">' + R.areas.map(function (a) {
        return "<li><span>" + esc(a.n) + "</span>" + (a.p === null ? "<b>No aplica</b>" : '<i aria-hidden="true"><u style="width:' + a.p + '%"></u></i><b>' + a.p + "</b>") + "</li>"; }).join("") + "</ul>" +
      (top.length ? '<h3 class="ad-h">' + (top.length === 1 ? "Tu prioridad" : "Tus " + (top.length === 2 ? "dos" : "tres") + " prioridades") + '</h3><ol class="ad-hall">' + top.map(item).join("") + "</ol>" : '<p class="ad-ok">No detectamos huecos en tus respuestas.</p>') +
      (resto.length ? '<details class="ad-mas"><summary>' + (resto.length === 1 ? "Ver un hallazgo más" : "Ver " + resto.length + " hallazgos más") + '</summary><ol class="ad-hall" start="4">' + resto.map(item).join("") + "</ol></details>" : "") +
      (R.hall.length ? '<h3 class="ad-h">Plan de 30 días</h3><dl class="ad-plan"><div><dt>Semana 1</dt><dd>' + plan(urg, "Sin pendientes urgentes en tus respuestas.") + "</dd></div><div><dt>Semanas 2 y 3</dt><dd>" + plan(seg, "Confirma con documentos lo que respondiste que sí.") + "</dd></div><div><dt>Semana 4</dt><dd><p>Reúne la evidencia de lo que cerraste y prepara la siguiente ventana de validación.</p></dd></div></dl>" : "") +
      (R.fut.length ? '<h3 class="ad-h">Prepárate para 2027</h3><ul class="ad-hall ad-fut">' + R.fut.map(item).join("") + "</ul>" : "") +
      '<p class="ad-ley"><b>Resultado orientativo.</b> No es un dictamen, una certificación ni una opinión legal. Se basa solo en tus respuestas, sin revisar documentos, y no sustituye la revisión de tu institución. CUMPLIFIX, S.C. no actúa en nombre de ninguna autoridad. Las referencias a «la Disposición» son a la Disposición en Materia de Registros ante la CONDUSEF (DOF 14-10-2022).</p><p class="ad-pdf">Revísalo con nosotros: info@cumplifix.com · WhatsApp 55 7146 2367 · cumplifix.com</p></article>' +
      '<div class="ad-acc"><button class="btn btn-ghost" type="button" data-pdf>Imprimir o guardar en PDF</button><button class="ad-link" type="button" data-otra>Volver a empezar</button></div>' +
      '<section class="ad-sig" aria-labelledby="ad-sig-t"><h3 id="ad-sig-t">' + sig.t + "</h3><p>" + sig.x + '</p><div class="ad-sigb"><a class="btn btn-light" href="' + esc(wa(texto)) + '" target="_blank" rel="noopener" data-clic="autodiag-whatsapp">' + sig.b + ' por WhatsApp</a><a class="btn btn-ghost-dark" href="' + S[sig.s][1] + '">Ver ' + esc(S[sig.s][0]) + "</a></div></section>" +
      '<form class="form ad-env" novalidate><h3 class="field-wide">¿Prefieres que te escribamos?</h3><p class="field-wide ad-d">Recibimos tu resultado y tus respuestas, y te contactamos para revisarlo contigo.</p>' +
      '<div class="field"><label for="ad-nombre">Nombre</label><input id="ad-nombre" name="nombre" autocomplete="name" maxlength="120" required></div><div class="field"><label for="ad-inst">Institución</label><input id="ad-inst" name="institucion" autocomplete="organization" maxlength="160" required></div>' +
      '<div class="field"><label for="ad-correo">Correo</label><input id="ad-correo" name="correo" type="email" autocomplete="email" maxlength="160" required></div><div class="field"><label for="ad-tel">Teléfono <span>(opcional)</span></label><input id="ad-tel" name="telefono" type="tel" autocomplete="tel" maxlength="30"></div>' +
      '<input type="checkbox" name="botcheck" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true">' +
      '<label class="consent field-wide"><input type="checkbox" name="no_publicidad" value="si"><span><b>NO</b> acepto que mis datos personales se utilicen para el envío de publicidad, promociones o mercadotecnia (finalidad secundaria).</span></label>' +
      '<label class="consent field-wide"><input type="checkbox" name="aviso" required><span>He leído el <a href="/aviso-de-privacidad.html" target="_blank" rel="noopener">Aviso de Privacidad</a> y acepto que CUMPLIFIX, S.C. use mis datos y mis respuestas para contactarme sobre este resultado.</span></label>' +
      '<div class="form-foot field-wide"><button class="btn" type="submit">Enviar mi predictamen</button><p class="form-status" role="status" aria-live="polite"></p></div></form>', enf);
    raiz.querySelector("[data-pdf]").addEventListener("click", function () {
      contar("autodiag-pdf");
      var d = raiz.querySelector(".ad-mas"), antes = d && d.open; if (d) d.open = true;
      window.addEventListener("afterprint", function fin() { if (d) d.open = antes; window.removeEventListener("afterprint", fin); });
      window.print();
    });
    raiz.querySelector("[data-otra]").addEventListener("click", function () { est = { sector: "", paso: -1, r: {} }; try { sessionStorage.removeItem(GUARDADO); } catch (e) {} pasoSector(true); });
    raiz.querySelector(".ad-env").addEventListener("submit", function (ev) { ev.preventDefault(); enviar(this, R, N); });
  }
  function enviar(f, R, N) {
    var st = f.querySelector(".form-status"), b = f.querySelector('button[type="submit"]'), malo = null;
    st.className = "form-status"; st.textContent = "";
    [].forEach.call(f.querySelectorAll("[required]"), function (el) {
      var mal = el.type === "checkbox" ? !el.checked : !el.value.trim() || (el.type === "email" && !/^\S+@\S+\.\S+$/.test(el.value));
      el.setAttribute("aria-invalid", mal ? "true" : "false");
      if (el.type === "checkbox") el.closest(".consent").classList.toggle("is-invalid", mal);
      if (mal && !malo) malo = el;
    });
    if (malo) {
      st.classList.add("err");
      st.textContent = malo.type === "checkbox" ? "Para enviar, acepta el Aviso de Privacidad." : malo.type === "email" ? "Escribe un correo válido, por ejemplo nombre@institucion.mx." : "Falta completar: " + f.querySelector('label[for="' + malo.id + '"]').firstChild.textContent.trim() + ".";
      malo.focus(); return;
    }
    if (f.botcheck.checked) return;
    var d = {}; new FormData(f).forEach(function (v, k) { d[k] = v; });
    var preguntas = []; areas().forEach(function (x) { x.q.forEach(function (q) { preguntas.push(q.q + " → " + RESP[est.r[q.id]]); }); });
    var campana = []; try { campana = ["utm_source", "utm_medium", "utm_campaign"].map(function (k) { return sessionStorage.getItem(k) || ""; }).filter(Boolean); } catch (e) {}
    var datos = {
      access_key: CLAVE, subject: "[cumplifix.com] Autodiagnóstico · " + N.o + " · " + d.institucion, from_name: "CUMPLIFIX, S.C. · cumplifix.com", replyto: d.correo,
      "Nombre": d.nombre, "Institución": d.institucion, "Tipo de institución": nomSector(), "Correo": d.correo, "Teléfono": d.telefono || "—",
      "Resultado (orientativo)": N.o + " · " + R.p + " de 100", "Hallazgos": R.hall.map(function (q) { return q.h; }).join("; ") || "Sin huecos en sus respuestas",
      "Por preparar": R.fut.map(function (q) { return q.h; }).join("; ") || "—", "Respuestas": preguntas.join("\n"),
      "Aviso de privacidad": "Aceptado", "Publicidad (finalidad secundaria)": d.no_publicidad ? "NO acepta: no enviarle publicidad" : "No se negó",
      "Fecha y hora": new Date().toLocaleString("es-MX", { timeZone: "America/Mexico_City", dateStyle: "long", timeStyle: "short" }) + " (CDMX)", botcheck: false
    };
    if (campana.length) datos["Campaña"] = campana.join(" · ");
    b.disabled = true; st.textContent = "Enviando…";
    fetch("https://api.web3forms.com/submit", { method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json" }, body: JSON.stringify(datos) })
      .then(function (r) { return r.json(); }).then(function (j) {
        if (!j.success) throw new Error(j.message);
        contar("autodiag-envio"); f.reset(); st.classList.add("ok"); st.textContent = "Gracias. Recibimos tu predictamen y te contactaremos para revisarlo contigo.";
      }).catch(function () {
        st.classList.add("err");
        st.innerHTML = 'No se pudo enviar. Escríbenos a <a href="mailto:' + CORREO + "?subject=" + encodeURIComponent("Mi autodiagnóstico: " + N.o) + "&amp;body=" + encodeURIComponent("Nombre: " + d.nombre + "\nInstitución: " + d.institucion + "\nResultado: " + N.o + " (" + R.p + " de 100)\nHallazgos: " + datos.Hallazgos) + '">' + CORREO + "</a>.";
      }).then(function () { b.disabled = false; });
  }
  if (est.paso < 0) pasoSector(false); else if (est.paso >= areas().length) resultado(false); else pasoArea(false);
})();
