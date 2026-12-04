# L'Atelier de la Beaute by Coiffode : genere les pages SEO a partir de index.html (en-tete, pied et sections reutilises),
# plus sitemap.xml, robots.txt et 404.html.
# Usage : python -I pages-seo.py   (relancer apres toute modification de index.html)
import io, json, os, re

ICI = os.path.dirname(os.path.abspath(__file__))
SITE = 'https://shigyn.github.io/atelierbeaute/'
DOSSIER = '/atelierbeaute/'     # chemin du site sur GitHub Pages (pour la page 404)
APERCU = True                   # False a la mise en ligne : robots.txt ouvert

MENU = {'#prestations': 'prestations/', '#tarifs': 'tarifs/', '#zone': 'coiffeuse-domicile-genlis/'}
ANCRES_ACCUEIL = ('#rituels', '#realisations', '#avis', '#faq', '#contact')
ETIQUETTE = 'sur-titre'
CTA = '<a class="bouton bouton-plein" href="https://coiffode.booksy.com/" target="_blank" rel="noopener">Réserver en ligne</a>'
BOUTON_404 = 'bouton bouton-plein'

FAQ_PRESTA = [
    ('Quelles prestations sont possibles à domicile ?', 'Toute la coiffure (coupe femme, homme et enfant, couleur, balayage, mèches, ombré, soins), les soins du visage et du corps, l’épilation des sourcils, le maquillage, la coiffure de mariée et le vernis semi-permanent.'),
    ('Utilisez-vous des produits naturels ?', 'Oui en partie : couleurs végétales, soins botaniques et rituels du visage inspirés du miel et des trésors de la ruche.'),
    ('Peut-on coiffer toute la famille en une fois ?', 'Oui : le forfait Essentiel Domicile réunit la coupe de madame, de monsieur et d’un enfant en un seul rendez-vous.'),
]
FAQ_TARIFS = [
    ('Le déplacement est-il compris ?', 'Oui, autour de Genlis et Longeault-Pluvault. Pour une commune plus éloignée, demandez simplement.'),
    ('Comment payer ?', 'Directement à la fin du rendez-vous. Les modes de paiement acceptés sont précisés à la réservation.'),
    ('Y a-t-il des offres ?', 'Oui, régulièrement : les offres du moment et la carte complète sont sur la page de réservation Booksy.'),
]
FAQ_ZONE = [
    ('Dans quelles communes vous déplacez-vous ?', 'Genlis, Longeault-Pluvault, Izier, Tart, Varanges, Fauverney, Aiserey, Bretenière et les villages alentour, en Côte-d’Or.'),
    ('Faut-il prévoir quelque chose à la maison ?', 'Une chaise et un point d’eau suffisent : Aude arrive avec son matériel, ses produits et protège votre sol.'),
    ('Quels sont les horaires ?', 'Lundi de 14 h à 18 h 30, mardi et vendredi de 9 h à 18 h, jeudi de 9 h à 17 h 30, samedi de 9 h à 15 h. Fermé le mercredi et le dimanche.'),
]

FAQ_MARIAGE = [
    ('Faites-vous un essai avant le mariage ?', 'Oui : un essai coiffure et maquillage avant le jour J, pour caler ensemble la coiffure, le maquillage et le timing.'),
    ('Coiffez-vous aussi les proches de la mariée ?', 'Oui : mamans, témoins, demoiselles d’honneur et enfants, le même matin, sur le lieu de préparation.'),
    ('Combien coûte une coiffure de mariée ?', 'Le prix dépend de la coiffure, du maquillage et du nombre de personnes : Aude vous fait un devis après un premier échange.'),
    ('Quand réserver ?', 'Le plus tôt possible : les samedis de la saison des mariages partent vite.'),
]
FAQ_SOINS = [
    ('Un soin du visage à domicile, comment ça se passe ?', 'Aude installe son matériel chez vous ; vous n’avez qu’à vous allonger. Comptez de 30 minutes à 1 h 30 selon le rituel.'),
    ('Quel soin choisir ?', 'Le Rituel Douceur pour une première fois ou une peau stressée, le Cocon Miel pour le soin signature, Défense Urbaine pour un teint terne, Éclat de la Ruche pour nourrir en profondeur.'),
    ('Faites-vous l’épilation des sourcils ?', 'Oui : épilation et création de sourcils, adaptées à la forme de votre visage.'),
]

