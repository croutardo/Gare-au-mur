import re, sys
src = open(sys.argv[1], encoding="utf-8").read()
out_path = sys.argv[2]
logic = open(sys.argv[3], encoding="utf-8").read()

helmet = re.search(r"<helmet>(.*?)</helmet>", src, re.S).group(1)
body = re.search(r"</helmet>\n(.*?)</x-dc>", src, re.S).group(1)

imgs = {
    "96dee1e7585afd0a5a8206a9eb9462d3": "images/gare-capot-noir.jpg",
    "3ec41b48f3330d9cf422dc426d84536d": "images/gare-sommitale-anthracite.jpg",
    "856b115f471be739ff54e6508a34d6d1": "images/chantier-en-cours.jpg",
    "9c1a86281253eb0e7067325d30d9ccd1": "images/gare-dome-gris-clair.jpg",
    "c28b6335be331d2fc5c3b951aa2693ce": "images/gare-capot-gris.jpg",
}
for k, v in imgs.items():
    body = body.replace("/_blob/" + k, v)
body = body.replace('<img src=', '<img loading="lazy" src=')

def sub1(pat, rep, flags=re.S):
    global body
    body, n = re.subn(pat, rep, body, flags=flags)
    assert n == 1, (pat, n)

# colour holes -> data attributes
body = re.sub(r'(fill|stroke)="\{\{(c|col)\.(\w+)\}\}"', r'data-\2-\1="\3"', body)

# hero
body = body.replace('aria-label="Illustration d\'une gare de télésiège, {{modeLabel}}"',
                    'id="hero-svg" aria-label="Illustration d\'une gare de télésiège, après rénovation"')
body = re.sub(r'<sc-if value="\{\{showBefore\}\}"[^>]*>(.*?)</sc-if>', r'<g class="before" style="display:none">\1</g>', body, flags=re.S)
body = body.replace('<button onClick="{{setAvant}}" style="{{avantStyle}}">Avant</button>',
                    '<button type="button" id="btn-avant" class="toggle">Avant</button>')
body = body.replace('<button onClick="{{setApres}}" style="{{apresStyle}}">Après</button>',
                    '<button type="button" id="btn-apres" class="toggle on">Après</button>')

# simulator models
for i, key in enumerate(["isCapsule", "isCompacte", "isPoulie"]):
    sub1(r'<sc-if value="\{\{' + key + r'\}\}"[^>]*>(.*?)</sc-if>',
         lambda m, i=i: '<g data-model="%d"%s>%s</g>' % (i, '' if i == 0 else ' style="display:none"', m.group(1)))
body = body.replace('aria-label="{{previewLabel}}"', 'id="pal-svg" aria-label="Simulation de mise en couleur"')
sub1(r'<sc-for list="\{\{models\}\}".*?</sc-for>', '<!-- modèles : rendus par le script -->')
body = body.replace('<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 8px">\n<!-- modèles',
                    '<div id="models" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 8px">\n<!-- modèles')
sub1(r'<sc-for list="\{\{presets\}\}".*?</sc-for>', '<!-- ambiances : rendues par le script -->')
body = body.replace('<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 8px">\n<!-- ambiances',
                    '<div id="presets" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 8px">\n<!-- ambiances')
sub1(r'<sc-for list="\{\{parts\}\}".*?</sc-for>\n</div>\n</div>\n</sc-for>', '<div id="parts" style="display: flex; flex-direction: column; gap: 16px"></div>')
body = body.replace('{{modelName}}</p>', '<span id="model-name"></span></p>')
body = body.replace('{{summary}}</p>', '<span id="summary"></span></p>')

# artiste section
sub1(r'<sc-for list="\{\{artModels\}\}".*?</sc-for>', '<!-- modèles artiste : rendus par le script -->')
body = body.replace('<div style="display: flex; flex-wrap: wrap; gap: 8px">\n<!-- modèles artiste', '<div id="art-models" style="display: flex; flex-wrap: wrap; gap: 8px">\n<!-- modèles artiste')
sub1(r'<sc-for list="\{\{motifs\}\}".*?</sc-for>', '<!-- motifs : rendus par le script -->')
body = body.replace('<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 8px">\n<!-- motifs', '<div id="motifs" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 8px">\n<!-- motifs')
body = body.replace('onChange="{{onFile}}"', 'id="art-file"')
for i in range(3):
    sub1(r'<sc-if value="\{\{art%d\}\}"[^>]*>(.*?)</sc-if>' % i, lambda m, i=i: '<g data-art="%d"%s>%s</g>' % (i, '' if i == 0 else ' style="display:none"', m.group(1)))
