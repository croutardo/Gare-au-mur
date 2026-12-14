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
    dots.append((dist, '<circle class="gm-dot gm-%s" data-g="%d" cx="%.1f" cy="%.1f" r="%.1f" style="animation-delay:%dms"><title>%s</title></circle>'
                 % (country.lower(), gi, x, y, r, 250 + dist * 3.2, name.replace("&", "&amp;").replace("<", ""))))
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
    zones.append('<path class="gm-zone" data-g="%d" d="%s"></path>' % (gi, d))
    top = [n for _, _, n, _ in sorted(g, key=lambda t: -t[3])[:5]]
    info.append({"name": ORDER[gi], "n": len(g), "top": top})

rings = "".join(
    '<circle class="gm-ring" cx="%.1f" cy="%.1f" r="%.1f" style="animation-delay:%dms"></circle>'
    '<text class="gm-ring-t" x="%.1f" y="%.1f">%d km</text>' % (BASE[0], BASE[1], km * PX_PER_KM, i * 250, BASE[0], BASE[1] - km * PX_PER_KM - 5, km)
    for i, km in enumerate((200, 400, RADIUS_KM)))

svg = """<svg id="gm-map" viewBox="0 0 %d %d" role="img" aria-label="Carte des stations où nous pouvons intervenir : Alpes, Pyrénées, Jura, Vosges, Massif central, Suisse et Italie, depuis notre base de Chambéry">
<rect width="%d" height="%d" fill="#15181B"></rect>
<g>%s</g>
<g class="gm-zones">%s</g>
<g class="gm-rings">%s</g>
<g class="gm-dots">%s</g>
<g class="gm-base" transform="translate(%.1f %.1f)"><circle class="gm-pulse" r="9"></circle><circle class="gm-pulse gm-pulse2" r="9"></circle><circle r="6.5" fill="#C8102E" stroke="#FFFFFF" stroke-width="2.5"></circle></g>
<g class="gm-base-l" transform="translate(%.1f %.1f)"><rect x="-4" y="-15" width="106" height="24" rx="12" fill="#FFFFFF"></rect><text x="49" y="2" text-anchor="middle">Base : Chambéry</text></g>
</svg>""" % (W, H, W, H, "".join(land), "".join(zones), rings, "".join(d for _, d in dots),
             BASE[0], BASE[1], BASE[0] - 120, BASE[1] - 22)