PAGES = [
    dict(chemin='prestations/', titre='Coiffure, soins du visage, maquillage et ongles à domicile près de Genlis | L’Atelier de la Beauté',
         description='Coupe, couleur, balayage, soins du visage aux trésors de la ruche, maquillage de mariée et semi-permanent : toutes les prestations d’Aude, à domicile autour de Genlis.',
         sur='Prestations', h1='Toutes les prestations, chez vous',
         intro='Coiffure, esthétique et maquillage : l’institut vient à vous, autour de Genlis et Longeault-Pluvault.',
         blocs=[('section', 'prestations', None), ('section', 'rituels', None), ('section', 'realisations', None)], faq=FAQ_PRESTA, fil='Prestations'),
    dict(chemin='tarifs/', titre='Tarifs coiffure et esthétique à domicile, Genlis | L’Atelier de la Beauté by Coiffode',
         description='Les tarifs de L’Atelier de la Beauté : coupe dès 17 €, couleur dès 63 €, balayage dès 78 €, soins du visage dès 39 €, semi-permanent 40 €. Déplacement compris autour de Genlis.',
         sur='Tarifs', h1='Les tarifs, déplacement compris',
         intro='Une sélection des prestations les plus demandées. Toute la carte est sur la page de réservation.',
         blocs=[('section', 'tarifs', None), ('section', 'avis', None)], faq=FAQ_TARIFS, fil='Tarifs'),
    dict(chemin='coiffeuse-domicile-genlis/', titre='Coiffeuse et esthéticienne à domicile à Genlis et alentours | L’Atelier de la Beauté',
         description='Coiffeuse, esthéticienne et maquilleuse à domicile à Genlis, Longeault-Pluvault, Izier, Tart, Varanges, Fauverney, Aiserey et Bretenière. 4,9/5 sur 22 avis. Réservation en ligne.',
         sur='À domicile', h1='Coiffeuse et esthéticienne à domicile à Genlis',
         intro='Pas de trajet, pas d’attente : Aude vient chez vous avec son matériel, dans tout le secteur de Genlis.',
         blocs=[('section', 'zone', None), ('section', 'avis', None), ('section', 'contact', None)], faq=FAQ_ZONE, fil='À domicile'),
    dict(chemin='coiffure-maquillage-mariage/', titre='Coiffure et maquillage de mariée à domicile, Genlis et Côte-d’Or | L’Atelier de la Beauté',
         description='Coiffure et maquillage de la mariée et de ses proches, avec essai avant le jour J, sur votre lieu de préparation autour de Genlis (Côte-d’Or). Devis sur demande.',
         sur='Mariage', h1='Coiffure et maquillage de mariée, chez vous',
         intro='Le matin du mariage, Aude vient sur votre lieu de préparation et s’occupe de la mariée et de ses proches.',
         blocs=[('texte', '''<h2>Comment ça se passe</h2>
<ol>
<li><b>Un premier échange</b> : votre robe, le style voulu, le nombre de personnes à coiffer et maquiller.</li>
<li><b>L’essai</b> : coiffure et maquillage testés avant le jour J, pour être sûre du résultat.</li>
<li><b>Le jour J</b> : Aude arrive avec tout son matériel sur votre lieu de préparation, chez vous ou à la salle.</li>
</ol>
<h2>Pour la mariée et ses proches</h2>
<p>Chignon, coiffure bouclée, tresses, maquillage lumineux qui tient toute la journée : pour la mariée, mais aussi les mamans, les témoins et les enfants d’honneur. Tout le monde est prêt au même endroit, sans courir d’un salon à l’autre.</p>''', None), ('section', 'realisations', None), ('section', 'avis', None)], faq=FAQ_MARIAGE, fil='Mariage'),
    dict(chemin='soins-visage-domicile/', titre='Soins du visage et esthéticienne à domicile près de Genlis | L’Atelier de la Beauté',
         description='Soins du visage aux trésors de la ruche (dès 39 €), massage crânien, épilation et création de sourcils, semi-permanent : une esthéticienne à domicile autour de Genlis.',
         sur='Esthétique à domicile', h1='Soins du visage et esthétique à domicile',
         intro='Un vrai moment de détente sans sortir de chez vous : Aude apporte la cabine dans votre salon.',
         blocs=[('section', 'rituels', None), ('texte', '''<h2>Les autres soins</h2>
<ul>
<li><b>Massage crânien et massage du dos</b>, pour relâcher les tensions.</li>
<li><b>Épilation et création de sourcils</b>, selon la forme de votre visage.</li>
<li><b>Vernis semi-permanent</b> mains (40 €) et pieds (37 €).</li>
<li><b>Morphoconseil</b> : la coupe et les couleurs qui vous vont vraiment.</li>
</ul>''', None), ('section', 'avis', None)], faq=FAQ_SOINS, fil='Soins du visage'),
]

