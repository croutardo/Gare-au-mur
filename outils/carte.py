"""Remplace la rubrique « zones » par une carte animée des stations.

Usage : python3 outils/carte.py <index.html> <index_sortie.html>

Données : outils/carte/stations.json (fait par outils/carte/build_data.py à partir des fichiers
de prospection France et Suisse, plus une liste de stations italiennes aux positions approximatives),
fond de carte Natural Earth 1:50m (paquet world-atlas, domaine public).
"""
import json
import math
import os
import re
import sys
from collections import defaultdict

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "carte")
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding="utf-8").read()

# --- projection ---------------------------------------------------------------
BASE_LON, BASE_LAT = 5.921, 45.566  # Chambéry
RADIUS_KM = 600  # rayon d'intervention affiché
_m = RADIUS_KM + 45
LAT0, LAT1 = BASE_LAT + _m / 111.0, BASE_LAT - _m / 111.0
COS = math.cos(math.radians(BASE_LAT))
LON0, LON1 = BASE_LON - _m / (111.0 * COS), BASE_LON + _m / (111.0 * COS)
K = 760 / ((LON1 - LON0) * COS)
W, H = 760, round((LAT0 - LAT1) * K)
PX_PER_KM = K / 111.0


def proj(lon, lat):
    return ((lon - LON0) * COS * K, (LAT0 - lat) * K)


# --- fond de carte (TopoJSON) -------------------------------------------------
topo = json.load(open(os.path.join(HERE, "countries-50m.json")))
sc, tr = topo["transform"]["scale"], topo["transform"]["translate"]
arcs = []
for a in topo["arcs"]:
    x = y = 0
    pts = []
    for dx, dy in a:
        x += dx; y += dy
        pts.append((x * sc[0] + tr[0], y * sc[1] + tr[1]))
    arcs.append(pts)


def ring(idx):
    out = []
    for i in idx:
        pts = arcs[i] if i >= 0 else arcs[~i][::-1]
        out.extend(pts if not out else pts[1:])
    return out


def path_of(geom):
    polys = geom["arcs"] if geom["type"] == "MultiPolygon" else [geom["arcs"]]
    d = []
    for poly in polys:
        for r in poly:
            pts = ring(r)
            lons = [p[0] for p in pts]; lats = [p[1] for p in pts]
            if max(lons) < LON0 - 3 or min(lons) > LON1 + 3 or max(lats) < LAT1 - 3 or min(lats) > LAT0 + 3:
                continue
            seg, last = [], None
            for lon, lat in pts:
                x, y = proj(lon, lat)
                if last and abs(x - last[0]) + abs(y - last[1]) < 1.2:
                    continue
                seg.append("%.1f %.1f" % (x, y)); last = (x, y)
            if len(seg) > 2:
                d.append("M" + " L".join(seg) + "Z")
    return "".join(d)


TARGET = {"250": "France", "756": "Suisse", "380": "Italie"}
land = []
for g in topo["objects"]["countries"]["geometries"]:
    d = path_of(g)
    if not d:
        continue
    cls = "gm-c gm-c-on" if g.get("id") in TARGET else "gm-c"
    land.append('<path class="%s" d="%s"></path>' % (cls, d))

# --- stations -----------------------------------------------------------------
pts = json.load(open(os.path.join(HERE, "stations.json")))
BASE = proj(BASE_LON, BASE_LAT)


def km_from_base(lat, lon):
    p1, p2 = math.radians(BASE_LAT), math.radians(lat)
    a = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lon - BASE_LON) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(a))

