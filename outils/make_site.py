"""Construit le dossier public/ à partir de la page complète produite par convert.py.

Usage : python3 outils/make_site.py <index_complet.html> <dossier_public> <devis_body.html>

- public/index.html : la page complète, photos de chantiers comprises (copiées dans public/images/),
  boutons « Demander un devis » vers devis.html, formulaire de contact relié à un e-mail.
- public/devis.html : la page de demande de devis, même en-tête, même style.
"""
import os
import re
import sys

src, out_dir, devis_body_path = sys.argv[1], sys.argv[2], sys.argv[3]
s = open(src, encoding="utf-8").read()
os.makedirs(out_dir, exist_ok=True)
EMAIL = "gare-au-mur@gmail.com"


def one(pattern, repl, text, flags=re.S):
    new, n = re.subn(pattern, repl, text, flags=flags)
    assert n == 1, (pattern, n)
    return new


# 1. Page d'accueil publique (photos de chantiers incluses : images/ est copié à côté)
src_dir = os.path.dirname(os.path.abspath(src))
if os.path.isdir(os.path.join(src_dir, "images")):
    import shutil
    shutil.copytree(os.path.join(src_dir, "images"), os.path.join(out_dir, "images"), dirs_exist_ok=True)
s = s.replace('<a href="#contact" style="color: #FFFFFF; background: #C8102E;', '<a href="devis.html" style="color: #FFFFFF; background: #C8102E;')
s = s.replace('<a href="#contact" style="background: #C8102E; color: #FFFFFF; padding: 14px 24px;', '<a href="devis.html" style="background: #C8102E; color: #FFFFFF; padding: 14px 24px;')

# Gare d'artiste : retirée du site public (14/12, en travail dans la maquette privée)
s = one(r'<a href="#artiste"[^>]*>[^<]*</a>\n', '', s)
s = one(r'<section id="artiste".*?</section>\n*', '', s)
s = one(r"  var artModelsBox = .*?(?=  function render\(\) \{)", '', s)
s = one(r"    renderArt\(\);\n", '', s)

# formulaire de contact de l'accueil : prépare un e-mail
s = one(r'<form style="flex: 1 1 480px;', '<form id="contact-form" style="flex: 1 1 480px;', s)
s = one(r'<button type="button" style="background: #C8102E; color: #FFFFFF; border: none; padding: 14px;',
        '<button type="submit" style="background: #C8102E; color: #FFFFFF; border: none; padding: 14px; cursor: pointer;', s)
contact_js = """<script>
{
  const f = document.getElementById('contact-form');
  f.addEventListener('submit', (e) => {
    e.preventDefault();
    const v = [...f.querySelectorAll('input, textarea')].map((x) => x.value.trim());
    const body = 'Station ou exploitant : ' + v[0] + '\\nNom et fonction : ' + v[1] + '\\nContact : ' + v[2] + '\\nAppareils concernés : ' + v[3];
    location.href = 'mailto:%s?subject=' + encodeURIComponent('Demande de contact · ' + (v[0] || 'Gare au mur')) + '&body=' + encodeURIComponent(body);
  });
}
</script>
</body>""" % EMAIL
s = s.replace("</body>", contact_js, 1)
s = re.sub(r'<meta name="claude:search" content="[^"]*">\n', "", s)
open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8").write(s)

# 2. Page devis : même <head>, même en-tête, même pied de page
head = re.search(r"^(.*?<body>\n)", s, re.S).group(1)
head = re.sub(r"<title>.*?</title>", "<title>Demander un devis · Gare au mur</title>", head)
head = re.sub(r'<meta name="description" content="[^"]*">',
              '<meta name="description" content="Demandez un devis gratuit pour la rénovation et la mise en peinture de vos gares de remontées mécaniques : diagnostic sur place, simulation couleur, devis détaillé poste par poste.">', head)
head = re.sub(r'<meta name="claude:search" content="[^"]*">\n', "", head)
header = re.search(r'(<header .*?</header>)', s, re.S).group(1)
header = re.sub(r'href="#(offre|couleurs|histoire|methode|zones)"', r'href="index.html#\1"', header)
header = header.replace('<div style="font-family: \'Space Grotesk\', sans-serif; font-weight: 700; font-size: 20px; letter-spacing: 0.5px">Gare au mur</div>',
                        '<a href="index.html" style="font-family: \'Space Grotesk\', sans-serif; font-weight: 700; font-size: 20px; letter-spacing: 0.5px; color: #F4F3EF; text-decoration: none">Gare au mur</a>')
header = header.replace('<a href="devis.html" style="color: #FFFFFF; background: #C8102E;', '<a href="#demande" style="color: #FFFFFF; background: #C8102E;')
footer = re.search(r'(<footer .*?</footer>)', s, re.S).group(1)
body = open(devis_body_path, encoding="utf-8").read().strip()
devis_css = """<style>
.f{display:flex;flex-direction:column;gap:6px;font-size:14px;font-weight:600}
.f input,.f select,.f textarea{padding:12px;border:1px solid #B9BEC2;border-radius:4px;font-size:16px;font-family:Inter,sans-serif;background:#FFFFFF;color:#1B1E21}
.f input:focus,.f select:focus,.f textarea:focus{outline:2px solid #C8102E;outline-offset:1px}
.wide{grid-column:1/-1}
</style>
"""
devis_js = """<script>
{
  const f = document.getElementById('devis-form');
  const status = document.getElementById('devis-status');
  const labels = { station: 'Station ou exploitant', nom: 'Nom et fonction', email: 'E-mail', tel: 'Téléphone', type: "Type d'appareil",
    gares: 'Nombre de gares', altitude: 'Altitude', periode: 'Période souhaitée', etat: 'État actuel', couleur: 'Mise en couleur', message: 'Précisions' };
  const text = () => Object.keys(labels).map((k) => labels[k] + ' : ' + (f.elements[k].value.trim() || '-')).join('\\n');
  f.addEventListener('submit', (e) => {
    e.preventDefault();
    if (!f.reportValidity()) return;
    const subject = 'Demande de devis · ' + f.elements.station.value.trim();
    location.href = 'mailto:%s?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(text());
    status.textContent = "Votre messagerie s'ouvre avec la demande. Sinon, copiez-la et envoyez-la à %s.";
  });
  document.getElementById('devis-copy').addEventListener('click', async () => {
    try { await navigator.clipboard.writeText(text()); status.textContent = 'Demande copiée.'; }
    catch { status.textContent = 'La copie a échoué : envoyez votre demande à %s.'; }
  });
}
</script>
""" % (EMAIL, EMAIL, EMAIL)
head = head.replace("</head>", devis_css + "</head>")
page = head + '<div style="font-family: Inter, sans-serif; color: #1B1E21; background: #F4F3EF; min-width: 0">\n' + header + "\n\n" + body + "\n\n" + footer + "\n</div>\n" + devis_js + "</body>\n</html>\n"
open(os.path.join(out_dir, "devis.html"), "w", encoding="utf-8").write(page)