NL = '\n'
import datetime
JOUR = datetime.date.today().isoformat()

# ------------------------------------------------------------------ outils
def element(html, tag, ident):
    m = re.search(r'<%s\b[^>]*\bid="%s"[^>]*>' % (tag, re.escape(ident)), html)
    if not m:
        raise SystemExit('introuvable : %s#%s' % (tag, ident))
    pos, prof = m.end(), 1
    motif = re.compile(r'<(/?)%s\b' % tag)
    while prof:
        n = motif.search(html, pos)
        prof += -1 if n.group(1) else 1
        pos = n.end()
    return html[m.start():html.index('>', pos) + 1]

AUTRES = ('soins-visage-domicile/', 'coiffure-maquillage-mariage/')

def pages_cibles():
    return set(v.split('#')[0] for v in MENU.values()) | set(AUTRES)

def reecrire_liens(bloc, prefixe):
    """Ancres devenues pages -> prefixe + page ; pages deja relatives -> prefixe + page ; ancres de l'accueil -> prefixe + ancre."""
    for ancre, page in MENU.items():
        bloc = bloc.replace('href="%s"' % ancre, 'href="%s%s"' % (prefixe, page))
    if prefixe:
        for page in pages_cibles():
            bloc = re.sub(r'href="(?!\.\./|https?:)%s' % re.escape(page), 'href="%s%s' % (prefixe, page), bloc)
        for ancre in ANCRES_ACCUEIL:
            bloc = bloc.replace('href="%s"' % ancre, 'href="%s%s"' % (prefixe, ancre))
        bloc = bloc.replace('href="#haut"', 'href="%s"' % prefixe)
    return bloc

def faq_html(faq):
    items = (NL + '      ').join('<details class="revele"><summary>%s</summary><p>%s</p></details>' % (q, a) for q, a in faq)
    return ('  <section class="faq">' + NL + '    <h2 class="faq-titre revele">Questions fréquentes</h2>' + NL
            + '    <div class="faq-liste">' + NL + '      ' + items + NL + '    </div>' + NL + '  </section>')

def jsonld(o):
    return '<script type="application/ld+json">%s</script>' % json.dumps(o, ensure_ascii=False)

def ecrire(chemin, texte):
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    io.open(chemin, 'w', encoding='utf-8', newline='').write(texte)

# ------------------------------------------------------------------ accueil
src = io.open(os.path.join(ICI, 'index.html'), encoding='utf-8').read()
tete = src[src.index('<header class="tete"'):src.index('</header>') + 9]
accueil = src.replace(tete, reecrire_liens(tete, ''))
if 'rel="canonical"' not in accueil:
    accueil = accueil.replace('<meta name="description"', '<link rel="canonical" href="%s">' % SITE + NL + '<meta name="description"', 1)
ecrire(os.path.join(ICI, 'index.html'), accueil)
src = accueil

head = src[:src.index('</head>')]
head = re.sub(r'<script type="application/ld\+json">.*?</script>\n?', '', head, flags=re.S)
head = re.sub(r'<link rel="canonical" href="[^"]*">\n?', '', head)
corps_debut = src[src.index('<body>'):src.index('<main id="haut">')]
corps_fin = src[src.index('</main>'):]