COLORS = ["#C8102E", "#F08C00", "#8A3FD1", "#2E8B57", "#74B816", "#A0522D", "#0B7285", "#1E6FD9", "#364FC7"]
ORDER = ["Alpes du Nord", "Alpes du Sud", "Pyrénées", "Jura", "Vosges", "Massif Central", "Suisse", "Alpes italiennes", "Apennins"]
groups = defaultdict(list)
dots = []
for name, lat, lon, reg, country, gares, score in pts:
    x, y = proj(lon, lat)
    if km_from_base(lat, lon) > RADIUS_KM:
        continue
    reg = "Apennins" if reg == "Apennins et îles" else reg
    gi = ORDER.index(reg) if reg in ORDER else 0
    groups[gi].append((x, y, name, score))
    dist = math.hypot(x - BASE[0], y - BASE[1])
    r = 2.6 if country == "IT" else min(5.2, 1.7 + math.sqrt(max(gares, 0)) * 0.55)
    dots.append((dist, '<circle class="gm-dot" data-g="%d" data-r="%.1f" data-n="%s" cx="%.1f" cy="%.1f" r="%.1f" fill="%s" style="animation-delay:%dms"></circle>'
                 % (gi, r, name.replace("&", "&amp;").replace('"', "&quot;").replace("<", ""), x, y, r, COLORS[gi], 250 + dist * 3.2)))
dots.sort()


def hull(p):
    p = sorted(set(p))
    if len(p) < 3:
        return p
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for q in p:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], q) <= 0: lo.pop()
        lo.append(q)
    for q in reversed(p):
        while len(up) >= 2 and cross(up[-2], up[-1], q) <= 0: up.pop()
        up.append(q)
    return lo[:-1] + up[:-1]


zones, info = [], []
for gi in sorted(groups):
    g = groups[gi]
    h = hull([(round(x, 1), round(y, 1)) for x, y, _, _ in g])
    if len(h) < 3:
        cx, cy = h[0]
        d = "M%.1f %.1fh0.1Z" % (cx, cy)
    else:
        d = "M" + " L".join("%.1f %.1f" % q for q in h) + "Z"
    zones.append('<path class="gm-zone" data-g="%d" d="%s" fill="%s" stroke="%s"></path>' % (gi, d, COLORS[gi], COLORS[gi]))
    top = [n for _, _, n, _ in sorted(g, key=lambda t: -t[3])[:5]]
    xs = [q[0] for q in g]; ys = [q[1] for q in g]
    info.append({"name": ORDER[gi], "n": len(g), "top": top, "box": [round(min(xs), 1), round(min(ys), 1), round(max(xs), 1), round(max(ys), 1)]})

R600 = RADIUS_KM * PX_PER_KM
rings = ('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="url(#gm-halo)"></circle>'
         '<circle class="gm-ring" cx="%.1f" cy="%.1f" r="%.1f"></circle>'
         '<text class="gm-ring-t" x="%.1f" y="%.1f">Rayon d’intervention · 600 km</text>'
         % (BASE[0], BASE[1], R600, BASE[0], BASE[1], R600, BASE[0], BASE[1] - R600 + 22))

svg = """<svg id="gm-map" viewBox="0 0 %d %d" role="img" aria-label="Carte des stations où nous pouvons intervenir : Alpes, Pyrénées, Jura, Vosges, Massif central, Suisse et Italie, depuis notre base de Chambéry">
<defs><radialGradient id="gm-halo"><stop offset="0" stop-color="#F2B400" stop-opacity=".22"></stop><stop offset="1" stop-color="#F2B400" stop-opacity=".04"></stop></radialGradient></defs>
<rect x="-2000" y="-2000" width="%d" height="%d" fill="#BFD9E8"></rect>
<g>%s</g>
<g class="gm-zones">%s</g>
<g class="gm-rings">%s</g>
<g class="gm-dots">%s</g>
<g class="gm-base" transform="translate(%.1f %.1f)"><circle class="gm-pulse" r="9"></circle><circle class="gm-pulse gm-pulse2" r="9"></circle><circle r="6.5" fill="#C8102E" stroke="#FFFFFF" stroke-width="2.5"></circle></g>
<g class="gm-base-l" transform="translate(%.1f %.1f)"><rect x="-4" y="-15" width="106" height="24" rx="12" fill="#1B1E21"></rect><text x="49" y="2" text-anchor="middle">Base : Chambéry</text></g>
</svg>""" % (W, H, W + 4000, H + 4000, "".join(land), "".join(zones), rings, "".join(d for _, d in dots),
             BASE[0], BASE[1], BASE[0] - 120, BASE[1] - 22)