total = len(dots)
legend = "".join(
    '<button type="button" class="gm-leg" data-g="%d"><span class="gm-sw gm-sw-%s"></span>%s<b>%d</b></button>'
    % (i, ("it" if i >= 7 else "ch" if i == 6 else "fr"), z["name"], z["n"]) for i, z in zip(sorted(groups), info))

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
<p class="gm-map-note">Carte indicative · chaque point est un domaine skiable</p>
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
.gm-leg:hover,.gm-leg.on{background:#2E2427;border-color:#E8A0AA}
.gm-sw{width:10px;height:10px;border-radius:50%}
.gm-sw-fr{background:#E8A0AA}.gm-sw-ch{background:#FFFFFF}.gm-sw-it{background:#7CC4E8}
.gm-tip{min-height:92px;padding:16px 18px;border-radius:12px;background:#24282C;display:flex;flex-direction:column;gap:6px;font-size:15px;line-height:1.5;color:#C9CCCF}
.gm-tip b{color:#FFFFFF;font-size:17px}
.gm-mapbox{position:relative}
#gm-map{width:100%;height:auto;display:block;border-radius:18px}
.gm-c{fill:#202427;stroke:#2E3337;stroke-width:.8}
.gm-c-on{fill:#2B3034;stroke:#5A6066;stroke-width:1}
.gm-zone{fill:#E8A0AA;fill-opacity:0;stroke:#E8A0AA;stroke-opacity:0;stroke-width:26;stroke-linejoin:round;cursor:pointer;transition:fill-opacity .3s,stroke-opacity .3s}
.gm-zone.on{fill-opacity:.14;stroke-opacity:.14}
.gm-dot{fill:#E8A0AA;transform-box:fill-box;transform-origin:center;transition:opacity .3s,fill .3s;pointer-events:none}
.gm-ch{fill:#FFFFFF}.gm-it{fill:#7CC4E8}
#gm-map.dim .gm-dot{opacity:.25}
#gm-map.dim .gm-dot.hi{opacity:1;fill:#FFD21E}
.gm-ring{fill:none;stroke:#F4F3EF;stroke-opacity:.22;stroke-width:1.2;stroke-dasharray:4 6}
.gm-ring-t{fill:#8A9096;font:500 12px Inter,sans-serif;text-anchor:middle}
.gm-pulse{fill:#C8102E;opacity:.5;transform-box:fill-box;transform-origin:center;animation:gmpulse 2.4s ease-out infinite}
.gm-pulse2{animation-delay:1.2s}
@keyframes gmpulse{0%{transform:scale(1);opacity:.55}100%{transform:scale(4.5);opacity:0}}
.gm-base-l text{font:600 12.5px Inter,sans-serif;fill:#1B1E21}
.gm-map-note{margin:10px 0 0;font-size:13px;color:#8A9096;text-align:right}
.gm-js #gm-map:not(.go) .gm-dot{opacity:0;transform:scale(0)}
.gm-js #gm-map:not(.go) .gm-ring{opacity:0}
.gm-js #gm-map.go .gm-dot{animation:gmpop .5s cubic-bezier(.3,1.6,.5,1) both}
.gm-js #gm-map.go .gm-ring{animation:gmring 1.2s ease-out both}
@keyframes gmpop{from{opacity:0;transform:scale(0)}to{opacity:1;transform:scale(1)}}
@keyframes gmring{from{opacity:0}to{opacity:1}}
@media (max-width:900px){.gm-zw{grid-template-columns:1fr}.gm-zones-sec{padding:64px 20px}}
@media (prefers-reduced-motion:reduce){.gm-pulse{animation:none;opacity:0}.gm-js #gm-map .gm-dot,.gm-js #gm-map .gm-ring{animation:none!important;opacity:1!important;transform:none!important}}
</style>
"""

JS = """<script>
(function () {
  var INFO = %s;
  var map = document.getElementById('gm-map'), tip = document.getElementById('gm-tip');
  var zones = map.querySelectorAll('.gm-zone'), dots = map.querySelectorAll('.gm-dot'), legs = document.querySelectorAll('.gm-leg');
  var locked = null, touch = window.matchMedia('(hover: none)').matches;
  if (touch) show(null);
  function show(g) {
    map.classList.toggle('dim', g !== null);
    zones.forEach(function (z) { z.classList.toggle('on', z.dataset.g === String(g)); });
    dots.forEach(function (d) { d.classList.toggle('hi', d.dataset.g === String(g)); });
    legs.forEach(function (l) { l.classList.toggle('on', l.dataset.g === String(g)); l.setAttribute('aria-pressed', l.dataset.g === String(g)); });
    if (g === null) { tip.innerHTML = '<b>' + (touch ? 'Touchez' : 'Survolez') + ' un massif</b><span>pour voir ses stations.</span>'; return; }
    var i = INFO[g];
    tip.innerHTML = '<b>' + i.name + ' · ' + i.n + ' domaine' + (i.n > 1 ? 's' : '') + '</b><span>' + i.top.join(', ') + (i.n > i.top.length ? '…' : '') + '</span>';
  }
  zones.forEach(function (z) {
    z.addEventListener('mouseenter', function () { if (locked === null) show(z.dataset.g); });
    z.addEventListener('mouseleave', function () { if (locked === null) show(null); });
    z.addEventListener('click', function () { locked = locked === z.dataset.g ? null : z.dataset.g; show(locked); });
  });
  legs.forEach(function (l) {
    l.addEventListener('mouseenter', function () { if (locked === null) show(l.dataset.g); });
    l.addEventListener('mouseleave', function () { if (locked === null) show(null); });
    l.addEventListener('click', function () { locked = locked === l.dataset.g ? null : l.dataset.g; show(locked); });
  });
  if (!('IntersectionObserver' in window) || window.matchMedia('(prefers-reduced-motion: reduce)').matches) { map.classList.add('go'); return; }
  document.documentElement.classList.add('gm-js');
  var io = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { map.classList.add('go'); io.disconnect(); } }, { threshold: 0.3 });
  io.observe(map);
})();
</script>
""" % json.dumps({str(i): z for i, z in zip(sorted(groups), info)}, ensure_ascii=False)

s, n = re.subn(r'<section id="zones".*?</section>', lambda m: section, s, count=1, flags=re.S)
assert n == 1
s = s.replace("</head>", CSS + "</head>", 1)
s = s.replace("</body>", JS + "</body>", 1)
open(dst, "w", encoding="utf-8").write(s)
print("stations sur la carte :", total, {z["name"]: z["n"] for z in info})
