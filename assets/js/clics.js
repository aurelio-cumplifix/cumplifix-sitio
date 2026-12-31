/* CUMPLIFIX, S.C. — conteo anónimo de clics.
   Suma uno a un contador (día, página, botón, sección y campaña). No usa cookies, no crea identificadores,
   no manda lo que se escribe en los formularios y no guarda la dirección IP. Respeta «No rastrear» y GPC.
   El mismo archivo se usa en cumplifix.com y agenda.cumplifix.com. */
(function () {
  "use strict";
  var h = location.hostname, real = /^((www|agenda|pui)\.)?cumplifix\.com$/.test(h);
  var local = h === "localhost" || h === "127.0.0.1";
  var q = new URLSearchParams(location.search);
  // Equipos de la firma: abrir la página con ?nocontar=1 (o =0 para volver a contar)
  try {
    if (q.get("nocontar") === "1") { localStorage.setItem("cfx-nocontar", "1"); alert("Listo: las visitas de este navegador ya no se cuentan en " + h + "."); }
    if (q.get("nocontar") === "0") { localStorage.removeItem("cfx-nocontar"); alert("Listo: este navegador vuelve a contarse en " + h + "."); }
    if (localStorage.getItem("cfx-nocontar") === "1") real = false;
  } catch (e) {}
  if (navigator.globalPrivacyControl || navigator.doNotTrack === "1") real = false;
  if (local) window.cfxRegistro = [];

  var limpia = function (v, n) { return String(v || "").toLowerCase().normalize("NFD").replace(/[^a-z0-9_.-]/g, "").slice(0, n); };
  var fuente = limpia(q.get("utm_source"), 40);
  try {
    if (fuente) sessionStorage.setItem("utm_source", sessionStorage.getItem("utm_source") || fuente);
    fuente = fuente || limpia(sessionStorage.getItem("utm_source"), 40);
  } catch (e) {}

  function contar(evento, zona) {
    var d = { e: evento, p: location.pathname.slice(0, 80), z: limpia(zona, 40), f: fuente };
    if (window.cfxRegistro) window.cfxRegistro.push(d);
    if (!real) return;
    try {
      fetch("https://app.cumplifix.com/publico/clic", {
        method: "POST", mode: "no-cors", credentials: "omit", keepalive: true, headers: { "Content-Type": "text/plain" }, body: JSON.stringify(d)
      }).catch(function () {});
    } catch (e) {}
  }
  window.cfxClic = contar;

  function tipo(a) {
    var u; try { u = new URL(a.href, location.href); } catch (e) { return ""; }
    if (a.dataset.clic) return limpia(a.dataset.clic, 40);
    if (u.protocol === "tel:") return "telefono";
    if (u.protocol === "mailto:") return "correo";
    if (/^(wa\.me|api\.whatsapp\.com)$/.test(u.hostname)) return "whatsapp";
    if (/^(docs\.google\.com|forms\.gle)$/.test(u.hostname)) return /MBQX7fNTViLhQo276/.test(u.pathname) ? "academia" : "red";
    if (/(^|\.)linkedin\.com$/.test(u.hostname)) return "linkedin";
    if (/(^|\.)facebook\.com$/.test(u.hostname)) return "facebook";
    if (u.hash === "#contacto") return "agenda-20";
    if (/\.pdf$/i.test(u.pathname)) return "pdf";
    if (/\.(ics|csv|xlsx)$/i.test(u.pathname) || u.protocol === "webcal:") return "calendario";
    if (u.hostname === "agenda.cumplifix.com" && h !== u.hostname) return "ir-agenda";
    if (u.hostname === "pui.cumplifix.com" && h !== u.hostname) return "ir-pui";
    if (u.hostname === "cumplifix.com" && h !== u.hostname && !local) return "ir-sitio";
    if (/^\/servicios\//.test(u.pathname)) return "servicio";
    if (/^\/autodiagnostico\//.test(u.pathname) && !/^\/autodiagnostico\//.test(location.pathname)) return "autodiagnostico";
    return "";
  }
  function zona(a) {
    if (a.closest(".nav")) return "menu";
    if (a.closest("footer")) return "pie";
    if (a.closest("[data-mbar]")) return "barra-movil";
    var s = a.closest("[data-origen]") || a.closest("section[id], [id].hero, main section[aria-labelledby]");
    return (s && (s.dataset.origen || s.id || s.getAttribute("aria-labelledby"))) || "flotante";
  }
  document.addEventListener("click", function (ev) {
    var a = ev.target.closest && ev.target.closest("a[href]");
    var t = a && tipo(a);
    if (t) contar(t, zona(a));
  }, true);
  contar("pagina", "");
})();
