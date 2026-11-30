(function () {
  "use strict";
  var root = document.body.getAttribute("data-root") || "";
  var INDEX = window.QB_INDEX || [];

  function store(k, v) { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) { return null; } }
  function esc(s) { return s.replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }

  /* ---------- theme ---------- */
  var themeBtn = document.getElementById("themeBtn");
  themeBtn && themeBtn.addEventListener("click", function () {
    var html = document.documentElement;
    var dark = html.dataset.theme ? html.dataset.theme === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;
    html.dataset.theme = dark ? "light" : "dark";
    store("qb-theme", html.dataset.theme);
  });

  /* ---------- mobile menu ---------- */
  var menuBtn = document.getElementById("menuBtn"), scrim = document.getElementById("scrim");
  function setNav(open) {
    document.body.classList.toggle("nav-open", open);
    menuBtn && menuBtn.setAttribute("aria-expanded", open ? "true" : "false");
    if (scrim) scrim.hidden = !open;
  }
  menuBtn && menuBtn.addEventListener("click", function () { setNav(!document.body.classList.contains("nav-open")); });
  scrim && scrim.addEventListener("click", function () { setNav(false); });

  /* ---------- random question ---------- */
  var randomBtn = document.getElementById("randomBtn");
  randomBtn && randomBtn.addEventListener("click", function () {
    if (!INDEX.length) return;
    location.href = root + INDEX[Math.floor(Math.random() * INDEX.length)].u;
  });

  /* ---------- open question from URL hash ---------- */
  function openHash() {
    if (!location.hash) return;
    var el = document.getElementById(decodeURIComponent(location.hash.slice(1)));
    if (el && el.tagName === "DETAILS") { el.open = true; el.scrollIntoView({ block: "start" }); }
  }
  window.addEventListener("hashchange", openHash);
  openHash();

  /* copy link on the # anchor */
  document.addEventListener("click", function (ev) {
    var a = ev.target.closest && ev.target.closest(".anchor");
    if (!a) return;
    ev.preventDefault(); ev.stopPropagation();
    var det = a.closest("details");
    history.replaceState(null, "", a.getAttribute("href"));
    if (det) det.open = true;
    var url = location.href;
    if (navigator.clipboard) navigator.clipboard.writeText(url).then(function () {
      var old = a.textContent; a.textContent = "✓ copied"; setTimeout(function () { a.textContent = old; }, 1200);
    }, function () {});
  });

  /* ---------- show / hide all answers ---------- */
  var toggle = document.getElementById("toggleAll");
  var qas = Array.prototype.slice.call(document.querySelectorAll(".qa"));
  function syncToggle() {
    if (!toggle) return;
    var allOpen = qas.length && qas.every(function (d) { return d.open || d.hidden; });
    toggle.textContent = allOpen ? "Hide all answers" : "Show all answers";
    toggle.setAttribute("aria-pressed", allOpen ? "true" : "false");
  }
  toggle && toggle.addEventListener("click", function () {
    var open = toggle.getAttribute("aria-pressed") !== "true";
    qas.forEach(function (d) { if (!d.hidden) d.open = open; });
    store("qb-answers", open ? "shown" : "hidden");     // remember the reader's choice
    syncToggle();
  });
  qas.forEach(function (d) { d.addEventListener("toggle", syncToggle); });
  // Answers are open by default; collapse them if the reader chose "Hide all answers" before.
  if (qas.length && store("qb-answers") === "hidden") {
    var target = location.hash ? decodeURIComponent(location.hash.slice(1)) : "";
    qas.forEach(function (d) { d.open = d.id === target; });
  }
  syncToggle();

  /* ---------- filter this page ---------- */
  var filter = document.getElementById("filterInput"), noMatch = document.getElementById("noMatch");
  filter && filter.addEventListener("input", function () {
    var terms = filter.value.toLowerCase().split(/\s+/).filter(Boolean), shown = 0;
    qas.forEach(function (d) {
      var text = d.textContent.toLowerCase();
      var ok = terms.every(function (t) { return text.indexOf(t) !== -1; });
      d.hidden = !ok; if (ok) shown++;
    });
    if (noMatch) noMatch.hidden = shown > 0;
    syncToggle();
  });

  /* ---------- site search ---------- */
  var input = document.getElementById("searchInput"), box = document.getElementById("searchResults");
  if (!input || !box) return;
  var lowered = INDEX.map(function (r) { return { q: r.q.toLowerCase(), t: r.t.toLowerCase(), c: r.c.toLowerCase() }; });
  var sel = -1;

  function highlight(text, terms) {
    var out = esc(text);
    terms.forEach(function (t) {
      if (t.length < 2) return;
      out = out.replace(new RegExp("(" + t.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + ")", "ig"), "<mark>$1</mark>");
    });
    return out;
  }
  function snippet(text, terms) {
    var low = text.toLowerCase(), pos = -1;
    terms.some(function (t) { pos = low.indexOf(t); return pos !== -1; });
    if (pos < 60) return text.slice(0, 160);
    return "…" + text.slice(pos - 50, pos + 110);
  }
  function search(q) {
    var terms = q.toLowerCase().split(/\s+/).filter(Boolean);
    if (!terms.length) return { items: [], terms: [] };
    var res = [];
    for (var i = 0; i < INDEX.length; i++) {
      var L = lowered[i], score = 0, ok = true;
      for (var j = 0; j < terms.length; j++) {
        var t = terms[j];
        if (L.q.indexOf(t) !== -1) score += L.q.indexOf(t) === 0 ? 12 : 8;
        else if (L.c.indexOf(t) !== -1) score += 4;
        else if (L.t.indexOf(t) !== -1) score += 1;
        else { ok = false; break; }
      }
      if (ok) {
        if (L.q.indexOf(q.toLowerCase()) !== -1) score += 10;
        res.push({ i: i, s: score - L.q.length / 200 });
      }
    }
    res.sort(function (a, b) { return b.s - a.s; });
    return { items: res.slice(0, 30).map(function (r) { return INDEX[r.i]; }), terms: terms };
  }
  function render() {
    var q = input.value.trim();
    sel = -1;
    if (!q) { box.hidden = true; box.innerHTML = ""; return; }
    var r = search(q);
    if (!r.items.length) {
      box.innerHTML = '<div class="r-empty">No questions match “' + esc(q) + '”.</div>';
    } else {
      box.innerHTML = r.items.map(function (it) {
        return '<a role="option" href="' + root + it.u + '"><div class="r-q">' + highlight(it.q, r.terms) +
          '</div><div class="r-c">' + esc(it.c) + '</div><div class="r-t">' + highlight(snippet(it.t, r.terms), r.terms) + "</div></a>";
      }).join("");
    }
    box.hidden = false;
  }
  function move(d) {
    var links = box.querySelectorAll("a");
    if (!links.length) return;
    if (sel >= 0) links[sel].classList.remove("sel");
    sel = (sel + d + links.length) % links.length;
    links[sel].classList.add("sel");
    links[sel].scrollIntoView({ block: "nearest" });
  }
  input.addEventListener("input", render);
  input.addEventListener("focus", function () { if (input.value.trim()) render(); });
  input.addEventListener("keydown", function (ev) {
    if (ev.key === "ArrowDown") { ev.preventDefault(); move(1); }
    else if (ev.key === "ArrowUp") { ev.preventDefault(); move(-1); }
    else if (ev.key === "Enter") {
      var links = box.querySelectorAll("a");
      var target = links[sel >= 0 ? sel : 0];
      if (target) { ev.preventDefault(); location.href = target.href; box.hidden = true; }
    } else if (ev.key === "Escape") { box.hidden = true; input.blur(); }
  });
  box.addEventListener("click", function () { box.hidden = true; });
  document.addEventListener("click", function (ev) { if (!ev.target.closest(".search")) box.hidden = true; });
  document.addEventListener("keydown", function (ev) {
    if (ev.key === "/" && document.activeElement !== input && !/INPUT|TEXTAREA/.test(document.activeElement.tagName)) {
      ev.preventDefault(); input.focus();
    }
  });
})();
