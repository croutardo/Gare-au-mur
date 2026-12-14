"""Aperçu « site dynamique » : ajoute animations et mise en page modernisée à public/index.html.

Usage : python3 outils/dynamique.py public/index.html <dossier_sortie>

Ne modifie pas public/ : écrit une copie dans <dossier_sortie> (index.html, devis.html, images/).
- En-tête : la gare se repeint au fil du défilement, un cordiste descend sur sa corde.
- Comparateur avant/après à curseur en tête des réalisations (images/compare-*.jpg).
- Apparitions en douceur au défilement, menu fixe transparent, typographie agrandie,
  photos en pleine largeur.
- Tout est coupé si l'appareil demande moins d'animations (prefers-reduced-motion).
"""
import os
import re
import shutil
import sys

src, out_dir = sys.argv[1], sys.argv[2]
s = open(src, encoding="utf-8").read()
src_dir = os.path.dirname(os.path.abspath(src))
os.makedirs(out_dir, exist_ok=True)


def one(pattern, repl, text, flags=re.S):
    new, n = re.subn(pattern, repl, text, flags=flags)
    assert n == 1, (pattern, n)
    return new


CSS = """<style>
html{scroll-behavior:smooth}
html,body{overflow-x:clip}
h1{font-size:clamp(40px,4.3vw,62px)!important;letter-spacing:-1.2px;line-height:1.02!important}
h2{font-size:clamp(32px,4vw,54px)!important;letter-spacing:-0.8px;line-height:1.05!important}
section p{font-size:max(1em,17px)}
/* menu fixe et transparent */
.gm-header{position:fixed!important;top:0;left:0;right:0;z-index:50;background:transparent!important;transition:background .35s,box-shadow .35s,backdrop-filter .35s}
.gm-header.solid{background:rgba(27,30,33,.82)!important;backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);box-shadow:0 1px 0 rgba(255,255,255,.08)}
.gm-header nav a{position:relative}
.gm-header nav a:not([href="devis.html"])::after{content:"";position:absolute;left:0;right:0;bottom:-4px;height:2px;background:#E8A0AA;transform:scaleX(0);transform-origin:left;transition:transform .25s}
.gm-header nav a:hover::after{transform:scaleX(1)}
/* en-tête animé */
#gm-hero-wrap{position:relative}
#gm-hero{position:relative;padding-top:110px!important;padding-bottom:84px!important;min-height:100vh;box-sizing:border-box;display:flex;align-items:center}
#gm-hero>div{width:100%}
#gm-hero>div>div:last-child{flex:1.35 1 560px!important}
#offre div[style*="grid-template-columns"]{grid-template-columns:repeat(auto-fit,minmax(200px,1fr))!important}
.gm-sticky #gm-hero{position:sticky;top:0}
#gm-hero-wrap:not(.gm-sticky) .gm-hint{display:none}
.gm-progress{display:flex;align-items:center;gap:12px;font-size:14px;color:#C9CCCF}
.gm-bar{flex:1;height:4px;border-radius:2px;background:#3A3F44;overflow:hidden}
.gm-bar i{display:block;height:100%;width:0;background:linear-gradient(90deg,#E8A0AA,#C8102E)}
.gm-hint{display:inline-flex;align-items:center;gap:8px;font-size:13px;letter-spacing:1.5px;text-transform:uppercase;color:#A9AEB2}
.gm-hint b{display:inline-block;width:18px;height:28px;border:2px solid #A9AEB2;border-radius:10px;position:relative}
.gm-hint b::after{content:"";position:absolute;left:50%;top:5px;width:3px;height:6px;margin-left:-1.5px;border-radius:2px;background:#A9AEB2;animation:gmwheel 1.6s infinite}
@keyframes gmwheel{0%{opacity:0;transform:translateY(0)}30%{opacity:1}100%{opacity:0;transform:translateY(9px)}}
/* boutons */
a[href="devis.html"],a[href="#couleurs"]{border-radius:999px!important;transition:transform .2s,box-shadow .2s,background .2s}
a[href="devis.html"]:hover{transform:translateY(-2px);box-shadow:0 10px 24px rgba(200,16,46,.35)}
/* chiffres clés */
.gm-stats{background:#121416;color:#F4F3EF;padding:56px 32px}
.gm-stats>div{max-width:1200px;margin:0 auto;display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:28px}
.gm-stat b{display:block;font-family:'Space Grotesk',sans-serif;font-size:clamp(40px,5vw,64px);line-height:1;color:#FFFFFF;font-variant-numeric:tabular-nums}
.gm-stat span{display:block;margin-top:10px;font-size:15px;line-height:1.45;color:#A9AEB2}
/* cartes */
#offre div[style*="border-radius: 8px; padding: 28px"]{transition:transform .25s,box-shadow .25s}
#offre div[style*="border-radius: 8px; padding: 28px"]:hover{transform:translateY(-4px);box-shadow:0 14px 30px rgba(27,30,33,.12)}
/* réalisations pleine largeur */
#realisations div[style*="display: grid"]{width:100vw;margin-left:calc(50% - 50vw);gap:6px!important}
#realisations figure{position:relative;overflow:hidden}
#realisations figure img{border-radius:0!important;transition:transform .8s cubic-bezier(.2,.7,.2,1)}
#realisations figure:hover img{transform:scale(1.045)}
#realisations figcaption{position:absolute;left:0;right:0;bottom:0;padding:48px 18px 16px;color:#FFFFFF!important;font-size:15px!important;background:linear-gradient(transparent,rgba(0,0,0,.7))}
/* comparateur */
.gm-compare{width:100vw;margin-left:calc(50% - 50vw);position:relative;aspect-ratio:16/10;max-height:86vh;overflow:hidden;background:#1B1E21;user-select:none;touch-action:pan-y}
.gm-compare img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block;pointer-events:none}
.gm-compare .gm-avant{clip-path:inset(0 calc(100% - var(--p,50%)) 0 0)}
.gm-line{position:absolute;top:0;bottom:0;left:var(--p,50%);width:3px;margin-left:-1.5px;background:#FFFFFF;pointer-events:none;box-shadow:0 0 12px rgba(0,0,0,.4)}
.gm-knob{position:absolute;top:50%;left:var(--p,50%);width:56px;height:56px;margin:-28px 0 0 -28px;border-radius:50%;background:#FFFFFF;box-shadow:0 6px 18px rgba(0,0,0,.35);display:flex;align-items:center;justify-content:center;pointer-events:none;color:#1B1E21;font-weight:700;font-size:20px}
.gm-tag{position:absolute;top:18px;padding:6px 12px;border-radius:999px;background:rgba(27,30,33,.75);color:#FFFFFF;font-size:13px;font-weight:600;letter-spacing:1px;text-transform:uppercase;pointer-events:none}
.gm-compare input{position:absolute;inset:0;width:100%;height:100%;opacity:0;cursor:ew-resize;margin:0}
.gm-compare input:focus-visible~.gm-knob{outline:3px solid #E8A0AA;outline-offset:3px}
.gm-compare-cap{margin:0;font-size:15px;color:#4A5056}
/* apparitions */
.gm-js .rv{opacity:0;transform:translateY(28px);transition:opacity .8s cubic-bezier(.2,.7,.2,1),transform .8s cubic-bezier(.2,.7,.2,1)}
.gm-js .rv.in{opacity:1;transform:none}
@media (max-width:800px){.gm-header{position:absolute!important}#gm-hero{padding-top:215px!important;min-height:0}}
@media (max-width:600px){h1{font-size:40px!important}h2{font-size:32px!important}.gm-knob{width:44px;height:44px;margin:-22px 0 0 -22px}}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}.gm-js .rv{opacity:1;transform:none;transition:none}.gm-hint b::after{animation:none}#realisations figure img{transition:none}}
</style>
"""