def entete_page(titre, description, canonical, prefixe_css):
    h = head
    h = re.sub(r'<title>.*?</title>', '<title>%s</title>' % titre, h)
    h = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % description, h)
    h = re.sub(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="%s">' % titre, h)
    h = re.sub(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="%s">' % description, h)
    if canonical:
        h = h.replace('<meta name="description"', '<link rel="canonical" href="%s">' % canonical + NL + '<meta name="description"', 1)
    return re.sub(r'href="style\.css', 'href="%sstyle.css' % prefixe_css, h)

# ------------------------------------------------------------------ sous-pages
for p in PAGES:
    r = '../'
    h = entete_page(p['titre'], p['description'], SITE + p['chemin'], r)
    ld = [
        {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Accueil', 'item': SITE},
            {'@type': 'ListItem', 'position': 2, 'name': p['fil'], 'item': SITE + p['chemin']}]},
        {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in p['faq']]},
    ]
    h += NL.join(jsonld(o) for o in ld) + NL

    debut = reecrire_liens(corps_debut, r)
    actuelle = 'href="%s%s"' % (r, p['chemin'])
    debut = debut.replace(actuelle, actuelle + ' aria-current="page"', 1)

    blocs = []
    for tag, ident, enveloppe in p['blocs']:
        if tag == 'texte':
            blocs.append('  <section class="texte-seo revele">' + NL + ident + NL + '  </section>')
            continue
        b = element(src, tag, ident)
        b = ('  <section class="%s">' % enveloppe + NL + '    ' + b + NL + '  </section>') if enveloppe else '  ' + b
        blocs.append(reecrire_liens(b, r))

    entete = ('  <nav class="ariane" aria-label="Fil d’Ariane"><a href="%s">Accueil</a><span aria-current="page">%s</span></nav>' % (r, p['fil']) + NL
              + '  <header class="page-entete">' + NL
              + '    <p class="%s">%s</p>' % (ETIQUETTE, p['sur']) + NL
              + '    <h1>%s</h1>' % p['h1'] + NL
              + '    <p>%s</p>' % p['intro'] + NL
              + '    ' + CTA + NL + '  </header>')
    fin = reecrire_liens(corps_fin, r).replace('src="app.js', 'src="%sapp.js' % r)
    blocs = [b.replace('src="photos/', 'src="%sphotos/' % r) for b in blocs]
    debut = debut.replace('src="photos/', 'src="%sphotos/' % r)
    fin = fin.replace('src="photos/', 'src="%sphotos/' % r)
    html = (h + '</head>' + NL + debut + '<main id="haut">' + NL + entete + NL + NL
            + (NL + NL).join(blocs) + NL + NL + faq_html(p['faq']) + NL + fin)
    ecrire(os.path.join(ICI, p['chemin'], 'index.html'), html)

# ------------------------------------------------------------------ sitemap, robots, 404
urls = [SITE] + [SITE + p['chemin'] for p in PAGES]
ecrire(os.path.join(ICI, 'sitemap.xml'),
       '<?xml version="1.0" encoding="UTF-8"?>' + NL + '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + NL
       + NL.join('  <url><loc>%s</loc><lastmod>%s</lastmod></url>' % (u, JOUR) for u in urls) + NL + '</urlset>' + NL)

robots = ('# Apercu : site cache aux moteurs. A la mise en ligne, mettre APERCU = False dans pages-seo.py.' + NL
          + 'User-agent: *' + NL + 'Disallow: /' + NL) if APERCU else ('User-agent: *' + NL + 'Allow: /' + NL)
ecrire(os.path.join(ICI, 'robots.txt'), robots + NL + 'Sitemap: %ssitemap.xml' % SITE + NL)

h404 = entete_page('Page introuvable | ' + re.search(r'<title>(.*?)</title>', head).group(1).split(' : ')[0],
                   'Cette page n’existe pas ou a changé d’adresse.', None, DOSSIER)
if '<meta name="robots"' not in h404:
    h404 = h404.replace('<title>', '<meta name="robots" content="noindex">' + NL + '<title>', 1)
debut404 = reecrire_liens(corps_debut, DOSSIER).replace('src="photos/', 'src="%sphotos/' % DOSSIER)
html404 = (h404 + '</head>' + NL + debut404 + '<main id="haut">' + NL
           + '  <header class="page-entete page-404">' + NL
           + '    <p class="%s">Erreur 404</p>' % ETIQUETTE + NL
           + '    <h1>Cette page n’existe pas</h1>' + NL
           + '    <p>Le lien est peut-être ancien, ou la page a changé d’adresse.</p>' + NL
           + '    <a class="%s" href="%s">Revenir à l’accueil</a>' % (BOUTON_404, DOSSIER) + NL
           + '  </header>' + NL + reecrire_liens(corps_fin, DOSSIER).replace('src="photos/', 'src="%sphotos/' % DOSSIER).replace('src="app.js', 'src="%sapp.js' % DOSSIER))
ecrire(os.path.join(ICI, '404.html'), html404)
print('%d pages + accueil, sitemap.xml, robots.txt, 404.html' % len(PAGES))
