# Gare au mur

Site vitrine en HTML statique : rénovation et mise en peinture des gares de remontées mécaniques, sur cordes et à l'airless.

🌐 **En ligne :** pas encore. Le site est prêt à être publié, rien n'est en ligne tant que l'hébergement n'est pas branché.

## Hébergement

Même principe que le site Croutart : seul le dossier `public/` est publié, sans aucune étape de build.

Pour mettre en ligne avec Laravel Forge (*push to deploy*), comme Croutart :

1. Créer un site dans Forge et le relier au dépôt `croutardo/Gare-au-mur`, branche `main`.
2. Régler le dossier web (*Web Directory*) sur `/public`.
3. Activer le déploiement automatique (*Quick Deploy*).

Une fois branché, 👉 **chaque push sur `main` met le site en ligne en quelques secondes**. Vérifie ton travail en local avant de pousser.

N'importe quel hébergeur de fichiers statiques convient aussi (Netlify, Cloudflare Pages, GitHub Pages…) : il suffit de lui indiquer le dossier `public/`.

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
git push                          # → déploiement automatique, une fois l'hébergement branché
```

## Structure

```
public/            ← tout le site publié va ici
  index.html       ← page d'accueil (simulateur de couleurs, gare d'artiste, histoire, méthode, contact)
  devis.html       ← page de demande de devis
  robots.txt
brouillon/         ← NON publié
  index-avec-photos.html, images/   ← version avec les photos de chantiers
outils/            ← scripts de génération (non publiés)
README.md          ← ce fichier (non publié)
```

⚠️ Les photos de `brouillon/images/` viennent de chantiers faits en sous-traitance : ne pas les mettre dans `public/` sans l'accord de l'entreprise concernée.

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
- Adresse du site (domaine) : à ajouter dans `public/robots.txt` (sitemap) et en balise canonical le jour venu.