STATS = """<section class="gm-stats" aria-label="Chiffres clés">
<div>
<div class="gm-stat rv"><b data-count="1958" data-sep=" ">1 958</b><span>gares de remontées mécaniques recensées en France</span></div>
<div class="gm-stat rv"><b data-count="43" data-suffix=" %">43 %</b><span>ont plus de 25 ans : l'âge où capots et peintures lâchent</span></div>
<div class="gm-stat rv"><b data-count="15" data-prefix="10 à ">10 à 15</b><span>jours de chantier par gare, entre deux saisons</span></div>
<div class="gm-stat rv"><b data-count="0">0</b><span>échafaudage : tout se fait sur cordes</span></div>
</div>
</section>
"""

COMPARE = """<div class="gm-compare rv" style="--p:50%">
<img src="images/compare-apres.jpg" alt="Après : gare de télésiège repeinte en noir à filet blanc, trompettes rouges">
<img class="gm-avant" src="images/compare-avant.jpg" alt="Avant : la même gare, capot blanc et brun défraîchi">
<span class="gm-tag" style="left:18px">Avant</span>
<span class="gm-tag" style="right:18px">Après</span>
<input type="range" min="0" max="100" value="50" aria-label="Glisser pour comparer avant et après">
<div class="gm-line"></div>
<div class="gm-knob" aria-hidden="true">⇆</div>
</div>
<p class="gm-compare-cap rv">Glissez pour comparer. Gare de télésiège débrayable, septembre 2026 : capot blanc et brun repris en noir, filet blanc et trompettes rouges.</p>
"""

