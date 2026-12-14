# Gare au mur

Site vitrine en HTML statique : rénovation et mise en peinture des gares de remontées mécaniques, sur cordes et à l'airless.

🌐 **En ligne :** https://croutardo.github.io/Gare-au-mur/

## Hébergement

Le site est publié avec **GitHub Pages**, directement depuis ce dépôt. Seul le dossier `public/` est mis en ligne, sans étape de build : c'est le rôle du fichier `.github/workflows/pages.yml`.

👉 **Chaque push sur `main` met le site en ligne en une ou deux minutes.** Vérifie ton travail en local avant de pousser. L'avancement est visible dans l'onglet **Actions** du dépôt.

Réglage à faire une seule fois : **Settings → Pages → Build and deployment → Source : GitHub Actions**.

## Règles de travail

- ✅ On travaille **toujours directement sur `main`**.
- ❌ **Pas de branche**.
- ❌ **Pas de pull request**.
- 🔄 Pense à faire `git pull` avant de commencer, pour récupérer les changements de l'autre.

## Workflow

```bash
git pull                          # récupérer la dernière version
# ... modifier les fichiers dans public/ ...
git add .
git commit -m "Décris ton changement"
git push                          # → mise en ligne automatique (GitHub Pages)
```

## Structure

```
public/            ← tout le site publié va ici
  index.html       ← page d'accueil (simulateur de couleurs, gare d'artiste, histoire, méthode, contact)
  devis.html       ← page de demande de devis
  robots.txt
  images/          ← photos de chantiers
brouillon/         ← NON publié : page complète produite depuis la maquette, avant make_site.py
outils/            ← scripts de génération (non publiés)
README.md          ← ce fichier (non publié)
```

## Voir le site en local

Ouvre `public/index.html` dans ton navigateur, ou lance un petit serveur :

```bash
cd public && python3 -m http.server 8000
```

puis va sur http://localhost:8000

## Régénérer le site depuis la maquette (facultatif)

Les pages ont été conçues dans une maquette (`outils/maquette.dc.html`). Pour tout reconstruire après une modification de la maquette :

```bash
python3 outils/convert.py outils/maquette.dc.html brouillon/index-avec-photos.html outils/logic.js
python3 outils/make_site.py brouillon/index-avec-photos.html public outils/devis_body.html
```

Pour une petite correction de texte, modifier directement `public/index.html` ou `public/devis.html` suffit.

## À compléter avant la mise en ligne

- Coordonnées : le téléphone, l'e-mail et l'adresse sont **fictifs** pour l'instant.
- Bloc contact : `[CQP / IRATA]`, `[RC PRO / DÉCENNALE]`, `[NUMÉRO]` (SIRET).
- Nom de domaine : le jour où tu en prends un, le déclarer dans Settings → Pages → Custom domain.

## Animations (étape finale, après make_site.py)

```
python3 outils/dynamique.py public/index.html public
```

À relancer après chaque `make_site.py` : sinon le site perd les animations.