for i in range(4):
    sub1(r'<sc-if value="\{\{showMotif%d\}\}"[^>]*>(.*?)</sc-if>' % i, lambda m, i=i: '<g data-motif="%d"%s>%s</g>' % (i, '' if i == 0 else ' style="display:none"', m.group(1)))
body = body.replace('<g clip-path="url(#art-clip-{{artModel}})">', '<g id="art-content" clip-path="url(#art-clip-0)">')
body = body.replace('<g transform="{{motifTf}}">', '<g id="motif-g">')
sub1(r'<sc-if value="\{\{hasImg\}\}"[^>]*>\s*<image[^>]*></image>\s*</sc-if>', '<image id="art-img" preserveAspectRatio="xMidYMid slice" style="display:none"></image>')
body = body.replace('aria-label="{{artLabel}}"', 'id="art-svg" aria-label="Gare d\'artiste"')
assert 'id="models"' in body and 'id="presets"' in body
left = re.findall(r"\{\{.*?\}\}|<sc-", body)
assert not left, left

# extract data tables from the dc logic so both versions share them
def const(name):
    m = re.search(r"const " + name + r" = (\[.*?\]|\{.*?\}|'[^']*');", logic, re.S)
    assert m, name
    return m.group(1)
data = "\n".join("  var %s = %s;" % (n, const(n)) for n in ["RAL", "MODELS", "PRESETS", "PARTS", "PILLAR", "BEFORE", "MOTIFS", "BOXES"])
m = re.search(r"this\.state = (\{.*?\});", logic)
init_state = m.group(1)

