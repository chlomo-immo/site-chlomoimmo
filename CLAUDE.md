# Site de Chlomo Chemouny – conseiller immobilier francophone à Netanya

- Liste des choses à faire : `A-FAIRE.md` (la tenir à jour).

- Site statique publié par Netlify depuis le dossier `site/` (voir `netlify.toml`).
- Ne pas modifier `site/*.html` à la main : modifier `source/` puis lancer `python3 source/build.py`.
  - `source/content.py` : textes des 3 articles.
  - `source/biens.json` : sélection de biens (prix, statut `a-vendre` ou `vendu`, date de vérification).
  - `source/build.py` : gabarits des pages ; `site/css/style.css` : styles.
- Règles : aucun faux avis, aucun chiffre inventé ; ton sobre et élégant ; français.
- Mise à jour des biens : vérifier chaque fiche source (lien `source` dans biens.json),
  corriger le prix, mettre `statut: vendu` seulement si l'agence l'indique ou si Chlomo le confirme ;
  un bien disparu sans explication est retiré et signalé à Chlomo. Mettre à jour `verifie_le`.
- L'adresse e-mail n'est pas écrite dans les pages (placeholder `[ADRESSE E-MAIL]`).