total = len(dots)
legend = "".join(
    '<button type="button" class="gm-leg" data-g="%d"><span class="gm-sw" style="background:%s"></span>%s<b>%d</b></button>'
    % (i, COLORS[i], z["name"], z["n"]) for i, z in zip(sorted(groups), info))

section = """<section id="zones" class="gm-zones-sec">
<div class="gm-zw">
<div class="gm-zt">
<p class="gm-of-kicker">Zones d'intervention</p>
<h2>Partout où il y a des remontées, des Pyrénées aux Dolomites</h2>
<p>Une équipe mobile, basée à Chambéry, qui se déplace pour une gare comme pour un programme pluriannuel sur tout un domaine. France, Suisse et Italie : %d domaines skiables à moins de 600 km de notre base.</p>
<div class="gm-legend" role="group" aria-label="Massifs">%s</div>
<div class="gm-tip" id="gm-tip" aria-live="polite"><b>Survolez un massif</b><span>pour voir ses stations.</span></div>
</div>
<div class="gm-mapbox">%s
<div class="gm-zoom"><button type="button" data-z="in" aria-label="Zoomer">+</button><button type="button" data-z="out" aria-label="Dézoomer">−</button><button type="button" data-z="reset" aria-label="Vue d'ensemble">⤢</button></div>
<div class="gm-dot-tip" id="gm-dot-tip" hidden></div>
<p class="gm-map-note">Cliquez sur un massif pour zoomer · glissez pour vous déplacer · carte indicative</p>
</div>
</div>
</section>""" % (total, legend, svg)

CSS = """<style>
.gm-zones-sec{background:#1B1E21;color:#F4F3EF;padding:96px 32px;overflow:hidden}
.gm-zw{max-width:1240px;margin:0 auto;display:grid;grid-template-columns:minmax(0,4fr) minmax(0,7fr);gap:48px;align-items:center}
.gm-zt{display:flex;flex-direction:column;gap:18px}
.gm-zt h2{margin:0}
.gm-zt>p{margin:0;font-size:18px;line-height:1.6;color:#C9CCCF}
.gm-legend{display:flex;flex-wrap:wrap;gap:8px}
.gm-leg{display:inline-flex;align-items:center;gap:8px;padding:8px 12px;border-radius:999px;border:1px solid #3A3F44;background:transparent;color:#F4F3EF;font:500 14px Inter,sans-serif;cursor:pointer;transition:background .2s,border-color .2s}
.gm-leg b{font-weight:600;color:#A9AEB2}
.gm-leg:hover,.gm-leg.on{background:#2A2E32;border-color:#F4F3EF}
.gm-sw{width:11px;height:11px;border-radius:50%;box-shadow:0 0 0 2px rgba(255,255,255,.15)}
.gm-tip{min-height:92px;padding:16px 18px;border-radius:12px;background:#24282C;display:flex;flex-direction:column;gap:6px;font-size:15px;line-height:1.5;color:#C9CCCF}
.gm-tip b{color:#FFFFFF;font-size:17px}
.gm-mapbox{position:relative;border-radius:18px;overflow:hidden;box-shadow:0 20px 50px rgba(0,0,0,.35)}
#gm-map{width:100%;height:auto;display:block;cursor:grab;touch-action:none;background:#BFD9E8}
#gm-map.drag{cursor:grabbing}
.gm-c{fill:#EDE8DE;stroke:#FFFFFF;stroke-width:1;vector-effect:non-scaling-stroke}
.gm-c-on{fill:#F9F6EF;stroke:#B9B0A0;stroke-width:1.2}
.gm-zone{fill-opacity:.10;stroke-opacity:.10;stroke-width:24;stroke-linejoin:round;cursor:pointer;transition:fill-opacity .3s,stroke-opacity .3s}
.gm-zone:hover,.gm-zone.on{fill-opacity:.26;stroke-opacity:.26}
.gm-dot{stroke:#FFFFFF;stroke-width:1;vector-effect:non-scaling-stroke;transform-box:fill-box;transform-origin:center;transition:opacity .3s}
#gm-map.dim .gm-dot:not(.hi){animation:none;opacity:.18}
#gm-map.dim .gm-dot.hi{opacity:1}
.gm-ring{fill:none;stroke:#F2B400;stroke-opacity:.7;stroke-width:1.6;vector-effect:non-scaling-stroke}
.gm-ring-t{fill:#8A6A00;font:600 13px Inter,sans-serif;text-anchor:middle}
.gm-pulse{fill:#C8102E;opacity:.5;transform-box:fill-box;transform-origin:center;animation:gmpulse 2.4s ease-out infinite}
.gm-pulse2{animation-delay:1.2s}
@keyframes gmpulse{0%{transform:scale(1);opacity:.55}100%{transform:scale(4.5);opacity:0}}
.gm-base-l text{font:600 12.5px Inter,sans-serif;fill:#FFFFFF}
.gm-zoom{position:absolute;right:14px;top:14px;display:flex;flex-direction:column;gap:6px}
.gm-zoom button{width:40px;height:40px;border-radius:10px;border:none;background:#FFFFFF;color:#1B1E21;font:600 20px Inter,sans-serif;cursor:pointer;box-shadow:0 4px 12px rgba(0,0,0,.18)}
.gm-zoom button:hover{background:#F4F3EF}
.gm-dot-tip{position:absolute;pointer-events:none;transform:translate(-50%,-130%);background:#1B1E21;color:#FFFFFF;font:600 13px Inter,sans-serif;padding:6px 10px;border-radius:8px;white-space:nowrap}
.gm-map-note{position:absolute;left:14px;bottom:10px;margin:0;font-size:12px;color:#4A5056;background:rgba(255,255,255,.75);padding:4px 10px;border-radius:999px}
.gm-js #gm-map:not(.go) .gm-dot{opacity:0;transform:scale(0)}
.gm-js #gm-map.go .gm-dot{animation:gmpop .5s cubic-bezier(.3,1.6,.5,1) both}
@keyframes gmpop{from{opacity:0;transform:scale(0)}to{opacity:1;transform:scale(1)}}
@media (max-width:900px){.gm-zw{grid-template-columns:1fr}.gm-zones-sec{padding:64px 20px}.gm-map-note{font-size:11px}}
@media (prefers-reduced-motion:reduce){.gm-pulse{animation:none;opacity:0}.gm-js #gm-map .gm-dot{animation:none!important;opacity:1!important;transform:none!important}}
</style>
"""

