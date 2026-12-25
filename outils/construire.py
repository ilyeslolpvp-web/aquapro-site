#!/usr/bin/env python3
"""Fabrique le site : pages services/villes, conseils publiés, liens de l'accueil, plan du site.
Sources : contenu/pages.json et articles-publies/*.html. Résultat : dossier site/."""
import re,json,html,datetime,pathlib
R=pathlib.Path(__file__).resolve().parent.parent; S=R/'site'; U='https://aquapro-express.fr'
home=(S/'index.html').read_text(encoding='utf-8')
grab=lambda p:re.search(p,home,re.S).group(0)
symbols=grab(r'<svg width="0" height="0".*?</svg>\n')
header=grab(r'<header class="top">.*?</header>').replace('href="#accueil"','href="/"')
wa=grab(r'<a class="wa".*?</a>'); bar=grab(r'<div class="bar">.*?</div>'); trust=grab(r'<div class="trust">.*?</div>')
fonts=grab(r'<link rel="stylesheet" href="https://fonts[^>]*>')
P=json.loads((R/'contenu/pages.json').read_text(encoding='utf-8')); nav={p['slug']:p['nav'] for p in P}
MOIS='janvier février mars avril mai juin juillet août septembre octobre novembre décembre'.split()
def fr(d): y,m,j=map(int,d.split('-')); return f"{'1er' if j==1 else j} {MOIS[m-1]} {y}"
def lire(f):
    t,b=f.read_text(encoding='utf-8').split('\n---\n',1)
    a=dict(l.split(': ',1) for l in t.strip().split('\n')); a['corps']=b.strip()
    a['slug']=re.sub(r'^\d+-','',f.stem); return a
A=sorted((lire(f) for f in (R/'articles-publies').glob('*.html')),key=lambda a:(a['date'],a['slug']),reverse=True)
esc=lambda t:html.escape(t,quote=True)
def ul(items): return '<ul class="links">'+''.join(f'<li><a href="{h}">{t}</a></li>' for h,t in items)+'</ul>'
def liens(cur=None,titre='h2'):
    g=lambda k:[(f"/{p['slug']}/",p['nav']) for p in P if p['grp']==k and p['slug']!=cur]
    o=f'<div class="lk"><h3>Services</h3>{ul(g("service"))}</div><div class="lk"><h3>Villes</h3>{ul(g("ville"))}</div>'
    if A:
        o+='<div class="lk"><h3>Conseils</h3>'+ul([(f"/conseils/{a['slug']}/",esc(a['titre'])) for a in A if a['slug']!=cur][:3]+[('/conseils/','Tous les conseils')])+'</div>'
    return o