script = """<script>
(function () {
%s
  var byCode = {};
  RAL.forEach(function (r) { byCode[r.code] = r; });
  var state = %s;

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text) e.textContent = text;
    return e;
  }

  var modelsBox = document.getElementById('models');
  MODELS.forEach(function (m, i) {
    var b = el('button', 'card model');
    b.type = 'button';
    b.appendChild(el('span', 'card-title', m.name));
    b.appendChild(el('span', 'card-desc', m.desc));
    b.addEventListener('click', function () { state.model = i; render(); });
    modelsBox.appendChild(b);
  });

  var presetsBox = document.getElementById('presets');
  PRESETS.forEach(function (p, i) {
    var b = el('button', 'card preset');
    b.type = 'button';
    var sw = el('span', 'mini-swatches');
    [p.top, p.band, p.stripe, p.trumpet].forEach(function (code) {
      var x = el('span', 'mini-swatch');
      x.style.background = byCode[code].hex;
      sw.appendChild(x);
    });
    b.appendChild(sw);
    b.appendChild(el('span', 'card-title', p.name));
    b.addEventListener('click', function () {
      state.preset = i; state.top = p.top; state.band = p.band; state.stripe = p.stripe; state.trumpet = p.trumpet; state.mode = 'apres';
      render();
    });
    presetsBox.appendChild(b);
  });

  var partsBox = document.getElementById('parts');
  var partCurrent = {};
  PARTS.forEach(function (part) {
    var row = el('div', 'part');
    var head = el('div', 'part-head');
    head.appendChild(el('span', 'part-label', part.label));
    partCurrent[part.key] = el('span', 'part-current');
    head.appendChild(partCurrent[part.key]);
    row.appendChild(head);
    var list = el('div', 'swatch-list');
    RAL.forEach(function (r) {
      var b = el('button', 'swatch');
      b.type = 'button';
      b.title = 'RAL ' + r.code + ' ' + r.name;
      b.setAttribute('aria-label', b.title);
      b.dataset.part = part.key;
      b.dataset.code = r.code;
      b.style.background = r.hex;
      b.addEventListener('click', function () { state[part.key] = r.code; state.preset = -1; state.mode = 'apres'; render(); });
      list.appendChild(b);
    });
    row.appendChild(list);
    partsBox.appendChild(row);
  });

  document.getElementById('btn-avant').addEventListener('click', function () { state.mode = 'avant'; render(); });
  document.getElementById('btn-apres').addEventListener('click', function () { state.mode = 'apres'; render(); });

  function paint(prefix, colors) {
    ['fill', 'stroke'].forEach(function (attr) {
      document.querySelectorAll('[data-' + prefix + '-' + attr + ']').forEach(function (e) {
        e.setAttribute(attr, colors[e.getAttribute('data-' + prefix + '-' + attr)]);
      });
    });
  }


  var artModelsBox = document.getElementById('art-models');
  var motifsBox = document.getElementById('motifs');
  MODELS.forEach(function (m, i) {
    var b = el('button', 'pill', m.name); b.type = 'button';
    b.addEventListener('click', function () { state.artModel = i; render(); });
    artModelsBox.appendChild(b);
  });
  MOTIFS.forEach(function (name, i) {
    var b = el('button', 'pill', name); b.type = 'button';
    b.addEventListener('click', function () { state.motif = i; render(); });
    motifsBox.appendChild(b);
  });
  document.getElementById('art-file').addEventListener('change', function (e) {
    var f = e.target.files && e.target.files[0];
    if (!f) return;
    var rd = new FileReader();
    rd.onload = function () { state.img = rd.result; state.motif = -1; render(); };
    rd.readAsDataURL(f);
  });

  function renderArt() {
    var b = BOXES[state.artModel];
    var hasImg = state.motif === -1 && !!state.img;
    document.querySelectorAll('#art-svg [data-art]').forEach(function (g) { g.style.display = Number(g.getAttribute('data-art')) === state.artModel ? '' : 'none'; });
    document.querySelectorAll('#art-svg [data-motif]').forEach(function (g) { g.style.display = Number(g.getAttribute('data-motif')) === state.motif ? '' : 'none'; });
    document.getElementById('art-content').setAttribute('clip-path', 'url(#art-clip-' + state.artModel + ')');
    var k = Math.max(b.w / 500, b.h / 170);
    document.getElementById('motif-g').setAttribute('transform', 'translate(' + (b.x + b.w / 2 - 300 * k).toFixed(1) + ' ' + (b.y + b.h / 2 - 140 * k).toFixed(1) + ') scale(' + k.toFixed(3) + ')');
    var img = document.getElementById('art-img');
    img.style.display = hasImg ? '' : 'none';
    if (hasImg) {
      img.setAttribute('href', state.img);
      img.setAttribute('x', b.x); img.setAttribute('y', b.y); img.setAttribute('width', b.w); img.setAttribute('height', b.h);
    }
    artModelsBox.querySelectorAll('.pill').forEach(function (x, i) { x.classList.toggle('on', i === state.artModel); x.setAttribute('aria-pressed', i === state.artModel); });
    motifsBox.querySelectorAll('.pill').forEach(function (x, i) { x.classList.toggle('on', i === state.motif); x.setAttribute('aria-pressed', i === state.motif); });
    document.getElementById('art-svg').setAttribute('aria-label', "Gare d'artiste : " + MODELS[state.artModel].name + ', ' + (hasImg ? 'votre image' : MOTIFS[Math.max(state.motif, 0)]));
  }
  function render() {
    var col = { top: byCode[state.top].hex, band: byCode[state.band].hex, stripe: byCode[state.stripe].hex, trumpet: byCode[state.trumpet].hex, pillar: PILLAR };
    var avant = state.mode === 'avant';
    paint('col', col);
    paint('c', avant ? BEFORE : col);
    document.querySelectorAll('#hero-svg .before').forEach(function (g) { g.style.display = avant ? '' : 'none'; });
    document.getElementById('hero-svg').setAttribute('aria-label', "Illustration d'une gare de télésiège, " + (avant ? 'avant rénovation' : 'après rénovation'));
    ['btn-avant', 'btn-apres'].forEach(function (id, i) {
      var sel = (i === 0) === avant;
      document.getElementById(id).classList.toggle('on', sel);
      document.getElementById(id).setAttribute('aria-pressed', sel);
    });
    document.querySelectorAll('#pal-svg [data-model]').forEach(function (g) {
      g.style.display = Number(g.getAttribute('data-model')) === state.model ? '' : 'none';
    });
    modelsBox.querySelectorAll('.card').forEach(function (b, i) { b.classList.toggle('on', i === state.model); b.setAttribute('aria-pressed', i === state.model); });
    presetsBox.querySelectorAll('.card').forEach(function (b, i) { b.classList.toggle('on', i === state.preset); b.setAttribute('aria-pressed', i === state.preset); });
    partsBox.querySelectorAll('.swatch').forEach(function (b) {
      var sel = state[b.dataset.part] === b.dataset.code;
      b.classList.toggle('on', sel);
      b.setAttribute('aria-pressed', sel);
    });
    PARTS.forEach(function (part) {
      partCurrent[part.key].textContent = 'RAL ' + state[part.key] + ' · ' + byCode[state[part.key]].name;
    });
    var summary = PARTS.map(function (part) { return part.label + ' RAL ' + state[part.key]; }).join(' · ');
    document.getElementById('model-name').textContent = MODELS[state.model].name;
    document.getElementById('summary').textContent = summary;
    renderArt();
    document.getElementById('pal-svg').setAttribute('aria-label', 'Simulation de mise en couleur : ' + MODELS[state.model].name + ', ' + summary);
  }
  render();
})();
</script>""" % (data, init_state)