JS = """<script>
(function () {
  var INFO = %s, W = %d, H = %d;
  var map = document.getElementById('gm-map'), tip = document.getElementById('gm-tip'), dtip = document.getElementById('gm-dot-tip');
  var zones = map.querySelectorAll('.gm-zone'), dots = map.querySelectorAll('.gm-dot'), legs = document.querySelectorAll('.gm-leg');
  var base = map.querySelector('.gm-base'), baseL = map.querySelector('.gm-base-l'), BX = %.1f, BY = %.1f;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var locked = null, touch = window.matchMedia('(hover: none)').matches;
  // --- zoom ---
  var vb = { x: 0, y: 0, w: W, h: H }, anim = null;
  function apply() {
    map.setAttribute('viewBox', vb.x.toFixed(1) + ' ' + vb.y.toFixed(1) + ' ' + vb.w.toFixed(1) + ' ' + vb.h.toFixed(1));
    var k = W / vb.w, f = 1 / Math.pow(k, 0.6);
    dots.forEach(function (d) { d.setAttribute('r', (+d.dataset.r * f).toFixed(2)); });
    var sb = 1 / Math.pow(k, 0.85);
    base.setAttribute('transform', 'translate(' + BX + ' ' + BY + ') scale(' + sb.toFixed(3) + ')');
    baseL.setAttribute('transform', 'translate(' + (BX - 120 * sb).toFixed(1) + ' ' + (BY - 22 * sb).toFixed(1) + ') scale(' + sb.toFixed(3) + ')');
  }
  function clamp(v) {
    v.w = Math.max(W / 8, Math.min(W, v.w)); v.h = v.w * H / W;
    v.x = Math.max(0, Math.min(W - v.w, v.x)); v.y = Math.max(0, Math.min(H - v.h, v.y)); return v;
  }
  function go(t) {
    t = clamp(t); if (anim) cancelAnimationFrame(anim);
    if (reduce) { vb = t; apply(); return; }
    var f0 = { x: vb.x, y: vb.y, w: vb.w, h: vb.h }, t0 = performance.now();
    (function step(now) { var k = Math.min(1, (now - t0) / 600), e = 1 - Math.pow(1 - k, 3);
      ['x', 'y', 'w', 'h'].forEach(function (p) { vb[p] = f0[p] + (t[p] - f0[p]) * e; }); apply();
      if (k < 1) anim = requestAnimationFrame(step); })(t0);
  }
  function zoomAt(cx, cy, factor) { var w = vb.w / factor; go({ x: cx - (cx - vb.x) * w / vb.w, y: cy - (cy - vb.y) * w / vb.w, w: w, h: w * H / W }); }
  function toSvg(ev) { var r = map.getBoundingClientRect(); return { x: vb.x + (ev.clientX - r.left) / r.width * vb.w, y: vb.y + (ev.clientY - r.top) / r.height * vb.h }; }
  function zoomGroup(g) {
    var b = INFO[g].box, m = 40, w = Math.max(b[2] - b[0] + 2 * m, (b[3] - b[1] + 2 * m) * W / H, W / 6);
    go({ x: (b[0] + b[2]) / 2 - w / 2, y: (b[1] + b[3]) / 2 - w * H / W / 2, w: w, h: w * H / W });
  }
  document.querySelectorAll('.gm-zoom button').forEach(function (b) {
    b.addEventListener('click', function () {
      if (b.dataset.z === 'reset') { locked = null; show(null); go({ x: 0, y: 0, w: W, h: H }); }
      else zoomAt(vb.x + vb.w / 2, vb.y + vb.h / 2, b.dataset.z === 'in' ? 1.6 : 1 / 1.6);
    });
  });
  map.addEventListener('dblclick', function (e) { var p = toSvg(e); zoomAt(p.x, p.y, 1.8); });
  map.addEventListener('wheel', function (e) { if (!e.ctrlKey && !e.metaKey) return; e.preventDefault(); var p = toSvg(e); zoomAt(p.x, p.y, e.deltaY < 0 ? 1.3 : 1 / 1.3); }, { passive: false });
  // glisser / pincer
  var ptrs = {}, start = null, moved = false;
  map.addEventListener('pointerdown', function (e) { ptrs[e.pointerId] = e; moved = false; start = { vb: { x: vb.x, y: vb.y, w: vb.w, h: vb.h }, ptrs: JSON.parse(JSON.stringify(Object.keys(ptrs).map(function (k) { return { x: ptrs[k].clientX, y: ptrs[k].clientY }; }))) }; });
  window.addEventListener('pointermove', function (e) {
    if (!ptrs[e.pointerId] || !start) return; ptrs[e.pointerId] = e;
    var r = map.getBoundingClientRect(), list = Object.keys(ptrs).map(function (k) { return { x: ptrs[k].clientX, y: ptrs[k].clientY }; });
    if (list.length === 1 && start.ptrs.length === 1) {
      var dx = (list[0].x - start.ptrs[0].x) / r.width * start.vb.w, dy = (list[0].y - start.ptrs[0].y) / r.height * start.vb.h;
      if (Math.abs(dx) + Math.abs(dy) > 2) { moved = true; map.classList.add('drag'); }
      vb = clamp({ x: start.vb.x - dx, y: start.vb.y - dy, w: start.vb.w, h: start.vb.h }); apply();
    } else if (list.length === 2 && start.ptrs.length === 2) {
      moved = true;
      var d0 = Math.hypot(start.ptrs[0].x - start.ptrs[1].x, start.ptrs[0].y - start.ptrs[1].y), d1 = Math.hypot(list[0].x - list[1].x, list[0].y - list[1].y);
      var w = start.vb.w * d0 / Math.max(d1, 1), mx = ((start.ptrs[0].x + start.ptrs[1].x) / 2 - r.left) / r.width, my = ((start.ptrs[0].y + start.ptrs[1].y) / 2 - r.top) / r.height;
      var cx = start.vb.x + mx * start.vb.w, cy = start.vb.y + my * start.vb.h;
      vb = clamp({ x: cx - mx * w, y: cy - my * w * H / W, w: w, h: w * H / W }); apply();
    }
  });
  function up(e) { delete ptrs[e.pointerId]; start = Object.keys(ptrs).length ? { vb: { x: vb.x, y: vb.y, w: vb.w, h: vb.h }, ptrs: Object.keys(ptrs).map(function (k) { return { x: ptrs[k].clientX, y: ptrs[k].clientY }; }) } : null; map.classList.remove('drag'); }
  window.addEventListener('pointerup', up); window.addEventListener('pointercancel', up);
  map.addEventListener('click', function (e) { if (!moved && e.target.classList && e.target.classList.contains('gm-dot')) pick(e.target.dataset.g); });
  // --- massifs ---
  function show(g) {
    map.classList.toggle('dim', g !== null);
    zones.forEach(function (z) { z.classList.toggle('on', z.dataset.g === String(g)); });
    dots.forEach(function (d) { d.classList.toggle('hi', d.dataset.g === String(g)); });
    legs.forEach(function (l) { l.classList.toggle('on', l.dataset.g === String(g)); l.setAttribute('aria-pressed', l.dataset.g === String(g)); });
    if (g === null) { tip.innerHTML = '<b>' + (touch ? 'Touchez' : 'Cliquez sur') + ' un massif</b><span>pour zoomer et voir ses stations.</span>'; return; }
    var i = INFO[g];
    tip.innerHTML = '<b>' + i.name + ' · ' + i.n + ' domaine' + (i.n > 1 ? 's' : '') + '</b><span>' + i.top.join(', ') + (i.n > i.top.length ? '…' : '') + '</span>';
  }
  function pick(g) { locked = locked === g ? null : g; show(locked); if (locked === null) go({ x: 0, y: 0, w: W, h: H }); else zoomGroup(locked); }
  zones.forEach(function (z) {
    z.addEventListener('mouseenter', function () { if (locked === null) show(z.dataset.g); });
    z.addEventListener('mouseleave', function () { if (locked === null) show(null); });
    z.addEventListener('click', function () { if (!moved) pick(z.dataset.g); });
  });
  legs.forEach(function (l) {
    l.addEventListener('mouseenter', function () { if (locked === null) show(l.dataset.g); });
    l.addEventListener('mouseleave', function () { if (locked === null) show(null); });
    l.addEventListener('click', function () { pick(l.dataset.g); });
  });
  // nom de la station au survol d'un point
  map.addEventListener('mousemove', function (e) {
    var t = e.target; if (!t.classList || !t.classList.contains('gm-dot')) { dtip.hidden = true; return; }
    var r = map.parentNode.getBoundingClientRect(); dtip.textContent = t.dataset.n; dtip.hidden = false;
    dtip.style.left = (e.clientX - r.left) + 'px'; dtip.style.top = (e.clientY - r.top) + 'px';
  });
  map.addEventListener('mouseleave', function () { dtip.hidden = true; });
  show(null); apply();
  if (!('IntersectionObserver' in window) || reduce) { map.classList.add('go'); return; }
  document.documentElement.classList.add('gm-js');
  var io = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { map.classList.add('go'); io.disconnect(); } }, { threshold: 0.3 });
  io.observe(map);
})();
</script>
""" % (json.dumps({str(i): z for i, z in zip(sorted(groups), info)}, ensure_ascii=False), W, H, BASE[0], BASE[1])

s, n = re.subn(r'<section id="zones".*?</section>', lambda m: section, s, count=1, flags=re.S)
assert n == 1
s = s.replace("</head>", CSS + "</head>", 1)
s = s.replace("</body>", JS + "</body>", 1)
open(dst, "w", encoding="utf-8").write(s)
print("stations sur la carte :", total, {z["name"]: z["n"] for z in info})