def ecrire(chemin,titre,desc,ld,corps):
    url=f'{U}/{chemin}/'; d=S/chemin; d.mkdir(parents=True,exist_ok=True); t,ds=esc(titre),esc(desc)
    (d/'index.html').write_text(f'''<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{t}</title>
<meta name="description" content="{ds}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{t}"><meta property="og:description" content="{ds}"><meta property="og:url" content="{url}"><meta property="og:type" content="website"><meta property="og:locale" content="fr_FR">
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
{fonts}
<link rel="stylesheet" href="/pages.css">
</head><body class="page">
{symbols}{header}
<main>
{corps}
</main>
<footer><div class="wrap"><p><strong>AquaPro Express 24/7</strong> · Ilyes Boughanemi, entrepreneur individuel · 71 rue de Paris, 93380 Pierrefitte-sur-Seine</p><p>07 49 83 67 82 · aquapro.express@gmail.com · SIRET 999 839 061 00010</p></div></footer>
{bar}
{wa}
</body></html>
''',encoding='utf-8')
PRO={"@type":"Plumber","name":"AquaPro Express 24/7","url":U+"/","telephone":"+33749836782","address":{"@type":"PostalAddress","streetAddress":"71 rue de Paris","addressLocality":"Pierrefitte-sur-Seine","postalCode":"93380","addressCountry":"FR"}}
def fil(*e): return {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i,"name":n,"item":U+u} for i,(n,u) in enumerate((('Accueil','/'),)+e,1)]}
CTA='<div class="ctas"><a class="btn btn-main" href="tel:+33749836782"><svg><use href="#i-phone"/></svg>07 49 83 67 82</a><a class="btn btn-line" href="/#devis"><svg><use href="#i-msg"/></svg>Demander un devis gratuit</a></div>'
for p in P:
    svc=''.join(f'<div class="svc"><h3>{a}</h3><p>{b}</p></div>' for a,b in p['cards'])
    pr=''.join(f'<div class="price"><span>{a}</span><b><small>dès</small>{b} €</b></div>' for a,b in p['prices'])
    faq=''.join(f'<details class="qa"><summary>{a}</summary><p>{b}</p></details>' for a,b in p['faq'])
    ld=[{"@context":"https://schema.org","@type":"Service","serviceType":p['service'],"name":p['h1'],"url":f"{U}/{p['slug']}/","areaServed":p['area'],"provider":PRO},fil((p['nav'],f"/{p['slug']}/"))]
    ecrire(p['slug'],p['title'],p['desc'],ld,f'''<section class="hero"><div class="wrap">
<p class="crumb"><a href="/">Accueil</a> › {p['nav']}</p>
<h1>{p['h1']}</h1>
<p class="lead">{p['lead']}</p>
<div class="perks"><span class="promo"><b>-10 %</b> sur votre 1re intervention</span><span class="perk">Déplacement inclus</span></div>
{CTA}
</div></section>
{trust}
<section><div class="wrap"><div class="head"><h2>{p['cards_h']}</h2></div><div class="services">{svc}</div></div></section>
<section class="pro"><div class="wrap"><div class="head"><h2>{p['txt_h']}</h2></div><div class="txt">{p['txt']}</div></div></section>
<section><div class="wrap"><div class="head"><h2>Tarifs indicatifs</h2><p>Le prix exact est annoncé avant de commencer.</p></div>
<div class="prices">{pr}</div>
<p class="pnote">Déplacement et main-d'œuvre inclus, pièces en plus. Week-end et jours fériés : +15&nbsp;%. Nuit (0&nbsp;h-7&nbsp;h) : +25&nbsp;%. Diagnostic seul, sans travaux : 49&nbsp;€. TVA non applicable, art. 293 B du CGI. <a href="/tarif-plombier-paris/">Voir tous les tarifs</a></p></div></section>
<section class="faq"><div class="wrap"><div class="head"><h2>Questions fréquentes</h2></div>{faq}</div></section>
<section><div class="wrap"><div class="head"><h2>Voir aussi</h2></div>{liens(p['slug'])}</div></section>''')
for a in A:
    u=f"/conseils/{a['slug']}/"
    ld=[{"@context":"https://schema.org","@type":"Article","headline":a['titre'],"description":a['description'],"datePublished":a['date'],"inLanguage":"fr","mainEntityOfPage":U+u,"author":{"@type":"Person","name":"Ilyes Boughanemi"},"publisher":PRO},fil(('Conseils','/conseils/'),(a['titre'],u))]
    ecrire('conseils/'+a['slug'],a['titre']+' | AquaPro' if len(a['titre'])<52 else a['titre'],a['description'],ld,f'''<section class="hero"><div class="wrap">
<p class="crumb"><a href="/">Accueil</a> › <a href="/conseils/">Conseils</a></p>
<h1>{esc(a['titre'])}</h1>
<p class="lead">{esc(a['description'])}</p>
<p class="crumb">Par Ilyes, plombier · <time datetime="{a['date']}">{fr(a['date'])}</time></p>
</div></section>
<section class="pro"><div class="wrap"><article class="txt art">{a['corps']}</article>
<div class="welcome"><p><strong>Besoin d'un plombier ?</strong><small>Paris, 92, 93, 94 et 95. Prix annoncé avant de commencer. Voir : <a class="plain" href="/{a['service']}/">{nav[a['service']]}</a></small></p><a href="tel:+33749836782">07 49 83 67 82</a></div></div></section>
<section><div class="wrap"><div class="head"><h2>Voir aussi</h2></div>{liens(a['slug'])}</div></section>''')
if A:
    li=''.join(f'<div class="svc"><h3><a href="/conseils/{a["slug"]}/">{esc(a["titre"])}</a></h3><p>{esc(a["description"])}</p></div>' for a in A)
    ecrire('conseils','Conseils de plombier : fuites, WC, chauffe-eau | AquaPro','Conseils simples d\'un plombier : fuite, WC bouché, chauffe-eau, dégât des eaux, prix et arnaques à éviter.',[fil(('Conseils','/conseils/'))],f'''<section class="hero"><div class="wrap">
<p class="crumb"><a href="/">Accueil</a> › Conseils</p><h1>Conseils de plombier</h1>
<p class="lead">Les bons gestes, les prix et les pièges à éviter, expliqués simplement.</p></div></section>
<section><div class="wrap"><div class="services">{li}</div></div></section>
<section class="pro"><div class="wrap"><div class="head"><h2>Voir aussi</h2></div>{liens()}</div></section>''')
bloc=f'<!--LIENS--><section class="pro" id="pages"><div class="wrap"><div class="head"><h2>Tous mes services</h2></div>{liens()}</div></section><!--/LIENS-->'
home2,n=re.subn(r'<!--LIENS-->.*?<!--/LIENS-->',lambda m:bloc,home,flags=re.S); assert n==1
(S/'index.html').write_text(home2,encoding='utf-8')
urls=['/']+[f"/{p['slug']}/" for p in P]+(['/conseils/'] if A else [])
x=''.join(f'  <url><loc>{U}{u}</loc></url>\n' for u in urls)+''.join(f"  <url><loc>{U}/conseils/{a['slug']}/</loc><lastmod>{a['date']}</lastmod></url>\n" for a in A)
(S/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+x+'</urlset>\n',encoding='utf-8')
print(len(P),'pages,',len(A),'articles')
