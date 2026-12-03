"""Génère le site statique dans ./site à partir de content.py"""
import json, os, re, html, unicodedata, shutil
from content import ARTICLES, REG
import urllib.parse
BIENS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "biens.json"), encoding="utf-8"))

SITE = "https://chlomoimmo.com"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "site")
TEL_AFF = "053-533-3122"
TEL_INTL = "+972 53-533-3122"
TEL = "+972535333122"
EMAIL_AFF = "[ADRESSE E-MAIL]"
EMAIL_LIEN = "mailto:ADRESSE-EMAIL"
LICENCE = "3212993"
UNITY = "Unity Real Estate Group"
UNITY_URL = "https://unityrealestategroup.com/fr/"
FB = "https://www.facebook.com/chlomo.real.estate/"
IG = "https://www.instagram.com/chlomo.real.estate/"
BUREAU = "Unity Real Estate Group, 5 rue Mefi, complexe SOHO, Netanya"
WA = "https://wa.me/972535333122?text=Bonjour%20Chlomo%2C%20je%20vous%20%C3%A9cris%20depuis%20votre%20site%20internet.%20J%27aimerais%20avoir%20des%20renseignements."
MAJ = "2026-12-02"
ARTICLES_PUBLIES = False   # passer à True quand Chlomo a validé les articles (retire noindex et les ajoute au sitemap)

ICO = {
 "wa": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 11.5a8.5 8.5 0 0 1-12.6 7.4L3.5 20l1.2-3.7A8.5 8.5 0 1 1 20 11.5z"/><path d="M9 8.8c0 3 2.2 5.4 5.2 5.9l1-1.3-1.7-.9-.8.7c-1-.5-1.8-1.3-2.2-2.3l.7-.8-.8-1.7-1.3.9"/></svg>',
 "tel": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 4h3.5l1.5 4-2 1.3a11 11 0 0 0 6.7 6.7L16 14l4 1.5V19a1.8 1.8 0 0 1-2 1.8A16 16 0 0 1 3.2 6 1.8 1.8 0 0 1 5 4z"/></svg>',
 "mail": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3.5 6.5 8.5 6.5 8.5-6.5"/></svg>',
 "pin": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/></svg>',
 "maison": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 11 12 4l9 7"/><path d="M5 10v10h14V10"/><path d="M10 20v-5h4v5"/></svg>',
 "cle": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="8" cy="15" r="4"/><path d="m11 12 9-9M17 6l2 2M15 8l2 2"/></svg>',
 "avion": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2.5 13.5 21 6l-4.5 13-4-5-5 2.5z"/><path d="m12.5 14 8.5-8"/></svg>',
 "graph": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 20V4"/><path d="M4 20h16"/><path d="m7 15 4-4 3 3 5-6"/></svg>',
}

# ---------------------------------------------------------------- données structurées
AGENT = {
  "@context": "https://schema.org", "@type": "RealEstateAgent", "@id": SITE + "/#agent",
  "name": "Chlomo Chemouny", "alternateName": "שלמה שמעוני",
  "description": "Conseiller immobilier francophone à Netanya, Israël.",
  "url": SITE + "/", "image": SITE + "/images/chlomo-chemouny-800.jpg",
  "telephone": TEL,
  "identifier": {"@type": "PropertyValue", "name": "Licence de courtier en immobilier (Israël)", "value": LICENCE},
  "areaServed": {"@type": "City", "name": "Netanya"},
  "knowsLanguage": ["fr", "he"],
  "address": {"@type": "PostalAddress", "streetAddress": "5 Mefi St., SOHO Business Complex",
              "addressLocality": "Netanya", "addressCountry": "IL"},
  "parentOrganization": {"@type": "Organization", "name": UNITY, "url": UNITY_URL},
  "sameAs": [FB, IG],
  "openingHoursSpecification": [
    {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday"], "opens": "08:00", "closes": "20:30"},
    {"@type": "OpeningHoursSpecification", "dayOfWeek": "Friday", "opens": "08:00", "closes": "12:00"}],
}
WEBSITE = {"@context": "https://schema.org", "@type": "WebSite", "@id": SITE + "/#site", "url": SITE + "/",
           "name": "Chlomo Chemouny – Conseiller immobilier francophone à Netanya", "inLanguage": "fr",
           "publisher": {"@id": SITE + "/#agent"}}

def breadcrumb(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(items)]}

def ld(o): return '<script type="application/ld+json">\n' + json.dumps(o, ensure_ascii=False, indent=2) + '\n</script>'

# ---------------------------------------------------------------- mini-markdown
PH = re.compile(r'\[((?:À COMPLÉTER|À VÉRIFIER|À CONFIRMER|PHOTO)[^\]]*)\]')
LINK = re.compile(r'\[([^\]]+)\]\(((?:https?://|/)[^)\s]*)\)')

def inline(t):
    t = html.escape(t, quote=False)
    def a(m):
        txt, url = m.group(1), m.group(2)
        ext = ' rel="noopener" target="_blank"' if url.startswith("http") else ""
        return f'<a href="{url}"{ext}>{txt}</a>'
    t = LINK.sub(a, t)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    t = PH.sub(lambda m: f'<span class="a-completer">[{m.group(1)}]</span>', t)
    return t

def plain(t):
    return LINK.sub(r'\1', t).replace("**", "")