extra_css = """<style>
.toggle{padding:10px 20px;min-height:44px;border-radius:4px;font-size:15px;font-weight:600;cursor:pointer;background:transparent;color:#F4F3EF;border:1px solid #6B7176;font-family:Inter,sans-serif}
.toggle.on{background:#F4F3EF;color:#1B1E21;border-color:#F4F3EF}
.card{display:flex;border-radius:6px;cursor:pointer;font-family:Inter,sans-serif;color:#1B1E21;text-align:left;background:#FFFFFF;border:2px solid #DADDE0}
.card.on{background:#F4F3EF;border-color:#C8102E}
.card.model{flex-direction:column;gap:4px;padding:12px 14px;min-height:56px}
.card.preset{gap:12px;align-items:center;padding:10px 14px;min-height:48px}
.card-title{font-weight:600;font-size:15px}
.card.preset .card-title{font-size:14px}
.card-desc{font-size:13px;color:#5A6066;line-height:1.35}
.mini-swatches{display:flex;gap:3px}
.mini-swatch{width:18px;height:18px;border-radius:3px;border:1px solid #C9CCCF}
.part{display:flex;flex-direction:column;gap:8px}
.part-head{display:flex;flex-wrap:wrap;gap:4px 12px;justify-content:space-between;align-items:baseline}
.part-label{font-weight:600;font-size:16px}
.part-current{font-size:14px;color:#5A6066}
.swatch-list{display:flex;flex-wrap:wrap;gap:5px}
.swatch{width:30px;height:30px;padding:0;border-radius:4px;cursor:pointer;border:1px solid #B9BEC2}
.swatch.on{box-shadow:0 0 0 2px #FFFFFF,0 0 0 4px #C8102E}
.pill{padding:10px 16px;min-height:44px;border-radius:4px;font-size:15px;font-weight:600;cursor:pointer;font-family:Inter,sans-serif;text-align:left;background:transparent;color:#F4F3EF;border:1px solid #6B7176}
.pill.on{background:#F4F3EF;color:#1B1E21;border-color:#F4F3EF}
@media (max-width:600px){h1{font-size:36px!important}h2{font-size:30px!important}}
</style>"""

title = re.search(r"<title>(.*?)</title>", src).group(1)
html = f"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>{title}</title>
<meta name="claude:search" content="Landing page d'une entreprise de rénovation et de peinture de gares de remontées mécaniques sur cordes. On y voit une illustration avant et après, un simulateur pour choisir le modèle de gare et la couleur RAL de chaque pièce, des photos de chantiers, une histoire, la méthode, les zones d'intervention et un formulaire de contact. Style sombre et rouge, typographie Space Grotesk.">
<meta name="description" content="Gare au mur : rénovation et mise en peinture des gares de télésièges et télécabines, sur cordes et à l'airless, dans les Alpes et les Pyrénées.">
{helmet.strip()}
{extra_css}
</head>
<body>
{body.strip()}
{script}
</body>
</html>
"""
open(out_path, "w", encoding="utf-8").write(html)