JS = r"""<script>
(function () {
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  document.documentElement.classList.add('gm-js');

  // Menu fixe : transparent sur l'en-tête, opaque ensuite
  var header = document.querySelector('header');
  header.classList.add('gm-header');
  function onHeader() { header.classList.toggle('solid', window.scrollY > 40); }

  // En-tête animé : calque « après » révélé de haut en bas, cordiste au bord de la peinture
  var svg = document.getElementById('hero-svg');
  var NS = 'http://www.w3.org/2000/svg';
  var after = document.createElementNS(NS, 'g');
  Array.prototype.forEach.call(svg.children, function (c) {
    if (c.tagName.toLowerCase() === 'defs') return;
    var k = c.cloneNode(true);
    if (k.classList && k.classList.contains('before')) return;
    after.appendChild(k);
  });
  after.querySelectorAll('.before').forEach(function (b) { b.remove(); });
  after.querySelectorAll('[data-c-fill],[data-c-stroke]').forEach(function (e) { e.removeAttribute('data-c-fill'); e.removeAttribute('data-c-stroke'); });
  document.getElementById('btn-avant').click();
  svg.querySelectorAll('[data-c-fill],[data-c-stroke]').forEach(function (e) { e.removeAttribute('data-c-fill'); e.removeAttribute('data-c-stroke'); });
  svg.querySelectorAll('.before').forEach(function (b) { b.classList.remove('before'); b.style.display = ''; });
  var defs = svg.querySelector('defs');
  defs.insertAdjacentHTML('beforeend', '<clipPath id="gm-reveal"><rect id="gm-reveal-r" x="0" y="0" width="800" height="0"></rect></clipPath>');
  after.setAttribute('clip-path', 'url(#gm-reveal)');
  svg.appendChild(after);
  svg.insertAdjacentHTML('beforeend',
    '<g id="gm-rope"><line id="gm-rope1" x1="0" y1="0" x2="0" y2="0" stroke="#F2B400" stroke-width="2.2"></line><line id="gm-rope2" x1="0" y1="0" x2="0" y2="0" stroke="#F06A23" stroke-width="1.6"></line></g>' +
    '<g id="gm-man">' +
      '<path d="M-3 -40 L-3 -22" stroke="#1B1E21" stroke-width="2"/>' +
      '<rect x="-7" y="-24" width="14" height="20" rx="4" fill="#C8102E"/>' +
      '<path d="M-7 -12 L7 -12" stroke="#1B1E21" stroke-width="3"/>' +
      '<path d="M-4 -4 L-8 12 M4 -4 L2 13" stroke="#1B1E21" stroke-width="4" stroke-linecap="round"/>' +
      '<circle cx="0" cy="-30" r="6" fill="#F4F3EF"/><path d="M-7 -31 A7 7 0 0 1 7 -31 Z" fill="#F2B400"/>' +
      '<path d="M5 -20 L16 -14 L22 -14" stroke="#1B1E21" stroke-width="3" stroke-linecap="round" fill="none"/>' +
      '<rect x="18" y="-18" width="10" height="5" rx="1" fill="#3B3F43"/>' +
      '<g id="gm-spray" opacity="0"><circle cx="34" cy="-16" r="2" fill="#FFFFFF" opacity=".7"/><circle cx="40" cy="-19" r="1.6" fill="#FFFFFF" opacity=".55"/><circle cx="40" cy="-13" r="1.6" fill="#FFFFFF" opacity=".55"/><circle cx="46" cy="-16" r="1.3" fill="#FFFFFF" opacity=".4"/></g>' +
    '</g>');
  svg.setAttribute('aria-label', "Une gare de télésiège défraîchie, repeinte par un cordiste au fil du défilement");
  var rect = document.getElementById('gm-reveal-r'), man = document.getElementById('gm-man'), spray = document.getElementById('gm-spray');
  var r1 = document.getElementById('gm-rope1'), r2 = document.getElementById('gm-rope2');
  var bar = document.getElementById('gm-bar'), pct = document.getElementById('gm-pct');
  function draw(t) {
    t = Math.max(0, Math.min(1, t));
    var y = 96 + t * 248;
    rect.setAttribute('height', y.toFixed(1));
    var x = 415 + Math.sin(t * Math.PI * 5) * 190;
    var hide = t >= 1 || t <= 0;
    man.setAttribute('transform', 'translate(' + (x - 26).toFixed(1) + ' ' + (y + 10).toFixed(1) + ') scale(1.7)');
    man.style.display = hide ? 'none' : '';
    [r1, r2].forEach(function (r, i) { r.setAttribute('x1', x - 31 + i * 4); r.setAttribute('x2', x - 31 + i * 4); r.setAttribute('y2', hide ? 0 : y - 58); });
    spray.setAttribute('opacity', hide ? 0 : 1);
    bar.style.width = (t * 100).toFixed(1) + '%';
    var h = document.getElementById('gm-hint'); if (h) h.style.opacity = t > 0.04 ? 0 : 1;
    pct.textContent = t >= 1 ? 'Gare repeinte' : (t <= 0 ? 'Avant rénovation' : 'Peinture en cours : ' + Math.round(t * 100) + ' %');
  }
  var wrap = document.getElementById('gm-hero-wrap');
  var sticky = !reduce && window.innerWidth >= 900 && window.innerHeight >= 560;
  if (sticky) { wrap.classList.add('gm-sticky'); wrap.style.height = '220vh'; }
  var autoT = null;
  function heroProgress() {
    if (reduce) return 1;
    if (sticky) { var r = wrap.getBoundingClientRect(); return -r.top / Math.max(1, r.height - window.innerHeight); }
    return autoT === null ? 0 : autoT;
  }
  if (!sticky && !reduce) {  // petit écran : la peinture se fait toute seule quand la gare apparaît
    var io0 = new IntersectionObserver(function (es) {
      if (!es[0].isIntersecting || autoT !== null) return;
      var t0 = performance.now(); autoT = 0;
      (function step(now) { autoT = Math.min(1, (now - t0) / 3800); draw(autoT); if (autoT < 1) requestAnimationFrame(step); })(t0);
    }, { threshold: 0.6 });
    io0.observe(svg);
  }

  // Comparateur avant/après
  document.querySelectorAll('.gm-compare').forEach(function (c) {
    var input = c.querySelector('input');
    function set() { c.style.setProperty('--p', input.value + '%'); }
    input.addEventListener('input', set); set();
    if (!reduce) {  // invite au glissement la première fois qu'il apparaît
      var io1 = new IntersectionObserver(function (es) {
        if (!es[0].isIntersecting) return; io1.disconnect();
        var t0 = performance.now();
        (function step(now) { if (c.dataset.touched) return; var k = Math.min(1, (now - t0) / 1600); input.value = 50 + Math.sin(k * Math.PI * 2) * 18 * (1 - k); set(); if (k < 1) requestAnimationFrame(step); })(t0);
      }, { threshold: 0.5 });
      io1.observe(c);
      input.addEventListener('pointerdown', function () { c.dataset.touched = '1'; });
    }
  });

  // Apparitions au défilement
  var targets = document.querySelectorAll('section:not(#gm-hero) h2, section:not(#gm-hero) h2 + p, #offre div[style*="padding: 28px"], #realisations figure, #methode li, #methode ol > *, #histoire p, #zones p, #contact form, .rv');
  targets.forEach(function (el, i) {
    el.classList.add('rv');
    var sib = el.parentElement ? Array.prototype.indexOf.call(el.parentElement.children, el) : 0;
    el.style.transitionDelay = Math.min(sib, 6) * 70 + 'ms';
  });
  function count(el) {
    var n = +el.dataset.count, pre = el.dataset.prefix || '', suf = el.dataset.suffix || '', sep = el.dataset.sep;
    var fmt = function (v) { var s = String(Math.round(v)); if (sep) s = s.replace(/\B(?=(\d{3})+(?!\d))/g, sep); return pre + s + suf; };
    if (reduce || n === 0) { el.textContent = fmt(n); return; }
    var t0 = performance.now();
    (function step(now) { var k = Math.min(1, (now - t0) / 1400); el.textContent = fmt(n * (1 - Math.pow(1 - k, 3))); if (k < 1) requestAnimationFrame(step); })(t0);
  }
  if (reduce) { targets.forEach(function (el) { el.classList.add('in'); }); }
  else {
    document.querySelectorAll('[data-count]').forEach(function (el) { el.textContent = (el.dataset.prefix || '') + '0' + (el.dataset.suffix || ''); });
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return;
        e.target.classList.add('in'); io.unobserve(e.target);
        e.target.querySelectorAll('[data-count]').forEach(count);
      });
    }, { threshold: 0.15, rootMargin: '0px 0px -8% 0px' });
    targets.forEach(function (el) { io.observe(el); });
  }

  var ticking = false;
  function onScroll() { if (ticking) return; ticking = true; requestAnimationFrame(function () { ticking = false; onHeader(); if (sticky || reduce) draw(heroProgress()); }); }
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', onScroll);
  onHeader(); draw(heroProgress());
})();
</script>
"""