def slug(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', t).strip('-')[:60]

def md(text):
    out, liste, toc = [], None, []
    def close():
        nonlocal liste
        if liste: out.append(f"</{liste}>"); liste = None
    for line in text.strip().split("\n"):
        s = line.strip()
        if not s: close(); continue
        if s.startswith("## "):
            close(); h = s[3:]; i = slug(h); toc.append((i, h))
            out.append(f'<h2 id="{i}">{inline(h)}</h2>')
        elif s.startswith("### "):
            close(); out.append(f'<h3>{inline(s[4:])}</h3>')
        elif s.startswith("- ") or re.match(r'^\d+\. ', s):
            kind = "ul" if s.startswith("- ") else "ol"
            if liste != kind: close(); out.append(f"<{kind}>"); liste = kind
            out.append(f"<li>{inline(re.sub(r'^(- |\d+\. )', '', s))}</li>")
        else:
            close(); out.append(f"<p>{inline(s)}</p>")
    close()
    return "\n".join(out), toc

# ---------------------------------------------------------------- gabarits
def head(title, desc, path, og_type="website", extra=None, noindex=False, crumbs=None):
    url = SITE + path
    lds = [WEBSITE, AGENT] + (extra or [])
    if crumbs: lds.append(breadcrumb(crumbs))
    robots = "noindex, follow" if noindex else "index, follow"
    return f'''<!DOCTYPE html>
<html lang="fr" dir="ltr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#26215B">
<link rel="icon" href="/images/favicon.svg" type="image/svg+xml">
<meta property="og:type" content="{og_type}">
<meta property="og:locale" content="fr_FR">
<meta property="og:site_name" content="Chlomo Chemouny – Immobilier à Netanya">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/images/og-image.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Chlomo Chemouny, conseiller immobilier francophone à Netanya">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Montserrat:wght@300;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/css/style.css">
{chr(10).join(ld(x) for x in lds)}
</head>
<body>
<a class="lien-evitement" href="#contenu">Aller au contenu</a>
'''

def header(actif):
    def li(href, label, key):
        cur = ' aria-current="page"' if key == actif else ''
        return f'<li><a href="{href}"{cur}>{label}</a></li>'
    return f'''<header class="entete">
  <div class="conteneur">
    <a class="logo" href="/" aria-label="Chlomo Chemouny, Unity Real Estate Group – accueil">
      <span class="logo-nom"><strong>Chlomo Chemouny</strong><span>Conseiller immobilier · Netanya</span></span>
      <img class="logo-unity" src="/images/logo-unity-or.png" alt="by Unity Real Estate Group" width="263" height="160">
    </a>
    <a class="btn-entete-wa" href="{WA}" rel="noopener" target="_blank">{ICO["wa"]}<span>WhatsApp</span></a>
    <nav class="nav" aria-label="Navigation principale">
      <ul>
        {li("/", "Accueil", "accueil")}
        {li("/biens/", "Biens", "biens")}
        {li("/articles/", "Articles", "articles")}
        {li("/a-propos/", "À propos", "apropos")}
        {li("/contact/", "Contact", "contact")}
      </ul>
    </nav>
  </div>
</header>
<main id="contenu">
'''

SIGNATURE = '''<div class="bande-signature">
  <img src="/images/signature-chlomo-unity.png" alt="Chlomo Chemouny, conseiller immobilier francophone, Netanya, by Unity Real Estate Group" width="731" height="160" loading="lazy" decoding="async">
  <p class="sr-only">Chlomo Chemouny · CONSEILLER IMMOBILIER FRANCOPHONE – NETANYA · by UNITY REAL ESTATE GROUP</p>
</div>'''

def footer():
    return f'''</main>

<footer class="pied">
  <div class="conteneur">
    <div class="pied-grille">
      <div>
        <h2>Contact</h2>
        <ul>
          <li>Téléphone et WhatsApp : <a href="tel:{TEL}">{TEL_AFF}</a><br><span class="discret">Depuis l'étranger : {TEL_INTL}</span></li>
          <li>Bureau : {BUREAU} (sur rendez-vous)</li>
          <li>Dimanche – jeudi 8 h – 20 h 30 · Vendredi 8 h – 12 h</li>
          <li><a href="/chlomo-chemouny.vcf" download>Enregistrer mon contact</a></li>
        </ul>
      </div>
      <div>
        <h2>Liens</h2>
        <ul>
          <li><a href="/">Accueil</a> · <a href="/articles/">Articles</a> · <a href="/a-propos/">À propos</a> · <a href="/contact/">Contact</a></li>
          <li><a href="/mentions-legales/">Mentions légales et confidentialité</a></li>
          <li><a href="{FB}" rel="noopener" target="_blank">Facebook</a> · <a href="{IG}" rel="noopener" target="_blank">Instagram</a></li>
          <li><a href="{UNITY_URL}" rel="noopener" target="_blank">{UNITY}</a></li>
        </ul>
      </div>
      <div>
        <h2>Licence</h2>
        <p>Chlomo Chemouny, conseiller immobilier, licence de courtier en Israël n° {LICENCE}, au sein de {UNITY}. <a href="{REG}" rel="noopener" target="_blank">Vérifier une licence dans le registre officiel</a>.</p>
      </div>
    </div>
    <p class="mentions">Les informations de ce site sont générales et ne remplacent pas le conseil d'un avocat, d'un expert-comptable ou d'un courtier en crédit. © 2026 Chlomo Chemouny.</p>
  </div>
  {SIGNATURE}
</footer>

<a class="wa-flottant" href="{WA}" rel="noopener" target="_blank" aria-label="Écrire sur WhatsApp">{ICO["wa"]}<span>WhatsApp</span></a>
</body>
</html>
'''

def cta(titre="On en parle ensemble ?", texte="Dites-moi où vous en êtes : ville de résidence, projet, calendrier. Je vous réponds en français, par téléphone ou WhatsApp."):
    return f'''<section class="section section-violette cta-photo" aria-labelledby="cta-titre">
  {photo_fond("netanya-coucher-soleil", "Coucher de soleil sur la mer depuis le front de mer de Netanya")}
  <div class="conteneur centre">
    <h2 id="cta-titre">{titre}</h2>
    <div class="tiret" aria-hidden="true"></div>
    <p class="intro-claire">{texte}</p>
    <div class="groupe-btn centre-flex">
      <a class="btn btn-or" href="{WA}" rel="noopener" target="_blank">{ICO["wa"]} Écrire sur WhatsApp</a>
      <a class="btn btn-contour-or" href="/contact/">Remplir le formulaire</a>
    </div>
    <p class="mention-licence">Chlomo Chemouny, conseiller immobilier, licence n° {LICENCE}, {UNITY}, Netanya.</p>
  </div>
</section>
'''

LIGNE_COTE = '''<svg class="ligne-cote" viewBox="0 0 1440 360" preserveAspectRatio="xMidYMax slice" aria-hidden="true" focusable="false">
  <g fill="none" stroke="#B69A6B" stroke-width="1">
    <circle cx="1180" cy="120" r="46" opacity=".35"/>
    <path d="M0 250 H1440" opacity=".45"/>
    <path d="M0 272 C120 266 240 278 360 272 S600 266 720 272 960 278 1080 272 1320 266 1440 272" opacity=".3"/>
    <path d="M0 296 C140 290 260 302 400 296 S640 290 780 296 1020 302 1160 296 1360 290 1440 296" opacity=".22"/>
    <path d="M0 322 C160 316 300 328 460 322 S720 316 880 322 1120 328 1280 322 1440 316 1440 322" opacity=".15"/>
  </g>
</svg>'''

def photo_fond(nom, alt, eager=False):
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    return f'''<picture class="fond-photo">
    <source srcset="/images/{nom}-1000.webp 1000w, /images/{nom}-2000.webp 2000w" sizes="100vw" type="image/webp">
    <img src="/images/{nom}-1000.jpg" alt="{alt}" width="1000" height="560" {load}>
  </picture>'''

def heros(surtitre, h1, texte="", extra="", photo=None):
    fond = photo_fond(photo[0], photo[1], eager=True) if photo else ""
    cls = "heros heros-avec-photo" if photo else "heros"
    return f'''<section class="{cls}">
  {fond}
  <div class="conteneur">
    {f'<span class="surtitre">{surtitre}</span>' if surtitre else ''}
    <h1>{h1}</h1>
    <div class="tiret" aria-hidden="true"></div>
    {f'<p>{texte}</p>' if texte else ''}
    {extra}
  </div>
</section>
'''

def write(path, content):
    if path in ("/", "/biens/"):
        content = content.replace("</body>", '<script src="/js/biens.js" defer></script>\n</body>', 1)
    full = os.path.join(OUT, "404.html") if path == "/404" else os.path.join(OUT, path.strip("/"), "index.html")
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w", encoding="utf-8").write(content)

def carte(a):
    return f'''<article class="carte carte-article">
  <span class="etiquette">Guide</span>
  <h3><a href="{a["slug"]}">{html.escape(a["titre"])}</a></h3>
  <p>{html.escape(a["resume"])}</p>
  <a class="lien-suite" href="{a["slug"]}" aria-label="Lire : {html.escape(a["court"])}">Lire le guide →</a>
</article>'''

CARTES = "\n".join(carte(a) for a in ARTICLES) if ARTICLES_PUBLIES else \
  '<div class="carte" style="grid-column:1/-1"><p style="margin:0">Mes premiers guides arrivent bientôt : choisir son quartier à Netanya, acheter depuis la France, frais et taxes, alyah.</p></div>'

def carte_bien(x):
    vendu = x["statut"] == "vendu"
    msg = urllib.parse.quote(f"Bonjour Chlomo,\nJ'ai vu ce bien sur votre site internet :\n{x['titre']} – {x['quartier']}, Netanya – {x['prix']}\nPouvez-vous me donner plus d'informations ?")
    specs = " · ".join(s for s in [x["pieces"], x["surface"], x["etage"]] if s)
    prix = '<p class="bien-prix vendu-txt">Vendu</p>' if vendu else f'<p class="bien-prix">{x["prix"]}</p>'
    badge = '<span class="badge-vendu">Vendu</span>' if vendu else ''
    action = '' if vendu else f'<a class="btn btn-violet btn-petit" href="https://wa.me/972535333122?text={msg}" rel="noopener" target="_blank">{ICO["wa"]} Ce bien m’intéresse</a>'
    return f'''<article class="bien{' bien-vendu' if vendu else ''}">
  <div class="bien-photo">{badge}<img src="{x["image"]}" alt="{html.escape(x["titre"])}, {html.escape(x["quartier"])}, Netanya" width="758" height="480" loading="lazy" decoding="async"></div>
  <div class="bien-corps">
    <p class="bien-lieu">{html.escape(x["quartier"])} · {html.escape(x["type"])}</p>
    <h3>{html.escape(x["titre"])}</h3>
    <p class="bien-specs">{specs}</p>
    {prix}
    <div class="bien-actions">{action}<a class="bien-detail" href="{x["source"]}" rel="noopener" target="_blank">Photos et détails</a></div>
  </div>
</article>'''

BIENS_TRIES = sorted(BIENS["biens"], key=lambda x: x["statut"] == "vendu")
CARTES_BIENS = "\n".join(carte_bien(x) for x in BIENS_TRIES)
CARTES_BIENS_ACCUEIL = "\n".join(carte_bien(x) for x in BIENS_TRIES[:3])
NOTE_PRIX = f'<p class="note-prix">Prix vérifiés le {BIENS["verifie_le_aff"]}. Prix et disponibilités sous réserve : confirmez avec moi avant toute visite.</p>'


AVIS_SITE_DATA = [
  ("Chantal Bokobza", "3e achat/vente avec Chlomo. Un véritable professionnel, à l'écoute de ses clients. Une sincérité et une honnêteté exceptionnelles. Il suivra votre dossier du début à la fin sans faille. Un agent immobilier rare et de toute confiance.", ""),
  ("Isabelle Fitoussi", "Nous tenons à remercier chaleureusement Chlomo pour son professionnalisme, sa gentillesse et sa disponibilité. Il a été à notre écoute, toujours présent et de très bon conseil. Nous le recommandons vivement à toutes les personnes qui recherchent un agent immobilier compétent et humain.", ""),
  ("Anastasya Kossyrev", "Une très belle expérience pour la vente de notre appartement. Il a pris le temps de nous expliquer chaque détail, a été extrêmement réactif, et a conclu la vente dans les délais que nous souhaitions, ce qui était particulièrement important pour nous.", "traduit de l'anglais"),
]
AVIS_SITE = "".join(f'<blockquote class="carte avis"><div class="avis-etoiles" aria-hidden="true">★★★★★</div><p>{t}</p><footer>— {n}{f" <span class=\"avis-trad\">({tr})</span>" if tr else ""}</footer></blockquote>' for n, t, tr in AVIS_SITE_DATA)

# ================================================================ ACCUEIL
accueil = head("Chlomo Chemouny, conseiller immobilier francophone à Netanya",
  "Conseiller immobilier francophone à Netanya (Unity Real Estate Group). J'accompagne les francophones qui achètent, vendent ou louent, en Israël ou depuis l'étranger.", "/") + header("accueil") + f'''
<section class="heros heros-avec-photo heros-accueil">
  {photo_fond("netanya-promenade", "La promenade en bord de mer à Netanya, la plage et une tour résidentielle face à la mer", eager=True)}
  <div class="conteneur">
    <div class="heros-texte">
      <span class="surtitre">Netanya · Israël</span>
      <h1><span class="leger">Conseiller immobilier francophone</span> <span class="or">à Netanya</span></h1>
      <div class="filet-or" aria-hidden="true"></div>
      <p class="heros-slogan">L'immobilier, c'est avant tout <em>une histoire humaine.</em></p>
      <p class="heros-accroche">J'accompagne les francophones qui achètent, vendent ou louent à Netanya et dans les environs. Que vous viviez déjà en Israël, que vous prépariez votre alyah ou que vous réfléchissiez depuis la France, je vous explique chaque étape en français.</p>
      <div class="groupe-btn">
        <a class="btn btn-or" href="/biens/">Voir les biens</a>
        <a class="btn btn-contour-or" href="{WA}" rel="noopener" target="_blank">{ICO["wa"]} WhatsApp</a>
      </div>
    </div>
  </div>
</section>

<div class="bande-faits">
  <ul class="conteneur">
    <li><span>Numéro de licence</span>{LICENCE}</li>
    <li><span>Agence</span>{UNITY}</li>
    <li><span>Langues</span>Français · Hébreu · Anglais pratique</li>
  </ul>
</div>


<section class="bande-rappel" aria-labelledby="rappel-titre">
  <div class="conteneur rappel-grille">
    <div>
      <h2 id="rappel-titre"><span class="leger">Être rappelé</span> par Chlomo</h2>
      <p>Laissez votre prénom et votre numéro : je vous rappelle en français.</p>
    </div>
    <form class="form-rappel" name="rappel" method="POST" action="/merci/" data-netlify="true" netlify-honeypot="bot-field">
      <input type="hidden" name="form-name" value="rappel">
      <p class="cache"><label>Ne pas remplir : <input name="bot-field" tabindex="-1" autocomplete="off"></label></p>
      <label class="sr-only" for="r-prenom">Prénom</label>
      <input id="r-prenom" type="text" name="prenom" placeholder="Prénom *" autocomplete="given-name" required>
      <label class="sr-only" for="r-nom">Nom</label>
      <input id="r-nom" type="text" name="nom" placeholder="Nom *" autocomplete="family-name" required>
      <label class="sr-only" for="r-tel">Téléphone ou WhatsApp</label>
      <input id="r-tel" type="tel" name="telephone" placeholder="Téléphone / WhatsApp *" autocomplete="tel" required>
      <label class="sr-only" for="r-email">E-mail (facultatif)</label>
      <input id="r-email" type="email" name="email" placeholder="E-mail (facultatif)" autocomplete="email">
      <label class="sr-only" for="r-objet">Objet de votre demande</label>
      <select id="r-objet" name="objet" required>
        <option value="">Objet de votre demande *</option><option>Acheter</option><option>Vendre</option><option>Louer</option><option>Investir / Alyah</option>
      </select>
      <label class="sr-only" for="r-mots">En quelques mots</label>
      <input id="r-mots" type="text" name="message" placeholder="En quelques mots (facultatif)" maxlength="300">
      <label class="case-rappel"><input type="checkbox" name="consentement" value="oui" required> J'accepte d'être recontacté au sujet de ma demande.</label>
      <button class="btn btn-or" type="submit">Être rappelé</button>
    </form>
  </div>
</section>

<section class="section" aria-labelledby="public-titre">
  <div class="conteneur">
    <span class="surtitre">À qui je m'adresse</span>
    <h2 id="public-titre"><span class="leger">Un accompagnement pensé</span> pour les francophones</h2>
    <div class="filet-or" aria-hidden="true"></div>
    <ul class="public-liste">
      <li><strong>Francophones installés en Israël</strong>Vous cherchez à acheter, vendre ou louer à Netanya.</li>
      <li><strong>Familles qui préparent leur alyah</strong>Vous voulez choisir le bon quartier et le bon logement pour votre nouvelle vie.</li>
      <li><strong>Acheteurs et investisseurs à l'étranger</strong>Vous préparez un achat à distance et avez besoin d'un interlocuteur sur place.</li>
    </ul>
  </div>
</section>

<section class="section section-blanche" aria-labelledby="services-titre">
  <div class="conteneur">
    <span class="surtitre">Services</span>
    <h2 id="services-titre">Acheter, vendre, préparer son alyah ou investir</h2>
    <div class="tiret" aria-hidden="true"></div>
    <div class="grille grille-4">
      <div class="carte"><div class="icone">{ICO["maison"]}</div><h3>Acheter à Netanya</h3>
        <p>Un appartement pour y vivre, un pied-à-terre ou un investissement : on commence par votre projet, votre calendrier et votre budget réel. Ensuite seulement, je vous propose des biens et des quartiers.</p></div>
      <div class="carte"><div class="icone">{ICO["cle"]}</div><h3>Vendre votre bien</h3>
        <p>Un prix fondé sur le marché, une stratégie de commercialisation adaptée à votre bien, et un suivi de la première visite jusqu'à la signature.</p></div>
      <div class="carte"><div class="icone">{ICO["avion"]}</div><h3>Préparer votre alyah</h3>
        <p>Choisir un quartier selon votre vie quotidienne, décider s'il vaut mieux louer d'abord ou acheter, et comprendre chaque étape en français.</p>
        <a class="lien-suite" href="{ARTICLES[2]["slug"]}">Quel quartier choisir →</a></div>
      <div class="carte"><div class="icone">{ICO["graph"]}</div><h3>Investir depuis l'étranger</h3>
        <p>Définir l'objectif du bien, comprendre le budget réel avec les frais et taxes, et coordonner avec votre avocat et votre courtier.</p>
        <a class="lien-suite" href="{ARTICLES[1]["slug"]}">Acheter depuis la France →</a></div>
    </div>
  </div>
</section>

<section class="section" aria-labelledby="metiers-titre">
  <div class="conteneur">
    <span class="surtitre">Avec {UNITY}</span>
    <h2 id="metiers-titre"><span class="leger">Tous les métiers</span> sous le même toit</h2>
    <div class="filet-or" aria-hidden="true"></div>
    <p class="intro-metiers">Je travaille au sein d'une agence qui réunit plusieurs métiers. Quel que soit votre projet, vous gardez un seul interlocuteur francophone, et je mobilise les bonnes personnes autour de vous.</p>
    <ul class="metiers">
      <li><strong>Achat et vente</strong>Appartements, penthouses et maisons, dans le neuf comme dans l'ancien.</li>
      <li><strong>Location</strong>Trouver un logement, ou louer votre bien à des locataires sérieux.</li>
      <li><strong>Immobilier commercial</strong>Bureaux, commerces et locaux professionnels.</li>
      <li><strong>Gestion de biens</strong>Pour les propriétaires qui vivent loin : locataires, entretien, suivi.</li>
      <li><strong>Clientèle internationale</strong>Visites vidéo, suivi à distance, coordination avec vos conseillers à l'étranger.</li>
      <li><strong>Partenaires de confiance</strong>Avocats, notaire, expert immobilier et courtiers en crédit.</li>
    </ul>
  </div>
</section>

<section class="section section-blanche" aria-labelledby="avis-titre">
  <div class="conteneur">
    <span class="surtitre">Avis Google · 5,0 ★ · 14 avis</span>
    <h2 id="avis-titre"><span class="leger">Ils m'ont fait</span> confiance</h2>
    <div class="filet-or" aria-hidden="true"></div>
    <div class="grille grille-3 avis-site">{AVIS_SITE}</div>
    <p style="margin-top:1.5rem"><a href="https://www.google.com/maps?cid=14338011496106808917&amp;hl=fr" rel="noopener" target="_blank">Lire les 14 avis sur Google →</a></p>
  </div>
</section>

<section class="section section-blanche" aria-labelledby="biens-titre">
  <div class="conteneur">
    <span class="surtitre">Biens à Netanya</span>
    <h2 id="biens-titre"><span class="leger">Ma sélection</span> de biens à vendre</h2>
    <div class="filet-or" aria-hidden="true"></div>
    <div class="grille grille-3" id="biens-accueil">{CARTES_BIENS_ACCUEIL}</div>
    {NOTE_PRIX}
    <div class="groupe-btn"><a class="btn btn-violet" href="/biens/">Voir tous les biens</a></div>
  </div>
</section>

<section class="section" aria-labelledby="pourquoi-titre">
  <div class="conteneur deux-colonnes">
    <figure class="photo-cadre">
      <picture><source srcset="/images/netanya-falaise-1000.webp" type="image/webp"><img src="/images/netanya-falaise-1000.jpg" alt="La mer à Netanya vue depuis la promenade en haut de la falaise" width="1000" height="750" loading="lazy" decoding="async"></picture>
    </figure>
    <div>
    <span class="surtitre">Pourquoi un conseiller francophone</span>
    <h2 id="pourquoi-titre">Comprendre chaque étape, dans votre langue</h2>
    <div class="tiret" aria-hidden="true"></div>
    <p>Acheter en Israël quand on vient de France, c'est changer de langue, de banque et de règles. Les mots ne sont pas les mêmes, les étapes non plus. Mon rôle est de vous expliquer chaque étape en français, pour que vous décidiez en sachant où vous mettez les pieds.</p>
    <ul class="liste-or">
      <li>Un seul interlocuteur, en français, du premier échange à la remise des clés.</li>
      <li>Un accompagnement sur place ou à distance, selon votre situation.</li>
      <li>Une équipe autour de vous : {UNITY} travaille avec des avocats, un notaire, un expert immobilier et des courtiers en crédit.</li>
      <li>Des explications claires sur les frais, les démarches et les points de vigilance, sans promesse irréaliste.</li>
      <li>Après l'achat : remise des clés, démarches (compteurs, mairie), gestion et mise en location si vous le souhaitez.</li>
    </ul>
    </div>
  </div>
</section>

<section class="section section-blanche" aria-labelledby="guides-titre">
  <div class="conteneur">
    <span class="surtitre">Derniers articles</span>
    <h2 id="guides-titre">Mes guides pour préparer votre projet</h2>
    <div class="tiret" aria-hidden="true"></div>
    <div class="grille grille-3">{CARTES}</div>
    <p style="margin-top:1.5rem"><a href="/articles/">Voir tous les guides →</a></p>
  </div>
</section>

<section class="section section-nuit" aria-labelledby="qui-titre">
  <div class="conteneur citation-grille">
    <picture class="portrait-nuit">
      <source srcset="/images/chlomo-chemouny-480.webp 480w, /images/chlomo-chemouny-800.webp 800w" sizes="(min-width: 900px) 380px, 80vw" type="image/webp">
      <img src="/images/chlomo-chemouny-800.jpg" alt="Chlomo Chemouny, conseiller immobilier francophone à Netanya" width="800" height="800" loading="lazy" decoding="async">
    </picture>
    <div>
      <figure class="citation">
        <blockquote><p id="qui-titre">« Deux alyah, un seul sentiment : être arrivé chez moi. »</p></blockquote>
        <figcaption>Chlomo Chemouny</figcaption>
      </figure>
      <p style="margin-top:1.75rem">Je suis arrivé en Israël à l'âge de 4 ans, en 1991. J'y ai vécu, puis je suis retourné en France en 2003, avant de faire une nouvelle alyah en 2016. Cette fois, j'ai eu le sentiment d'être arrivé chez moi. Je connais donc le chemin que beaucoup de mes clients s'apprêtent à faire.</p>
      <p><a class="lien-or" href="/a-propos/">Lire mon parcours →</a></p>
    </div>
  </div>
</section>
''' + cta() + footer()
write("/", accueil)

# ================================================================ BIENS
biens_ld = {"@context": "https://schema.org", "@type": "CollectionPage", "url": SITE + "/biens/", "name": "Sélection de biens à Netanya", "inLanguage": "fr"}
page_biens = head("Appartements et penthouses à vendre à Netanya | Chlomo Chemouny",
  "Une sélection d'appartements, mini-penthouses et penthouses à vendre à Netanya : Ramat Hen, Ir Yamim, Agamim, Nof HaTayelet, Park HaYam. Accompagnement en français.",
  "/biens/", extra=[biens_ld], crumbs=[("Accueil", "/"), ("Biens", "/biens/")]) + header("biens") + heros("Biens à Netanya", "Ma sélection de biens à vendre",
  "Appartements, penthouses et maisons que j’ai choisis à Netanya, pour tous les budgets. Pour chaque bien, je vous réponds en français : visite, quartier, budget réel.", photo=("netanya-vue-balcon", "Vue sur la mer et les immeubles de Netanya depuis un balcon en hauteur")) + f'''
<section class="section">
  <div class="conteneur">
    <div class="grille grille-3" id="biens-liste">{CARTES_BIENS}</div>
    {NOTE_PRIX}
    <div class="groupe-btn"><a class="btn btn-violet" href="{BIENS["tous_les_biens"]}" rel="noopener" target="_blank">Voir tous les biens de l’agence</a><a class="btn btn-contour" href="{WA}" rel="noopener" target="_blank">{ICO["wa"]} Je cherche autre chose</a></div>
  </div>
</section>
''' + cta() + footer()
write("/biens/", page_biens)

# ================================================================ À PROPOS
apropos_ld = {"@context": "https://schema.org", "@type": "ProfilePage", "url": SITE + "/a-propos/", "inLanguage": "fr",
  "mainEntity": {"@type": "Person", "name": "Chlomo Chemouny", "alternateName": "שלמה שמעוני", "jobTitle": "Conseiller immobilier",
                 "image": SITE + "/images/chlomo-chemouny-800.jpg", "knowsLanguage": ["fr", "he"],
                 "worksFor": {"@type": "Organization", "name": UNITY, "url": UNITY_URL}, "sameAs": [FB, IG]}}
apropos = head("À propos de Chlomo Chemouny, conseiller immobilier à Netanya",
  "Mon parcours : alyah en 1991, retour en France, nouvelle alyah en 2016. Aujourd'hui conseiller immobilier francophone à Netanya, licence n° 3212993.",
  "/a-propos/", extra=[apropos_ld], crumbs=[("Accueil", "/"), ("À propos", "/a-propos/")]) + header("apropos") + heros("À propos", "Mon parcours", photo=("netanya-falaise", "La mer à Netanya vue depuis la promenade en haut de la falaise")) + f'''
<section class="section">
  <div class="conteneur apropos-grille">
    <div>
      <picture>
        <source srcset="/images/chlomo-chemouny-480.webp 480w, /images/chlomo-chemouny-800.webp 800w" sizes="(min-width: 800px) 320px, 90vw" type="image/webp">
        <img class="portrait" src="/images/chlomo-chemouny-800.jpg" alt="Chlomo Chemouny, conseiller immobilier francophone à Netanya" width="800" height="800" loading="lazy" decoding="async">
      </picture>
      <ul class="fiche-identite">
        <li><strong>Nom :</strong> Chlomo Chemouny <span lang="he" dir="rtl">(שלמה שמעוני)</span></li>
        <li><strong>Agence :</strong> {UNITY}</li>
        <li><strong>Licence :</strong> n° {LICENCE}</li>
        <li><strong>Secteur :</strong> Netanya et environs</li>
        <li><strong>Langues :</strong> français, hébreu, anglais pratique</li>
      </ul>
    </div>
    <div class="texte-long">
      <h2>Deux alyah, un seul sentiment : être arrivé chez moi</h2>
      <p>Je suis arrivé en Israël à l'âge de 4 ans, en 1991. En 2003, je suis retourné en France. En 2016, j'ai fait une nouvelle alyah. Cette fois, j'ai ressenti que j'étais arrivé chez moi.</p>
      <p>J'ai donc vécu en Israël, puis en France, puis de nouveau en Israël. Quand une famille me dit qu'elle hésite, qu'elle a peur de la langue, de la banque ou des démarches, je comprends ce qu'elle ressent, parce que j'ai connu les deux côtés.</p>

      <h2>Ce que je fais aujourd'hui</h2>
      <p>Je suis conseiller immobilier à Netanya, au sein de {UNITY}. J'accompagne les francophones qui achètent, vendent ou louent à Netanya et dans les environs, en Israël comme depuis l'étranger.</p>
      <p>Ma façon de travailler tient en trois points :</p>
      <ul class="liste-or">
        <li><strong>J'écoute d'abord.</strong> Avant de vous faire visiter, je cherche à comprendre votre projet, vos attentes et votre calendrier.</li>
        <li><strong>J'explique en français.</strong> Chaque étape, chaque mot technique, chaque frais.</li>
        <li><strong>Je reste honnête.</strong> Si un bien ne correspond pas à votre projet, je vous le dis.</li>
      </ul>

      <h2>Licence et cadre professionnel</h2>
      <ul>
        <li>Conseiller immobilier, licence de courtier en Israël n° {LICENCE}. Vous pouvez la vérifier dans le <a href="{REG}" rel="noopener" target="_blank">registre officiel des courtiers du ministère de la Justice</a>.</li>
        <li>{UNITY}, Netanya. <a href="https://unityrealestategroup.com/fr/about/" rel="noopener" target="_blank">Page de présentation de l'agence</a>.</li>
      </ul>

      <h2>Une équipe autour de vous</h2>
      <p>{UNITY} travaille avec des avocats, un notaire, un expert immobilier et des courtiers en crédit, pour que chaque étape de votre projet soit coordonnée.</p>
    </div>
  </div>
</section>
''' + cta("Parlons de votre projet", "Appelez-moi, écrivez-moi sur WhatsApp ou utilisez le formulaire. Je vous réponds en français.") + footer()
write("/a-propos/", apropos)

# ================================================================ ARTICLES (index)
articles = head("Guides immobilier Netanya et Israël en français | Chlomo Chemouny",
  "Guides en français pour acheter, investir ou s'installer à Netanya : quartiers, étapes d'achat, frais, financement, alyah. Par Chlomo Chemouny.",
  "/articles/", extra=[{"@context": "https://schema.org", "@type": "CollectionPage", "url": SITE + "/articles/", "name": "Guides immobilier à Netanya et en Israël", "inLanguage": "fr"}],
  crumbs=[("Accueil", "/"), ("Articles", "/articles/")]) + header("articles") + heros("Articles", "Guides immobilier à Netanya et en Israël",
  "Des réponses claires, en français, aux questions que me posent les familles qui achètent, vendent ou s'installent à Netanya. Chaque guide précise ses sources et ses limites. Ils ne remplacent pas l'avis d'un avocat, d'un expert-comptable ou d'un courtier en crédit.") + f'''
<section class="section">
  <div class="conteneur">
    <div class="grille grille-3">{CARTES}</div>
  </div>
</section>
''' + cta() + footer()
write("/articles/", articles)

# ================================================================ PAGES ARTICLES
for a in ARTICLES:
    corps, toc = md(a["corps"])
    toc.append(("questions-frequentes", "Questions fréquentes"))
    faq_html = "\n".join(f'<h3>{inline(q)}</h3>\n<p>{inline(r)}</p>' for q, r in a["faq"])
    lies = [x for x in ARTICLES if x["slug"] in a["lies"]]
    art_ld = {"@context": "https://schema.org", "@type": "Article", "headline": a["titre"], "description": a["desc"],
              "datePublished": a["date"], "dateModified": a["date"], "inLanguage": "fr",
              "author": {"@type": "Person", "name": "Chlomo Chemouny", "url": SITE + "/a-propos/"},
              "publisher": {"@id": SITE + "/#agent"}, "mainEntityOfPage": SITE + a["slug"],
              "image": SITE + "/images/og-image.jpg"}
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": plain(r)}} for q, r in a["faq"]]}
    brouillon = "" if ARTICLES_PUBLIES else '<p class="bandeau-brouillon">Brouillon en relecture : les passages surlignés seront complétés avant publication.</p>'
    page = head(a["seo"], a["desc"], a["slug"], og_type="article", extra=[art_ld, faq_ld], noindex=not ARTICLES_PUBLIES,
                crumbs=[("Accueil", "/"), ("Articles", "/articles/"), (a["court"], a["slug"])]) + header("articles") + f'''
<article>
  <header class="heros heros-article">
    <div class="conteneur etroit">
      <nav class="fil-ariane" aria-label="Fil d'Ariane"><ol>
        <li><a href="/">Accueil</a></li><li><a href="/articles/">Articles</a></li><li aria-current="page">{html.escape(a["court"])}</li>
      </ol></nav>
      <h1>{html.escape(a["titre"])}</h1>
      <div class="tiret" aria-hidden="true"></div>
      <p class="meta-article">Par <a href="/a-propos/">Chlomo Chemouny</a> · Publication prévue le <time datetime="{a["date"]}">{a["date_aff"]}</time> <span class="a-completer">[à confirmer]</span> · Mis à jour le <time datetime="{a["date"]}">{a["date_aff"]}</time></p>
    </div>
  </header>
  <div class="section">
    <div class="conteneur etroit">
      {brouillon}
      <figure class="photo-a-fournir" role="img" aria-label="Emplacement de la photo d'en-tête"><span class="a-completer">{html.escape(a["photo"])}</span></figure>
      <p class="intro">{inline(a["intro"])}</p>
      <nav class="sommaire" aria-labelledby="sommaire-{slug(a["court"])}">
        <h2 id="sommaire-{slug(a["court"])}">Sommaire</h2>
        <ol>{"".join(f'<li><a href="#{i}">{inline(h)}</a></li>' for i, h in toc)}</ol>
      </nav>
      <div class="contenu-article">
{corps}
        <section class="faq" aria-labelledby="questions-frequentes">
          <h2 id="questions-frequentes">Questions fréquentes</h2>
{faq_html}
        </section>
      </div>

      <section class="article-cta" aria-labelledby="cta-{slug(a["court"])}">
        <h2 id="cta-{slug(a["court"])}">On en parle ensemble ?</h2>
        <p>Téléphone et WhatsApp : <a href="tel:{TEL}">{TEL_AFF}</a> · <a href="{WA}" rel="noopener" target="_blank">WhatsApp</a></p>
      </section>
      <aside class="signature-article" aria-label="Signature de Chlomo Chemouny">
        {SIGNATURE}
        <p class="licence-sous-signature">Licence de courtier n° {LICENCE}</p>
      </aside>

      <section class="lies" aria-labelledby="lies-{slug(a["court"])}">
        <h2 id="lies-{slug(a["court"])}">À lire aussi</h2>
        <ul>{"".join(f'<li><a href="{x["slug"]}">{html.escape(x["titre"])}</a></li>' for x in lies)}</ul>
      </section>
      <p class="avertissement">Cet article donne des informations générales à la date de sa mise à jour. Les règles fiscales et juridiques évoluent : vérifiez votre situation avec un avocat, un expert-comptable ou un courtier en crédit avant toute décision.</p>
    </div>
  </div>
</article>
''' + footer()
    write(a["slug"], page)

# ================================================================ CONTACT
contact = head("Contacter Chlomo Chemouny, conseiller immobilier à Netanya",
  "Parlez-moi de votre projet à Netanya : achat, vente, location ou investissement. Réponse en français par téléphone, WhatsApp ou e-mail.",
  "/contact/", extra=[{"@context": "https://schema.org", "@type": "ContactPage", "url": SITE + "/contact/", "inLanguage": "fr", "about": {"@id": SITE + "/#agent"}}],
  crumbs=[("Accueil", "/"), ("Contact", "/contact/")]) + header("contact") + heros("Contact", "Contact", "Parlez-moi de votre projet. Je vous réponds en français.", photo=("netanya-coucher-soleil", "Coucher de soleil sur la mer depuis le front de mer de Netanya")) + f'''
<section class="section">
  <div class="conteneur contact-grille">
    <div>
      <h2>Écrivez-moi</h2>
      <form class="formulaire" name="contact" method="POST" action="/merci/" data-netlify="true" netlify-honeypot="bot-field">
        <input type="hidden" name="form-name" value="contact">
        <p class="cache"><label>Ne pas remplir : <input name="bot-field" tabindex="-1" autocomplete="off"></label></p>
        <div class="deux-col">
          <div class="champ"><label for="prenom">Prénom <span class="obligatoire" aria-hidden="true">*</span></label><input type="text" id="prenom" name="prenom" autocomplete="given-name" required></div>
          <div class="champ"><label for="nom">Nom <span class="obligatoire" aria-hidden="true">*</span></label><input type="text" id="nom" name="nom" autocomplete="family-name" required></div>
        </div>
        <div class="champ"><label for="telephone">Téléphone ou WhatsApp</label><input type="tel" id="telephone" name="telephone" autocomplete="tel"></div>
        <div class="champ"><label for="email">E-mail <span class="obligatoire" aria-hidden="true">*</span></label><input type="email" id="email" name="email" autocomplete="email" required></div>
        <div class="champ"><label for="pays">Pays de résidence</label><input type="text" id="pays" name="pays" autocomplete="country-name"></div>
        <div class="champ"><label for="projet">Votre projet</label>
          <select id="projet" name="projet">
            <option value="">Choisir…</option><option>Acheter</option><option>Vendre</option><option>Louer</option>
            <option>Investir</option><option>Préparer mon alyah</option><option>Autre</option>
          </select></div>
        <div class="champ"><label for="message">Votre message <span class="obligatoire" aria-hidden="true">*</span></label>
          <textarea id="message" name="message" required placeholder="Ville ou quartier souhaité, budget et calendrier si vous le souhaitez"></textarea></div>
        <div class="champ"><label class="case"><input type="checkbox" name="consentement" value="oui" required>
          <span>J'accepte que mes informations soient utilisées pour répondre à ma demande. <span class="obligatoire" aria-hidden="true">*</span></span></label></div>
        <button class="btn btn-violet" type="submit">Envoyer ma demande</button>
        <p class="petit">Vos informations servent uniquement à vous répondre. Voir la page <a href="/mentions-legales/">Mentions légales et confidentialité</a>. Les champs marqués * sont obligatoires.</p>
      </form>
    </div>
    <div>
      <h2>Mes coordonnées</h2>
      <ul class="coordonnees">
        <li>{ICO["tel"]}<span>Téléphone et WhatsApp : <a href="tel:{TEL}">{TEL_AFF}</a><br><span class="discret">Depuis l'étranger : {TEL_INTL}</span></span></li>
        <li>{ICO["wa"]}<a href="{WA}" rel="noopener" target="_blank">Écrire sur WhatsApp</a></li>
        <li>{ICO["tel"]}<a href="/chlomo-chemouny.vcf" download>Enregistrer mon contact dans votre téléphone</a></li>
        <li>{ICO["pin"]}<span>Bureau : {BUREAU} · sur rendez-vous</span></li>
      </ul>
      <h3 class="titre-horaires">Horaires</h3>
      <ul class="horaires">
        <li><span>Dimanche – jeudi</span><span>8 h 00 – 20 h 30</span></li>
        <li><span>Vendredi</span><span>8 h 00 – 12 h 00</span></li>
        <li><span>Chabbat</span><span>Fermé</span></li>
      </ul>
      <div class="carte-geo">
        <iframe title="Carte de Netanya (OpenStreetMap)" loading="lazy" src="https://www.openstreetmap.org/export/embed.html?bbox=34.82%2C32.27%2C34.90%2C32.35&amp;layer=mapnik"></iframe>
        <p><a href="https://www.openstreetmap.org/#map=13/32.3215/34.8532" rel="noopener" target="_blank">Agrandir la carte</a> · © contributeurs OpenStreetMap</p>
      </div>
    </div>
  </div>
</section>
''' + footer()
write("/contact/", contact)

# ================================================================ MERCI / MENTIONS / 404
write("/merci/", head("Message envoyé | Chlomo Chemouny", "Merci, votre message est bien envoyé.", "/merci/", noindex=True) + header("") +
  heros("", "Merci, votre message est bien envoyé", "Je vous réponds en français dès que possible. Pour une question urgente, écrivez-moi sur WhatsApp.",
        f'<div class="groupe-btn"><a class="btn btn-or" href="{WA}" rel="noopener" target="_blank">{ICO["wa"]} WhatsApp</a><a class="btn btn-contour-or" href="/">Retour à l\'accueil</a></div>') + footer())

mentions = head("Mentions légales et confidentialité | Chlomo Chemouny",
  "Mentions légales, licence de courtier et traitement des données du formulaire de contact.", "/mentions-legales/",
  crumbs=[("Accueil", "/"), ("Mentions légales", "/mentions-legales/")]) + header("") + heros("", "Mentions légales et confidentialité") + f'''
<section class="section"><div class="conteneur etroit texte-long">
  <h2>Éditeur du site</h2>
  <p>Chlomo Chemouny, conseiller immobilier, Netanya, Israël. Licence de courtier n° {LICENCE} (<a href="{REG}" rel="noopener" target="_blank">registre officiel</a>). Activité exercée au sein de {UNITY}. Téléphone : {TEL_AFF}.</p>
  <h2>Hébergement</h2>
  <p>Site hébergé par Netlify, Inc. (netlify.com).</p>
  <h2>Informations générales</h2>
  <p>Les informations de ce site sont générales. Elles ne constituent ni un conseil juridique, ni un conseil fiscal, ni un conseil financier. Avant toute décision, consultez un avocat, un expert-comptable ou un courtier en crédit. Les chiffres, taux et règles évoluent : vérifiez la date de mise à jour de chaque article et la source officielle indiquée.</p>
  <h2>Données personnelles</h2>
  <p>Le formulaire de contact recueille votre prénom, votre nom, votre téléphone, votre e-mail, votre pays de résidence et votre message. Ces informations servent uniquement à répondre à votre demande. Elles sont reçues par Chlomo Chemouny et traitées par l'outil de formulaires de l'hébergeur. Vous pouvez demander leur suppression par WhatsApp ou par téléphone au {TEL_AFF}. Ce site n'utilise pas d'outil de suivi publicitaire.</p>
  <h2>Droits d'auteur</h2>
  <p>Les textes et photos de ce site sont la propriété de Chlomo Chemouny.</p>
</div></section>
''' + footer()
write("/mentions-legales/", mentions)

write("/404", head("Page introuvable | Chlomo Chemouny", "Cette page n'existe pas ou a été déplacée.", "/404.html", noindex=True) + header("") +
  heros("", "Page introuvable", "Cette page n'existe pas ou a été déplacée.",
        '<div class="groupe-btn"><a class="btn btn-or" href="/">Retour à l\'accueil</a><a class="btn btn-contour-or" href="/articles/">Voir les guides</a></div>') + footer())


# ================================================================ CARTE DE VISITE DIGITALE (/carte/)
WAZE = "https://waze.com/ul?q=" + "SOHO%20Mefi%205%20Netanya"
def bouton(href, texte, he, icone="", ext=True, cls=""):
    e = ' rel="noopener" target="_blank"' if ext else ""
    return f'<a class="cv-btn {cls}" href="{href}"{e}>{icone}<span>{texte}<small lang="he" dir="rtl">{he}</small></span></a>'
AVIS_LIRE = "https://www.google.com/maps?cid=14338011496106808917&hl="
AVIS_ECRIRE = "https://g.page/r/CVXW6Vp92frGEAE/review"
NOTE_GOOGLE = ("5,0", "5.0", "14")   # vérifié le 3 déc. 2026 sur la fiche Google
CATALOGUE_WA = "https://wa.me/c/972535333122"
CLIENTS_ETRANGERS = "https://drive.google.com/file/d/1kDEkKb4OVfA8Wy7fwlsrc0_LcwAibeaK/view"
WAZE = "https://waze.com/ul?q=" + "SOHO%20Mefi%205%20Netanya"
_s = 'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"'
CVI = {
  "main": f'<svg {_s}><circle cx="9" cy="7.5" r="3"/><path d="M3 19a6 6 0 0 1 12 0"/><circle cx="17" cy="9" r="2.3"/><path d="M15.5 14.2A4.8 4.8 0 0 1 21.5 19"/></svg>',
  "langues": f'<svg {_s}><path d="M4 5h16v10H9l-5 4z"/><path d="M8.5 9h7M8.5 12h4.5"/></svg>',
  "web": f'<svg {_s}><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.6 3.8 5.6 3.8 9s-1.3 6.4-3.8 9c-2.5-2.6-3.8-5.6-3.8-9S9.5 5.6 12 3z"/></svg>',
  "fb": f'<svg {_s}><path d="M14 8h2.5V4.5H14A4 4 0 0 0 10 8.5V11H7.5v3.5H10V21h3.5v-6.5H16l.5-3.5h-3V9a1 1 0 0 1 1-1z"/></svg>',
  "ig": f'<svg {_s}><rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.2" cy="6.8" r=".6" fill="currentColor"/></svg>',
  "etoile": f'<svg {_s}><path d="M12 3.5l2.6 5.4 5.9.8-4.3 4.1 1 5.8L12 16.8 6.8 19.6l1-5.8-4.3-4.1 5.9-.8z"/></svg>',
  "stylo": f'<svg {_s}><path d="M4 20h4L19 9l-4-4L4 16z"/><path d="M13.5 6.5l4 4"/></svg>',
  "monde": f'<svg {_s}><path d="M3 18l7-2 4 2 7-2V6l-7 2-4-2-7 2z"/><path d="M10 6v10M14 8v10"/></svg>',
  "catalogue": f'<svg {_s}><rect x="4" y="4" width="7" height="7" rx="1"/><rect x="13" y="4" width="7" height="7" rx="1"/><rect x="4" y="13" width="7" height="7" rx="1"/><rect x="13" y="13" width="7" height="7" rx="1"/></svg>',
  "contact": f'<svg {_s}><circle cx="10" cy="8" r="3.5"/><path d="M3.5 20a6.5 6.5 0 0 1 13 0M19 8v6M16 11h6"/></svg>',
  "maison": f'<svg {_s}><path d="M4 11l8-6.5 8 6.5M6 9.5V20h12V9.5M10 20v-5h4v5"/></svg>',
  "partage": f'<svg {_s}><circle cx="18" cy="5.5" r="2.5"/><circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="18.5" r="2.5"/><path d="M8.2 10.8l7.6-4M8.2 13.2l7.6 4"/></svg>',
  "qr": f'<svg {_s}><rect x="4" y="4" width="6" height="6"/><rect x="14" y="4" width="6" height="6"/><rect x="4" y="14" width="6" height="6"/><path d="M14 14h2v2h-2zM18 18h2v2h-2zM14 18h2M18 14h2"/></svg>',
}

TEMOS = [
  {"nom": {"fr": "Chantal Bokobza", "en": "Chantal Bokobza", "he": "שנטל בוקובזה"}, "orig": "fr",
   "fr": "3e achat/vente avec Chlomo. Un véritable professionnel, à l'écoute de ses clients. Une sincérité et une honnêteté exceptionnelles. Il suivra votre dossier du début à la fin sans faille. Un agent immobilier rare et de toute confiance. Je vous le recommande vivement. Personne comme lui !",
   "en": "My 3rd purchase/sale with Chlomo. A true professional who listens to his clients. Exceptional sincerity and honesty. He will follow your file from start to finish, flawlessly. A rare and completely trustworthy real estate agent. I highly recommend him. There is no one like him!",
   "he": "העסקה השלישית שלי (קנייה/מכירה) עם שלמה. איש מקצוע אמיתי, קשוב ללקוחות שלו. כנות ויושר יוצאי דופן. הוא ילווה את התיק שלכם מההתחלה ועד הסוף, בלי פשרות. סוכן נדל״ן נדיר ואמין לחלוטין. ממליצה בחום. אין עוד כמוהו!"},
  {"nom": {"fr": "Isabelle Fitoussi", "en": "Isabelle Fitoussi", "he": "איזבל פיטוסי"}, "orig": "fr",
   "fr": "Un grand merci à notre agent immobilier Chlomo ! Nous tenons à remercier chaleureusement Chlomo pour son professionnalisme, sa gentillesse et sa disponibilité. Il a été à notre écoute, toujours présent et de très bon conseil. Une personne de confiance, sérieuse et agréable, qui accompagne ses clients avec beaucoup d'attention. Nous le recommandons vivement à toutes les personnes qui recherchent un agent immobilier compétent et humain.",
   "en": "A big thank you to our real estate agent Chlomo! We warmly thank Chlomo for his professionalism, kindness and availability. He listened to us, was always there and gave excellent advice. A trustworthy, serious and pleasant person who guides his clients with great care. We highly recommend him to anyone looking for a competent and caring real estate agent.",
   "he": "תודה גדולה לסוכן הנדל״ן שלנו, שלמה! אנחנו מודים לשלמה מכל הלב על המקצועיות, האדיבות והזמינות. הוא הקשיב לנו, היה תמיד שם ונתן עצות מצוינות. אדם אמין, רציני ונעים, שמלווה את לקוחותיו בתשומת לב רבה. אנחנו ממליצים עליו בחום לכל מי שמחפש סוכן נדל״ן מקצועי ואנושי."},
  {"nom": {"fr": "Anastasya Kossyrev", "en": "Anastasya Kossyrev", "he": "אנסטסיה קוסירב"}, "orig": "en",
   "fr": "Nous avons vécu une très belle expérience avec Chlomo pour la vente de notre appartement. Il a toujours été très poli, professionnel et attentif. Il a pris le temps de nous expliquer chaque détail, a été extrêmement réactif et toujours disponible pour répondre à nos questions. Il a réussi à conclure la vente dans les délais que nous souhaitions, ce qui était particulièrement important pour nous. Nous recommandons vivement Chlomo à toute personne qui cherche un agent immobilier compétent et fiable !",
   "en": "We had a wonderful experience working with Chlomo on the sale of our condo. He was always very polite, professional, and attentive. He took the time to explain every detail of the process, was extremely responsive, and was always available to answer our questions. He also managed to complete the sale within our preferred timeframe, which was especially important to us. We highly recommend Chlomo to anyone looking for a knowledgeable and reliable real estate agent!",
   "he": "חווינו חוויה נהדרת עם שלמה במכירת הדירה שלנו. הוא תמיד היה מנומס מאוד, מקצועי וקשוב. הוא הקדיש זמן להסביר כל פרט בתהליך, הגיב במהירות והיה זמין לכל שאלה. הוא גם הצליח לסגור את המכירה בלוח הזמנים שרצינו, מה שהיה חשוב לנו במיוחד. ממליצים בחום על שלמה לכל מי שמחפש סוכן נדל״ן בקיא ואמין!"},
  {"nom": {"fr": "Itay Pirani", "en": "Itay Pirani", "he": "Itay Pirani"}, "orig": "he",
   "fr": "Chlomo est bien plus qu'un conseiller immobilier : c'est un vrai partenaire. Il m'a accompagné pas à pas dans l'achat du bien, disponible, professionnel, rigoureux et surtout humain. Grâce à lui, la transaction s'est déroulée sans accroc et en toute confiance. Je le recommande vivement à tous ceux qui cherchent un accompagnement professionnel, fiable et bienveillant.",
   "en": "Chlomo is much more than a real estate advisor: he is a true partner. He guided me step by step through the purchase: available, professional, thorough and above all human. Thanks to him, the deal went smoothly and with complete peace of mind. I highly recommend him to anyone looking for professional, reliable and caring support.",
   "he": "שלמה הוא הרבה מעבר ליועץ נדל״ן — הוא שותף אמיתי לתהליך. ליווה אותי צעד אחר צעד ברכישת הנכס, היה זמין, מקצועי, יסודי, ובעיקר אנושי. בזכותו העסקה התנהלה בצורה חלקה ובתחושת ביטחון מלאה. ממליץ בחום לכל מי שמחפש ליווי מקצועי, אמין ואכפתי בעולם הנדל״ן."},
  {"nom": {"fr": "Ronit Sela", "en": "Ronit Sela", "he": "רונית סלע"}, "orig": "he",
   "fr": "Nous avons rencontré une personne merveilleuse, sensible, qui parle d'égal à égal et très à l'écoute de nos besoins. J'ai ressenti son énergie positive et lui ai fait confiance immédiatement. Bien sûr, je n'ai pas été déçue : le premier appartement que nous avons vu m'a plu et je l'ai acheté. Je recommande vivement !",
   "en": "We met a wonderful, sensitive person who speaks to you as an equal and really listens to your needs. I felt his positive energy and trusted him right away. Of course I was not disappointed: I liked the first apartment we saw, and I bought it. Highly recommended!",
   "he": "פגשנו אדם מקסים, רגיש, מדבר בגובה העיניים ומאוד קשוב לצרכים שלנו. הרגשתי את האנרגיה החיובית שלו ובטחתי בו מיד. כמובן שלא התאכזבתי והדירה הראשונה שראינו מצאה חן בעיניי וקניתי אותה. ממליצה בחום!!!"},
  {"nom": {"fr": "Shlomit Faradian", "en": "Shlomit Faradian", "he": "Shlomit Faradian"}, "orig": "he",
   "fr": "Un niveau au-dessus de tous les autres. Un service aimable et professionnel, qui tient compte des besoins des acheteurs et reste très à l'écoute des vendeurs. En bref, pour une bonne expérience d'achat ou de vente, je recommande vivement !",
   "en": "A level above everyone else. Kind and professional service that takes into account the buyers' needs and is very attentive to the sellers. In short, for a good buying or selling experience, I highly recommend him!",
   "he": "שלמה שמעוני – יועץ נדל״ן, רמה אחת מעל כולם. שירות אדיב ומקצועי, מתחשב גם בצרכי הקונים וגם קשוב מאוד למוכרים. בקיצור, מי שמחפש חוויה טובה בקנייה או מכירה – ממליצה בחום!"},
]
TRAD = {"fr": {"en": "traduit de l'anglais", "he": "traduit de l'hébreu"},
        "en": {"fr": "translated from French", "he": "translated from Hebrew"},
        "he": {"fr": "תורגם מצרפתית", "en": "תורגם מאנגלית"}}
def temo_html(x, lg):
    note = f' <span class="cv-trad">({TRAD[lg][x["orig"]]})</span>' if x["orig"] != lg else ""
    return f'<blockquote class="cv-temo"><div class="cv-etoiles" aria-hidden="true">★★★★★</div><p>{x[lg]}</p><footer>— {x["nom"][lg]}{note}</footer></blockquote>'

T = {
 "fr": dict(
  dir="ltr", hl="fr", chemin="/carte/", installer="Ajouter ma carte sur mon écran", astuce_ios="Pour garder ma carte sur votre écran : touchez Partager, puis « Sur l’écran d’accueil ».", slogan="L'immobilier, c'est avant tout une histoire humaine.",
  titre="Chlomo Chemouny · שלמה שמעוני – Carte de visite",
  desc="Carte de visite digitale de Chlomo Chemouny, conseiller immobilier francophone à Netanya, Unity Real Estate Group.",
  nom_haut="שלמה שמעוני", nom="Chlomo Chemouny", metier="Conseiller immobilier francophone · Netanya",
  licence=f"Numéro de licence {LICENCE}", note=f"{NOTE_GOOGLE[0]} · {NOTE_GOOGLE[2]} avis Google",
  wa_msg="Bonjour Chlomo, je vous écris depuis votre carte de visite. J'aimerais avoir des renseignements.",
  wa="WhatsApp", appeler="Appeler", site="Mon site", biens="Biens à vendre", avis="Avis Google", laisser="Laisser un avis",
  etrangers="Clients étrangers", catalogue="Catalogue WhatsApp", itin="Itinéraire bureau", enregistrer="Enregistrer le contact",
  apropos_t="À propos de moi",
  apropos=["Je m'appelle Chlomo Chemouny, conseiller immobilier à Netanya et alentours. J'accompagne des résidents israéliens et étrangers dans l'achat et la vente de biens, dans le neuf comme dans l'ancien, ainsi qu'en immobilier commercial.",
           "Je travaille de manière ciblée, rigoureuse et transparente : de l'analyse initiale et la vérification du bien à une négociation précise, jusqu'à une transaction claire et sécurisée.",
           "Je connais le marché local et les besoins des clients qui viennent de l'étranger. Je vous accompagne en français et en hébreu, et en anglais pratique. Parlez-moi de votre projet."],
  atouts=[("main", "Accompagnement personnel", "Pour chaque client"), ("langues", "Français, hébreu", "Et anglais pratique"),
          ("monde", "Israël et étranger", "Visites vidéo, suivi à distance"), ("maison", "Le bien qui vous correspond", "Neuf, ancien, commercial")],
  props_t="Mes propriétés", glisser="Faites glisser pour voir les photos →", selection="Voir la sélection et les prix →",
  vendus_t="Propriétés vendues", vendu="Vendu", temos_t="Témoignages clients", avis_tous="Voir tous les avis Google",
  faq_t="Questions fréquentes",
  faq=[("Comment se déroule l'accompagnement pour acheter ou vendre un bien ?", "Je vous accompagne à chaque étape : définition du besoin, sélection des biens, vérifications, négociation et coordination jusqu'à la signature. Un suivi clair, professionnel et transparent, pour un processus simple et sécurisé."),
       ("Travaillez-vous avec des clients qui vivent à l'étranger ?", "Oui. Je travaille avec des clients israéliens et français, et j'accompagne particulièrement les acheteurs de l'étranger qui veulent acquérir un bien en Israël de manière sûre, avec des biens qui correspondent à leurs besoins. Visites vidéo possibles sur WhatsApp."),
       ("Combien de temps faut-il pour vendre un appartement ?", "Cela dépend de l'emplacement, du prix et de la demande. Avec un prix juste et une démarche professionnelle, la vente se fait le plus souvent dans un délai raisonnable. Mon objectif : vendre, et vendre dans les meilleures conditions pour vous."),
       ("Pourquoi travailler avec vous plutôt qu'avec un autre agent ?", "Je connais le marché de Netanya et des environs, et j'accompagne de nombreux résidents étrangers de A à Z : vérification du bien, négociation, suivi et transparence. Vous avez un interlocuteur unique, en français, qui défend vos intérêts.")],
  form_t="Acheter ou vendre ? Parlons-en", form_p="Laissez vos coordonnées : je vous rappelle rapidement pour parler de votre projet.",
  projet="Votre projet", choix=[("Acheter", "Acheter"), ("Vendre", "Vendre"), ("Louer / mettre en location", "Louer"), ("Investir", "Investir")],
  f_nom="Nom et prénom", f_tel="Téléphone (avec indicatif)", f_tel_ph="+33 6… ou 05…", f_msg="En quelques mots (facultatif)",
  f_msg_ph="Ex. : 4 pièces vue mer, budget… ou : je vends un 5 pièces à Ir Yamim", f_env="Envoyer ma demande",
  partage_t="Vous connaissez quelqu'un qui achète ou vend ?", partage_p="Partagez ma carte, je m'occuperai bien de lui.",
  partager="Partager", codes="Codes QR", copie="Lien copié ✓",
  qr_carte="Ma carte", qr_carte_p="Scannez pour ouvrir ma carte", qr_contact="Mon contact", qr_contact_p="Scannez pour m'enregistrer dans vos contacts",
  rdv="sur rendez-vous", horaires="Dim.–jeu. 8 h–20 h 30 · Ven. 8 h–12 h", bureau=BUREAU),
 "en": dict(
  dir="ltr", hl="en", chemin="/carte/en/", installer="Add my card to your home screen", astuce_ios="To keep my card on your screen: tap Share, then “Add to Home Screen”.", slogan="Real estate is, above all, about people.",
  titre="Chlomo Chemouny – Real estate advisor in Netanya – Business card",
  desc="Digital business card of Chlomo Chemouny, French-speaking real estate advisor in Netanya, Unity Real Estate Group.",
  nom_haut="שלמה שמעוני", nom="Chlomo Chemouny", metier="Real estate advisor · Netanya",
  licence=f"Licence number {LICENCE}", note=f"{NOTE_GOOGLE[1]} · {NOTE_GOOGLE[2]} Google reviews",
  wa_msg="Hello Chlomo, I am writing to you from your business card. I would like some information.",
  wa="WhatsApp", appeler="Call", site="My website", biens="Properties for sale", avis="Google reviews", laisser="Leave a review",
  etrangers="International clients", catalogue="WhatsApp catalogue", itin="Directions to office", enregistrer="Save contact",
  apropos_t="About me",
  apropos=["My name is Chlomo Chemouny, real estate advisor in Netanya and the surrounding area. I help Israeli and foreign residents buy and sell property, new and second-hand, as well as commercial real estate.",
           "I work in a focused, rigorous and transparent way: from the initial analysis and verification of the property, through precise negotiation, to a clear and secure transaction.",
           "I know the local market and the needs of clients coming from abroad. I work in French and Hebrew, and I can also help you in English. Tell me about your project."],
  atouts=[("main", "Personal guidance", "For every client"), ("langues", "French, Hebrew", "And working English"),
          ("monde", "Israel and abroad", "Video visits, remote follow-up"), ("maison", "The right property for you", "New, resale, commercial")],
  props_t="My properties", glisser="Swipe to see the photos →", selection="See the selection and prices (in French) →",
  vendus_t="Sold properties", vendu="Sold", temos_t="Client testimonials", avis_tous="See all Google reviews",
  faq_t="Frequently asked questions",
  faq=[("How does the process work when I want to buy or sell a property?", "I accompany you at every stage: defining your needs, selecting properties, checks, negotiation and coordination through to signing. Clear, professional and transparent follow-up, for a simple and secure process."),
       ("Do you work with clients who live abroad?", "Yes. I work with Israeli and French clients, and I especially help buyers from abroad who want to buy a property in Israel safely, with properties that match their needs. Video visits are possible on WhatsApp."),
       ("How long does it take to sell an apartment?", "It depends on the location, the price and demand. With a fair price and a professional approach, the sale usually happens within a reasonable time. My goal: to sell, and to sell on the best terms for you."),
       ("Why work with you rather than another agent?", "I know the Netanya market and the surrounding area, and I guide many foreign residents from A to Z: property checks, negotiation, follow-up and transparency. You have a single contact who protects your interests.")],
  form_t="Buying or selling? Let's talk", form_p="Leave your details: I will call you back quickly to discuss your project.",
  projet="Your project", choix=[("Acheter", "Buy"), ("Vendre", "Sell"), ("Louer / mettre en location", "Rent"), ("Investir", "Invest")],
  f_nom="Full name", f_tel="Phone (with country code)", f_tel_ph="+1… / +44… / 05…", f_msg="A few words (optional)",
  f_msg_ph="E.g. 4 rooms, sea view, budget… or: I am selling a 5-room apartment", f_env="Send my request",
  partage_t="Do you know someone who is buying or selling?", partage_p="Share my card, I will take good care of them.",
  partager="Share", codes="QR codes", copie="Link copied ✓",
  qr_carte="My card", qr_carte_p="Scan to open my card", qr_contact="My contact", qr_contact_p="Scan to save me in your contacts",
  rdv="by appointment", horaires="Sun–Thu 8:00–20:30 · Fri 8:00–12:00", bureau="Unity Real Estate Group, 5 Mefi St, SOHO complex, Netanya"),
 "he": dict(
  dir="rtl", hl="iw", chemin="/carte/he/", installer="הוסיפו את הכרטיס שלי למסך הבית", astuce_ios="כדי לשמור את הכרטיס במסך: לחצו על שיתוף ואז „הוספה למסך הבית”.", slogan='נדל"ן זה קודם כל אנשים.',
  titre="שלמה שמעוני – יועץ נדל״ן בנתניה – כרטיס ביקור",
  desc="כרטיס ביקור דיגיטלי של שלמה שמעוני, יועץ נדל״ן בנתניה, Unity Real Estate Group.",
  nom_haut="Chlomo Chemouny", nom="שלמה שמעוני", metier="יועץ נדל״ן · נתניה",
  licence=f"מספר רישיון {LICENCE}", note=f"{NOTE_GOOGLE[1]} · {NOTE_GOOGLE[2]} חוות דעת בגוגל",
  wa_msg="שלום שלמה, אני פונה אליך מכרטיס הביקור הדיגיטלי שלך. אשמח לקבל פרטים.",
  wa="וואטסאפ", appeler="התקשרו", site="האתר שלי", biens="נכסים למכירה", avis="חוות דעת בגוגל", laisser="כתבו חוות דעת",
  etrangers="לקוחות מחו״ל", catalogue="קטלוג וואטסאפ", itin="ניווט למשרד", enregistrer="שמירת איש קשר",
  apropos_t="קצת עליי",
  apropos=["שמי שלמה שמעוני, יועץ נדל״ן בנתניה ובסביבה. אני מלווה תושבי ישראל ותושבי חוץ ברכישה ובמכירה של נכסים, חדש ויד שנייה, וגם בנדל״ן מסחרי.",
           "אני עובד באופן ממוקד, מדויק ושקוף: מהניתוח הראשוני ובדיקת הנכס, דרך משא ומתן מדויק, ועד עסקה ברורה ובטוחה.",
           "אני מכיר את השוק המקומי ואת הצרכים של לקוחות שמגיעים מחו״ל. אני עובד בעברית ובצרפתית, וגם באנגלית. דברו איתי על הפרויקט שלכם."],
  atouts=[("main", "ליווי אישי", "לכל לקוח"), ("langues", "עברית, צרפתית", "וגם אנגלית"),
          ("monde", "ישראל וחו״ל", "סיורי וידאו, ליווי מרחוק"), ("maison", "הנכס שמתאים לכם", "חדש, יד שנייה, מסחרי")],
  props_t="הנכסים שלי", glisser="← החליקו לתמונות נוספות", selection="← למבחר הנכסים והמחירים (בצרפתית)",
  vendus_t="נכסים שנמכרו", vendu="נמכר", temos_t="המלצות לקוחות", avis_tous="לכל חוות הדעת בגוגל",
  faq_t="שאלות נפוצות",
  faq=[("איך מתנהל תהליך הליווי כשאני רוצה לקנות או למכור נכס?", "אני מלווה אתכם בכל שלב: הגדרת הצורך, בחירת הנכסים, בדיקות, משא ומתן ותיאום עד החתימה. ליווי ברור, מקצועי ושקוף, לתהליך פשוט ובטוח."),
       ("האם אתה עובד עם לקוחות שגרים בחו״ל?", "כן. אני עובד עם לקוחות ישראלים וצרפתים, ומלווה במיוחד רוכשים מחו״ל שרוצים לקנות נכס בישראל באופן בטוח, עם נכסים שמתאימים לצרכים שלהם. אפשר גם סיורי וידאו בוואטסאפ."),
       ("כמה זמן לוקח למכור דירה?", "זה תלוי במיקום, במחיר ובביקוש. עם מחיר נכון ועבודה מקצועית, המכירה מתבצעת לרוב בזמן סביר. המטרה שלי: למכור, ולמכור בתנאים הטובים ביותר עבורכם."),
       ("למה לעבוד איתך ולא עם סוכן אחר?", "אני מכיר את שוק נתניה והסביבה, ומלווה תושבי חוץ רבים מא׳ ועד ת׳: בדיקת הנכס, משא ומתן, ליווי ושקיפות. יש לכם איש קשר אחד ששומר על האינטרסים שלכם.")],
  form_t="קונים או מוכרים? בואו נדבר", form_p="השאירו פרטים ואחזור אליכם בהקדם כדי לדבר על הפרויקט שלכם.",
  projet="הפרויקט שלכם", choix=[("Acheter", "לקנות"), ("Vendre", "למכור"), ("Louer / mettre en location", "להשכיר"), ("Investir", "להשקיע")],
  f_nom="שם מלא", f_tel="טלפון", f_tel_ph="05…", f_msg="כמה מילים (לא חובה)",
  f_msg_ph="לדוגמה: 4 חדרים עם נוף לים, תקציב… או: אני מוכר דירת 5 חדרים", f_env="שליחת הפנייה",
  partage_t="מכירים מישהו שקונה או מוכר נכס?", partage_p="שתפו את הכרטיס שלי, אדאג לו היטב.",
  partager="שיתוף", codes="קודי QR", copie="הקישור הועתק ✓",
  qr_carte="הכרטיס שלי", qr_carte_p="סרקו כדי לפתוח את הכרטיס", qr_contact="איש הקשר שלי", qr_contact_p="סרקו כדי לשמור אותי באנשי הקשר",
  rdv="בתיאום מראש", horaires="א׳–ה׳ 8:00–20:30 · ו׳ 8:00–12:00", bureau="Unity Real Estate Group, מפי 5, מתחם סוהו, נתניה"),
}

def cvb(href, ico, texte, ext=True):
    e = ' rel="noopener" target="_blank"' if ext else ""
    return f'<a class="cv-btn" href="{href}"{e}>{ico}<span>{texte}</span></a>'

def _slide(src, alt, badge=""):
    b = f'<span class="cv-badge">{badge}</span>' if badge else ""
    return f'<figure class="cv-slide"><img src="{src}" alt="{alt}" loading="lazy">{b}</figure>'

def carte_visite(lg):
    t = T[lg]
    ext = lambda h: ' lang="fr" dir="ltr"' if lg != "fr" else ""
    wa = "https://wa.me/972535333122?text=" + urllib.parse.quote(t["wa_msg"])
    avis = AVIS_LIRE + t["hl"]
    langues = "".join(f'<a href="{T[k]["chemin"]}"{" aria-current=\"page\"" if k == lg else ""} lang="{k}">{lbl}</a>' for k, lbl in (("he", "עב"), ("fr", "FR"), ("en", "EN")))
    prestige = "\n".join([_slide(f"/images/carte/prestige-{i}.jpg", f"{t['props_t']} – {i}") for i in range(1, 7)] + [_slide(f"/images/carte/bien-{i}.jpg", f"{t['props_t']} – {i + 6}") for i in range(1, 8)])
    vendus = "\n".join(_slide(f"/images/carte/vendu-{i}.jpg", f"{t['vendus_t']} – {i}", t["vendu"]) for i in range(1, 5))
    temos = "\n".join(temo_html(x, lg) for x in TEMOS)
    faq = "\n".join(f'<details class="cv-faq"><summary>{q}</summary><p>{r}</p></details>' for q, r in t["faq"])
    atouts = "\n".join(f'<li>{CVI[i]}<strong>{a}</strong><span>{b}</span></li>' for i, a, b in t["atouts"])
    choix = "\n".join(f'<label><input type="radio" name="projet" value="{v}"{" required" if n == 0 else ""}><span>{l}</span></label>' for n, (v, l) in enumerate(t["choix"]))
    apropos = "\n".join(f"<p>{p}</p>" for p in t["apropos"])
    alternates = "\n".join(f'<link rel="alternate" hreflang="{k if k != "he" else "he"}" href="{SITE}{T[k]["chemin"]}">' for k in T)
    return f"""<!DOCTYPE html>
<html lang="{lg}" dir="{t['dir']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t['titre']}</title>
<meta name="description" content="{t['desc']}">
<meta name="robots" content="noindex, follow">
<link rel="canonical" href="{SITE}{t['chemin']}">
{alternates}
<meta name="theme-color" content="#26215B">
<link rel="icon" href="/images/favicon.svg" type="image/svg+xml">
<meta property="og:title" content="{t['titre']}">
<meta property="og:description" content="{t['desc']}">
<meta property="og:image" content="{SITE}/images/og-image.jpg">
<meta property="og:url" content="{SITE}{t['chemin']}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Montserrat:wght@500;600;700&family=Heebo:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/css/carte.css">
<link rel="manifest" href="/carte/manifest.webmanifest">
<link rel="apple-touch-icon" href="/images/carte/apple-touch-icon.png">
</head>
<body>
<main class="cv">
  <header class="cv-couverture">
    <img class="cv-couv-fond" src="/images/netanya-coucher-soleil-1000.jpg" alt="" aria-hidden="true">
    <nav class="cv-langues" aria-label="Langue">{langues}</nav>
    <img class="cv-logo" src="/images/logo-unity-or.png" alt="by Unity Real Estate Group" width="263" height="160">
  </header>

  <section class="cv-identite">
    <img class="cv-photo" src="/images/chlomo-chemouny-480.webp" alt="{t['nom']}" width="480" height="480">
    <p class="cv-he" lang="{'fr' if lg == 'he' else 'he'}" dir="{'ltr' if lg == 'he' else 'rtl'}">{t['nom_haut']}</p>
    <h1>{t['nom']}</h1>
    <p class="cv-titre">{t['metier']}</p>
    <p class="cv-slogan">{t['slogan']}</p>
    <p class="cv-lieu" dir="ltr">{UNITY}</p>
    <p class="cv-licence">{t['licence']}</p>
    <a class="cv-note" href="{avis}" rel="noopener" target="_blank"><span class="cv-etoiles" aria-hidden="true">★★★★★</span> <span>{t['note']}</span></a>

    <div class="cv-principaux">
      <a class="cv-gros cv-or" href="{wa}" rel="noopener" target="_blank">{ICO["wa"]}<span>{t['wa']}</span></a>
      <a class="cv-gros" href="tel:{TEL}">{ICO["tel"]}<span>{t['appeler']}</span></a>
    </div>

    <div class="cv-grille">
      {cvb("/", CVI["web"], t['site'], ext=False)}
      {cvb("/biens/", CVI["maison"], t['biens'], ext=False)}
      {cvb(avis, CVI["etoile"], t['avis'])}
      {cvb(AVIS_ECRIRE, CVI["stylo"], t['laisser'])}
      {cvb(FB, CVI["fb"], "Facebook")}
      {cvb(IG, CVI["ig"], "Instagram")}
      {cvb(CLIENTS_ETRANGERS, CVI["monde"], t['etrangers'])}
      {cvb(CATALOGUE_WA, CVI["catalogue"], t['catalogue'])}
    </div>
    <div class="cv-grille cv-grille-1">{cvb(WAZE, ICO["pin"], t['itin'])}</div>

    <a class="cv-enregistrer" href="/chlomo-chemouny.vcf">{CVI["contact"]}<span>{t['enregistrer']}</span></a>
    <button class="cv-installer" type="button" id="installer" hidden><img src="/images/carte/icone-192.png?v=3" alt="" width="28" height="28"><span>{t['installer']}</span></button>
    <p class="cv-astuce" id="astuce-ios" hidden>{t['astuce_ios']}</p>
  </section>

  <section class="cv-bloc">
    <h2>{t['apropos_t']}</h2>
    {apropos}
    <ul class="cv-atouts">
{atouts}
    </ul>
  </section>

  <section class="cv-bloc">
    <h2>{t['props_t']}</h2>
    <div class="cv-carrousel">
{prestige}
    </div>
    <p class="cv-glisser">{t['glisser']}</p>
    <a class="cv-lien" href="/biens/">{t['selection']}</a>
  </section>

  <section class="cv-bloc">
    <h2>{t['vendus_t']}</h2>
    <div class="cv-carrousel">
{vendus}
    </div>
  </section>

  <section class="cv-bloc">
    <h2>{t['temos_t']}</h2>
    <div class="cv-temos">
{temos}
    </div>
    <a class="cv-avis" href="{avis}" rel="noopener" target="_blank">{CVI["etoile"]}<span>{t['avis_tous']}</span></a>
    <a class="cv-avis" href="{AVIS_ECRIRE}" rel="noopener" target="_blank">{CVI["stylo"]}<span>{t['laisser']}</span></a>
  </section>

  <section class="cv-bloc">
    <h2>{t['faq_t']}</h2>
{faq}
  </section>

  <section class="cv-bloc">
    <h2>{t['form_t']}</h2>
    <p>{t['form_p']}</p>
    <form class="cv-form" name="carte" method="POST" action="/merci/" data-netlify="true" netlify-honeypot="bot-field">
      <input type="hidden" name="form-name" value="carte">
      <input type="hidden" name="langue" value="{lg}">
      <p hidden><label>Ne pas remplir <input name="bot-field"></label></p>
      <fieldset class="cv-choix"><legend>{t['projet']}</legend>
{choix}
      </fieldset>
      <label>{t['f_nom']}<input name="nom" autocomplete="name" required></label>
      <label>{t['f_tel']}<input name="telephone" type="tel" autocomplete="tel" placeholder="{t['f_tel_ph']}" dir="ltr" required></label>
      <label>{t['f_msg']}<textarea name="message" rows="3" placeholder="{t['f_msg_ph']}"></textarea></label>
      <button type="submit">{t['f_env']}</button>
    </form>
  </section>

  <section class="cv-bloc cv-partage">
    <h2>{t['partage_t']}</h2>
    <p>{t['partage_p']}</p>
    <div class="cv-principaux">
      <button class="cv-gros cv-or" type="button" id="partager">{CVI["partage"]}<span>{t['partager']}</span></button>
      <button class="cv-gros" type="button" id="qr-bouton" aria-expanded="false" aria-controls="qr">{CVI["qr"]}<span>{t['codes']}</span></button>
    </div>
    <div id="qr" class="cv-qr" hidden>
      <figure><img src="/images/carte/qr-carte.svg" alt="QR {t['qr_carte']}" width="180" height="180"><figcaption><strong>{t['qr_carte']}</strong>{t['qr_carte_p']}</figcaption></figure>
      <figure><img src="/images/carte/qr-contact.svg" alt="QR {t['qr_contact']}" width="180" height="180"><figcaption><strong>{t['qr_contact']}</strong>{t['qr_contact_p']}</figcaption></figure>
    </div>
  </section>

  <footer class="cv-pied">
    <div class="cv-signature">
      <img class="cv-sig-nom" src="/images/signature-nom.png" alt="Chlomo Chemouny, conseiller immobilier francophone, Netanya" width="408" height="101">
      <span class="cv-sig-trait" aria-hidden="true"></span>
      <img class="cv-sig-unity" src="/images/signature-unity.png" alt="by Unity Real Estate Group" width="263" height="160">
    </div>
    <p><span dir="ltr">{TEL_INTL}</span> · {t['bureau']} · {t['rdv']}</p>
    <p>{t['horaires']}</p>
  </footer>
</main>
<script>
{{
  const b = document.getElementById('partager');
  b.addEventListener('click', async () => {{
    const url = '{SITE}{t['chemin']}';
    try {{
      if (navigator.share) {{ await navigator.share({{ title: document.title, url }}); }}
      else {{ await navigator.clipboard.writeText(url); b.querySelector('span').textContent = '{t['copie']}'; }}
    }} catch (e) {{}}
  }});
  const q = document.getElementById('qr-bouton'), z = document.getElementById('qr');
  q.addEventListener('click', () => {{ z.hidden = !z.hidden; q.setAttribute('aria-expanded', String(!z.hidden)); }});
  if ('serviceWorker' in navigator) {{ navigator.serviceWorker.register('/carte/sw.js', {{ scope: '/carte/' }}).catch(() => {{}}); }}
  const ib = document.getElementById('installer'); let dp = null;
  window.addEventListener('beforeinstallprompt', e => {{ e.preventDefault(); dp = e; ib.hidden = false; }});
  ib.addEventListener('click', async () => {{ if (!dp) return; dp.prompt(); await dp.userChoice; dp = null; ib.hidden = true; }});
  window.addEventListener('appinstalled', () => {{ ib.hidden = true; }});
  const ios = /iphone|ipad|ipod/i.test(navigator.userAgent), standalone = window.navigator.standalone || matchMedia('(display-mode: standalone)').matches;
  if (ios && !standalone) document.getElementById('astuce-ios').hidden = false;
}}
</script>
</body>
</html>
"""

for _lg in T:
    write(T[_lg]["chemin"], carte_visite(_lg))

# ================================================================ carte de contact (vCard)
open(f"{OUT}/chlomo-chemouny.vcf", "w", newline="\r\n").write(f"""BEGIN:VCARD
VERSION:3.0
N:Chemouny;Chlomo;;;
FN:Chlomo Chemouny
ORG:{UNITY}
TITLE:Conseiller immobilier francophone – Netanya
TEL;TYPE=CELL,VOICE:{TEL}
URL:{SITE}/
ADR;TYPE=WORK:;;5 Mefi St., SOHO;Netanya;;;Israel
NOTE:Licence de courtier n° {LICENCE}
END:VCARD
""")

# ================================================================ robots / sitemap / netlify
open(f"{OUT}/robots.txt", "w").write(f"User-agent: *\nAllow: /\nDisallow: /merci/\n\nSitemap: {SITE}/sitemap.xml\n")
pages = ["/", "/biens/", "/a-propos/", "/articles/", "/contact/", "/mentions-legales/"] + ([a["slug"] for a in ARTICLES] if ARTICLES_PUBLIES else [])
urls = "\n".join(f"  <url><loc>{SITE}{p}</loc><lastmod>{MAJ}</lastmod></url>" for p in pages)
open(f"{OUT}/sitemap.xml", "w").write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n')
open(os.devnull, "w").write('''[build]
  publish = "."

[[headers]]
  for = "/*"
  [headers.values]
    X-Content-Type-Options = "nosniff"
    Referrer-Policy = "strict-origin-when-cross-origin"
    X-Frame-Options = "SAMEORIGIN"

[[headers]]
  for = "/*.vcf"
  [headers.values]
    Content-Type = "text/vcard; charset=utf-8"

[[headers]]
  for = "/images/*"
  [headers.values]
    Cache-Control = "public, max-age=604800"
''')
print("ok")