s = s.replace("</head>", CSS + "</head>", 1)
# en-tête : section enveloppée pour le défilement collant
s = one(r'<section style="background: #1B1E21; color: #F4F3EF; padding: 48px 32px 72px">',
        '<div id="gm-hero-wrap" style="background: #1B1E21">\n<section id="gm-hero" style="background: #1B1E21; color: #F4F3EF; padding: 48px 32px 72px">', s)
# barre de progression à la place des boutons Avant/Après (gardés, cachés : le simulateur s'en sert)
s = one(r'<div style="display: flex; gap: 8px">\n<button type="button" id="btn-avant"',
        '<div class="gm-progress" style="flex: 1 1 100%"><span id="gm-pct" style="min-width: 190px">Avant rénovation</span><span class="gm-bar"><i id="gm-bar"></i></span></div>\n<div style="display: none">\n<button type="button" id="btn-avant"', s)
s = one(r'(<p style="margin: 0; font-size: 13px; color: #A9AEB2">Illustration non contractuelle · gare type</p>\n</div>\n</div>\n</div>\n)</section>\n',
        lambda m: m.group(1) + '<p class="gm-hint" id="gm-hint" style="position: fixed; left: 50%; bottom: 22px; transform: translateX(-50%); margin: 0; z-index: 5; transition: opacity .4s"><b></b>Défilez pour repeindre</p>\n</section>\n</div>\n' + '', s)
# comparateur en tête des réalisations
s = one(r'(<section id="realisations".*?</div>\n)(<div style="display: grid;)', lambda m: m.group(1) + COMPARE + m.group(2), s)
s = s.replace("</body>", JS + "</body>", 1)
open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8").write(s)

for f in ("devis.html", "robots.txt"):
    if os.path.exists(os.path.join(src_dir, f)):
        shutil.copy(os.path.join(src_dir, f), out_dir)
shutil.copytree(os.path.join(src_dir, "images"), os.path.join(out_dir, "images"), dirs_exist_ok=True)
