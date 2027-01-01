#!/usr/bin/env python3
"""Fabrique tout le dossier site/ à partir de contenu/ et articles-publies/. Ne pas modifier site/*.html à la main."""
import re,json,html,pathlib,shutil
R=pathlib.Path(__file__).resolve().parent.parent; S=R/'site'; U='https://aquapro-express.fr'; C=R/'contenu'
lire_=lambda n:(C/n).read_text(encoding='utf-8')
logo,form,compteur=lire_('logo.svg'),lire_('formulaire.html'),lire_('compteur.html')
P=json.loads(lire_('pages.json')); nav={p['slug']:p['nav'] for p in P}
MOIS='janvier février mars avril mai juin juillet août septembre octobre novembre décembre'.split()
def fr(d): y,m,j=map(int,d.split('-')); return f"{'1er' if j==1 else j} {MOIS[m-1]} {y}"
def lire(f):
    t,b=f.read_text(encoding='utf-8').split('\n---\n',1); a=dict(l.split(': ',1) for l in t.strip().split('\n'))
    a['corps']=b.strip(); a['slug']=re.sub(r'^\d+-','',f.stem); return a
A=sorted((lire(f) for f in (R/'articles-publies').glob('*.html')),key=lambda a:(a['date'],a['slug']),reverse=True)
esc=lambda t:html.escape(t,quote=True)
nu=lambda t:html.unescape(re.sub('<[^>]+>','',t)).replace('\xa0',' ')
PH='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linejoin="round"/></svg>'
CK='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12.5l5 5L20 6.5" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>'
tel=lambda t='07 49 83 67 82',c='tel':f'<a class="{c}" href="tel:+33749836782">{PH}{t}</a>'
WA='https://wa.me/33749836782?text=Bonjour%2C%20j%27ai%20besoin%20d%27un%20plombier.'
FAITS=f'<ul class="facts"><li>{CK}Déplacement inclus</li><li>{CK}24h/24, 7j/7</li><li>{CK}-10&nbsp;% la première fois</li></ul>'
IMG='<picture><source media="(max-width:640px)" srcset="/img/plombier-paris-cuivre-mobile.webp"><img src="/img/plombier-paris-cuivre.webp" width="2000" height="1125" alt="Tuyaux en cuivre soudés et vanne à levier sur un mur bleu" fetchpriority="high"></picture>'
MAPS='https://www.google.com/maps?cid=13145319179939378051'
PRO={"@type":"Plumber","@id":U+"/#plombier","name":"AquaPro Express 24/7","url":U+"/","logo":U+"/icon-512.png","image":U+"/img/partage.jpg","hasMap":MAPS,"sameAs":[MAPS],"telephone":"+33749836782","email":"aquapro.express@gmail.com","priceRange":"69 € - 249 €","currenciesAccepted":"EUR","founder":{"@type":"Person","name":"Ilyes Boughanemi","jobTitle":"Plombier"},"address":{"@type":"PostalAddress","streetAddress":"71 rue de Paris","addressLocality":"Pierrefitte-sur-Seine","postalCode":"93380","addressRegion":"Île-de-France","addressCountry":"FR"}}
def ld_(*n): return json.dumps({"@context":"https://schema.org","@graph":list(n)},ensure_ascii=False).replace('</','<\\/')
def fil(*e): return {"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i,"name":n,"item":U+u} for i,(n,u) in enumerate((('Accueil','/'),)+e,1)]}
def faqld(f): return {"@type":"FAQPage","mainEntity":[{"@type":"Question","name":nu(q),"acceptedAnswer":{"@type":"Answer","text":nu(r)}} for q,r in f]}
faqh=lambda f:''.join(f'<details><summary>{q}</summary><p>{r}</p></details>' for q,r in f)
def liens(cur=None,sv=None):
    li=lambda x:''.join(f'<li><a href="{h}">{t}</a></li>' for h,t in x)
    g=lambda k:[(f"/{p['slug']}/",p['nav']) for p in P if p['grp']==k and p['slug']!=cur]
    sv=sv or cur; c=[(f"/conseils/{a['slug']}/",esc(a['titre'])) for a in sorted(A,key=lambda a:a['service']!=sv) if a['slug']!=cur][:5]+[('/conseils/','Tous les conseils')] if A else []
    return f'<section class="pg"><div class="w g"><div><h3>Mes services</h3><ul>{li(g("service"))}</ul></div><div><h3>Mes zones</h3><ul>{li(g("ville"))}</ul></div>'+(f'<div><h3>Conseils</h3><ul>{li(c)}</ul></div>' if c else '')+'</div></section>'
def page(chemin,titre,desc,ld,corps,js='',robots=''):
    url=f'{U}/{chemin}/' if chemin else U+'/'; t,ds=esc(titre),esc(desc)
    pied='<li><a href="/">Plombier à Paris et Pierrefitte</a></li>'+''.join(f'<li><a href="/{p["slug"]}/">{p["nav"]}</a></li>' for p in P)+('<li><a href="/conseils/">Conseils</a></li>' if A else '')+'<li><a href="/mentions-legales/">Mentions légales</a></li>'
    h=f'''<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{t}</title>
<meta name="description" content="{ds}">{robots}
<link rel="canonical" href="{url}">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/icon-192.png" type="image/png" sizes="192x192">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<meta property="og:site_name" content="AquaPro Express 24/7"><meta property="og:title" content="{t}"><meta property="og:description" content="{ds}"><meta property="og:url" content="{url}"><meta property="og:type" content="website"><meta property="og:locale" content="fr_FR"><meta property="og:image" content="{U}/img/partage.jpg"><meta name="twitter:card" content="summary_large_image">
<meta name="google-site-verification" content="gIo6vLSyLF3xmL3rJkcDPfZC8tDGGzKaDA3JcBPVAKw">
<meta name="theme-color" content="#0A1F3A">
<link rel="preload" href="/fonts/sg.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/style.css">
<script type="application/ld+json">{ld}</script>
</head><body>
<header class="top"><div class="w"><a class="logo" href="/">{logo}<b>AquaPro<small>Express 24/7</small></b></a><nav aria-label="Menu"><a href="/#services">Services</a><a href="/tarif-plombier-paris/">Tarifs</a><a href="/#zones">Zones</a>{'<a href="/conseils/">Conseils</a>' if A else ''}<a href="/#devis">Devis gratuit</a></nav>{tel()}</div></header>
<main>
{corps}
</main>
<footer><div class="w"><p><a href="https://g.page/r/CYNzarMljm22EBM/review" rel="noopener">Déjà client ? Laissez votre avis sur Google</a></p><ul>{pied}</ul><p>AquaPro Express 24/7, Ilyes Boughanemi, entrepreneur individuel. 71 rue de Paris, 93380 Pierrefitte-sur-Seine. 07 49 83 67 82. aquapro.express@gmail.com. SIRET 999 839 061 00010. TVA non applicable, art. 293 B du CGI.</p></div></footer>
<div class="bar">{tel('Appeler')}<a class="wa2" href="{WA}" target="_blank" rel="noopener">WhatsApp</a></div>
{compteur}{js}</body></html>
'''
    m=h.index('<main>'); n=h.index('</main>'); h=h[:m]+re.sub(r'>[^<]+',lambda x:re.sub(r' ([:?!;»])','\xa0\\1',x[0]).replace('« ','«\xa0'),h[m:n])+h[n:]  # espaces insécables
    d=S/chemin; d.mkdir(parents=True,exist_ok=True); (d/'index.html').write_text(h,encoding='utf-8')
REAL=json.loads(lire_('realisations.json'))
def chantiers(L,titre,intro=''):  # photos : site/img/chantier-<nom>.webp, carrées 900 px
    if not L: return ''
    fig=lambda n,l,a:f'<figure><img src="/img/chantier-{n}.webp" width="900" height="900" alt="{esc(a)}" loading="lazy"><figcaption>{esc(l)}</figcaption></figure>'
    return f'<section class="re" id="realisations"><div class="w"><div class="hd"><h2>{titre}</h2>{intro}</div><div class="rl">'+''.join(f'<article><div class="ps n{len(c["photos"])}">{"".join(fig(*x) for x in c["photos"])}</div><h3>{esc(c["titre"])}</h3><p>{esc(c["texte"])}</p></article>' for c in L)+'</div></div></section>'
CTA=f'<div class="cta">{tel(c="tel xl")}<a class="sec" href="/#devis">Devis gratuit</a></div>'
NOTE='Prix TTC, déplacement et main-d\'œuvre compris, pièces en plus. Sur rendez-vous en semaine : sans supplément. Week-end et jours fériés : +15&nbsp;%. Urgence, de 7&nbsp;h à minuit : +30&nbsp;€. De minuit à 7&nbsp;h : +50&nbsp;% et +30&nbsp;€, même le week-end. Devis gratuit. Diagnostic sur place sans travaux : 49&nbsp;€.'
for p in P:
    u=f"/{p['slug']}/"
    ld=ld_({"@type":"Service","serviceType":p['service'],"name":p['h1'],"description":p['desc'],"url":U+u,"areaServed":p['area'],"provider":{"@id":U+"/#plombier"},"offers":[{"@type":"Offer","itemOffered":{"@type":"Service","name":a},"priceSpecification":{"@type":"PriceSpecification","minPrice":int(b),"priceCurrency":"EUR"}} for a,b in p['prices']]},PRO,fil((p['nav'],u)),faqld(p['faq']))
    tub='<section class="old"><img src="/img/tuyaux-plomb-acier-cuivre-per.webp" width="1800" height="790" alt="Tuyau en plomb avec nœud de soudure, tuyau en acier rouillé, tuyau en cuivre soudé et tube PER rouge" loading="lazy"></section>' if p['slug']=='tuyauterie-cuivre-plomb-paris' else ''
    page(p['slug'],p['title'],p['desc'],ld,f'''<div class="hero in">{IMG}<div class="w"><p class="crumb"><a href="/">Accueil</a> › {p['nav']}</p><h1>{p['h1']}</h1><p>{p['lead']}</p>{CTA}{FAITS}</div></div>
<section><div class="w"><div class="hd"><h2>{p['cards_h']}</h2></div><ul class="cards">{''.join(f'<li><h3>{a}</h3><p>{b}</p></li>' for a,b in p['cards'])}</ul></div></section>
{tub}{chantiers([c for c in REAL if p['slug'] in c['pages']],'Un exemple de mon travail' if sum(p['slug'] in c['pages'] for c in REAL)==1 else 'Des exemples de mon travail')}<section style="padding-top:0"><div class="w"><div class="txt"><h2>{p['txt_h']}</h2>{p['txt']}{''.join(f'<h2>{a}</h2>{b}' for a,b in p['plus'])}</div></div></section>
<section class="pr z"><div class="w"><div class="hd"><h2>Tarifs indicatifs</h2><p>{NOTE} {'' if p['slug']=='tarif-plombier-paris' else '<a href="/tarif-plombier-paris/">Voir tous les tarifs</a>'}</p><p class="n"><b>-10&nbsp;% sur votre première intervention.</b> Dites-le simplement au téléphone.</p></div><dl>{''.join(f'<div><dt>{a}</dt><dd>dès {b} €</dd></div>' for a,b in p['prices'])}</dl></div></section>
<section class="fq"><div class="w"><h2>Vos questions</h2><div>{faqh(p['faq'])}</div></div></section>
{liens(p['slug'])}''')
tab=lambda h:h.replace('<table>','<div class="tw"><table>').replace('</table>','</table></div>')
assert all(a['service'] in nav for a in A)
for a in A:
    u=f"/conseils/{a['slug']}/"
    ld=ld_({"@type":"Article","headline":a['titre'],"description":a['description'],"datePublished":a['date'],"dateModified":a.get('maj',a['date']),"inLanguage":"fr","image":U+"/img/partage.jpg","mainEntityOfPage":U+u,"author":{"@type":"Person","name":"Ilyes Boughanemi","jobTitle":"Plombier"},"publisher":{"@id":U+"/#plombier"}},PRO,fil(('Conseils','/conseils/'),(a['titre'],u)))
    page('conseils/'+a['slug'],a['titre']+(' | AquaPro' if len(a['titre'])<52 else ''),a['description'],ld,f'''<div class="hero in"><div class="w"><p class="crumb"><a href="/">Accueil</a> › <a href="/conseils/">Conseils</a></p><h1>{esc(a['titre'])}</h1><p>{esc(a['description'])}</p><ul class="facts"><li>Par Ilyes, plombier</li><li><time datetime="{a['date']}">{fr(a['date'])}</time></li><li>{max(2,round(len(nu(a['corps']).split())/180))} min de lecture</li></ul></div></div>
<section><div class="w"><article class="txt art">{tab(a['corps'])}</article><div class="call2"><p><b>Besoin d'un plombier ?</b>Paris, 92, 93, 94 et 95. Voir la page <a href="/{a['service']}/">{nav[a['service']]}</a>.</p>{tel(c="tel xl")}</div></div></section>
{liens(a['slug'],a['service'])}''')
THEMES=[('Fuites et dégât des eaux',('recherche-de-fuite','degat-des-eaux-paris','plombier-syndic-copropriete')),('Urgences',('plombier-urgence-paris',)),('WC, éviers et robinets',('debouchage-canalisation-paris','wc-chasse-d-eau-paris','robinetterie-paris')),('Chauffe-eau',('chauffe-eau-paris',)),('Tuyaux',('tuyauterie-cuivre-plomb-paris',)),('Prix et droits',('tarif-plombier-paris',))]
cartes=lambda L:'<ul class="cons">'+''.join(f'<li><h3><a href="/conseils/{a["slug"]}/">{esc(a["titre"])}</a></h3><p>{esc(a["description"])}</p></li>' for a in L)+'</ul>'
if A: page('conseils','Conseils de plombier : fuites, WC, chauffe-eau | AquaPro',"Conseils simples d'un plombier : fuite, WC bouché, chauffe-eau, dégât des eaux, prix et arnaques à éviter.",ld_(fil(('Conseils','/conseils/'))),f'<div class="hero in"><div class="w"><p class="crumb"><a href="/">Accueil</a> › Conseils</p><h1>Conseils de plombier</h1><p>Les bons gestes, les prix et les pièges à éviter, expliqués simplement.</p></div></div><section><div class="w">{''.join(f'<h2 class="th">{t}</h2>'+cartes([a for a in A if a['service'] in k]) for t,k in THEMES if any(a['service'] in k for a in A))}</div></section>{liens()}')
page('mentions-legales','Mentions légales et données personnelles | AquaPro',"Qui édite ce site, qui l'héberge, et ce que deviennent les informations envoyées par le formulaire de devis.",ld_(fil(('Mentions légales','/mentions-legales/'))),lire_('mentions-legales.html'))
# ---- accueil
ac=json.loads(lire_('accueil.json'))
ic=lambda d:f'<svg class="ic" viewBox="0 0 32 32" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{d}</svg>'
js='''<script>(function(){var $=function(i){return document.getElementById(i)};function c(){var b=+$('cs').value;var m=$('cm').value.split('+');b+=Math.round(b*m[0]/100)+(+m[1]||0);if($('cr').checked)b-=Math.round(b*.1);$('ct').textContent=b+' €'}['cs','cm','cr'].forEach(function(i){$(i).addEventListener('change',c)});c();
var f=$('devis-form'),b=f.querySelector('.send'),v=function(n){return String(f.elements[n].value||'').trim()};
f.addEventListener('change',function(){$('f-societe').hidden=v('client')!=='Professionnel'});
f.addEventListener('submit',function(e){e.preventDefault();var ok=true;['nom','telephone','ville','message'].forEach(function(n){var m=!v(n);f.elements[n].classList.toggle('bad',m);if(m)ok=false});$('q-err').hidden=ok;if(!ok)return;
var t='Bonjour, demande de devis via le site AquaPro Express :\\n\\nNom : '+v('nom')+(v('societe')?' ('+v('societe')+')':'')+'\\nTéléphone : '+v('telephone')+'\\nVille : '+v('ville')+'\\nBesoin : '+v('besoin')+'\\nDélai : '+v('delai')+'\\n\\n'+v('message');
$('ok-wa').href='https://wa.me/33749836782?text='+encodeURIComponent(t);b.disabled=true;b.textContent='Envoi en cours…';
var fin=function(r){if(r&&window.apq)apq('devis');f.hidden=true;$('ok').hidden=false;$('ok-t').textContent=r?'C\\u2019est noté, je vous rappelle':'L\\u2019envoi n\\u2019a pas marché';$('ok-p').textContent=r?'Pour gagner du temps, vous pouvez m\\u2019envoyer une photo de la panne sur WhatsApp.':'Votre message est déjà rédigé : envoyez-le sur WhatsApp, ou appelez le 07 49 83 67 82.';$('ok-wa').textContent=r?'Envoyer une photo':'Envoyer sur WhatsApp';$('ok').scrollIntoView({block:'center'})};
fetch('/api/devis',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:new URLSearchParams(new FormData(f)).toString()}).then(function(r){fin(r.ok)},function(){fin(false)})})})()</script>
'''
ld=ld_({**PRO,"description":ac['desc'],"areaServed":[{"@type":"City","name":n} for n in ac['villes']]+[{"@type":"AdministrativeArea","name":n} for n in ("Hauts-de-Seine","Seine-Saint-Denis","Val-de-Marne","Val-d'Oise")],"openingHoursSpecification":{"@type":"OpeningHoursSpecification","dayOfWeek":["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"],"opens":"00:00","closes":"23:59"},"hasOfferCatalog":{"@type":"OfferCatalog","name":"Services de plomberie","itemListElement":[{"@type":"Offer","itemOffered":{"@type":"Service","name":n,"areaServed":"Paris et Île-de-France"},"priceSpecification":{"@type":"PriceSpecification","minPrice":v,"priceCurrency":"EUR"}} for n,v in ac['prix']]}},{"@type":"WebSite","name":"AquaPro Express 24/7","url":U+"/","inLanguage":"fr","publisher":{"@id":U+"/#plombier"}},faqld(ac['faq']))
page('',ac['titre'],ac['desc'],ld,f'''<div class="hero">{IMG}<div class="w"><h1>{ac['h1']}</h1><p>{ac['lead']}</p><div class="cta">{tel(c='tel xl')}<a class="sec" href="#devis">Devis gratuit</a></div>{FAITS}</div></div>
<div class="calc"><div class="w"><form onsubmit="return false"><h2>Combien ça coûte&nbsp;?</h2><label class="f">Votre panne<select id="cs">{''.join(f'<option value="{v}"{" selected" if v==149 else ""}>{n}</option>' for n,v in ac['prix'])}</select></label><label class="f">Quand<select id="cm"><option value="0">En semaine, sur rendez-vous</option><option value="0+30">En semaine, en urgence</option><option value="15">Week-end ou férié, sur rendez-vous</option><option value="15+30">Week-end ou férié, en urgence</option><option value="50+30">La nuit, de minuit à 7 h</option></select></label><label class="ck"><input type="checkbox" id="cr" checked>Première intervention<br>(-10&nbsp;%)</label><p class="tot" aria-live="polite"><span>À partir de</span><b id="ct">134 €</b></p><small>Déplacement et main-d'œuvre compris, pièces en plus. Le prix exact est écrit sur le devis, gratuit. Diagnostic sur place sans travaux : 49&nbsp;€.</small></form></div></div>
<section id="services"><div class="w"><div class="hd"><h2>Dépannage plomberie à Paris et en Île-de-France</h2><p>{ac['services_p']}</p></div><ul class="sv">{''.join(f'<li><a href="/{s}/">{ic(i)}<h3>{t}</h3><p>{d}</p><b>dès {p} €</b></a></li>' for s,t,d,p,i in ac['services'])}</ul></div></section>
<section class="old"><div class="w"><div class="hd"><h2>Les vieux tuyaux parisiens, je connais</h2><p>Dans un immeuble ancien, on trouve souvent plusieurs matériaux sur le même mur. Chacun se répare à sa façon.</p></div></div><img src="/img/tuyaux-plomb-acier-cuivre-per.webp" width="1800" height="790" alt="Tuyau en plomb avec nœud de soudure, tuyau en acier rouillé, tuyau en cuivre soudé et tube PER rouge" loading="lazy"><ul class="tb"><li><h3>Plomb</h3><p>À remplacer pour l'eau que l'on boit</p></li><li><h3>Acier</h3><p>Il rouille de l'intérieur</p></li><li><h3>Cuivre</h3><p>Il se soude et dure longtemps</p></li><li><h3>PER</h3><p>Pratique en rénovation</p></li></ul><p class="end"><a class="lk" href="/tuyauterie-cuivre-plomb-paris/">Réparer ou remplacer un tuyau en plomb ou en cuivre</a></p></section>
<section class="me nop"><div class="w"><div><h2>Vous appelez, c'est moi qui viens</h2></div><div><p>Je m'appelle Ilyes, je suis plombier, installé rue de Paris à Pierrefitte-sur-Seine. Pas de standard, pas de plateforme.</p><p>Ma spécialité, ce sont les fuites difficiles : les endroits étroits, les vieilles installations, celles où il faut chercher.</p><p class="q">Je regarde, je vous explique, je vous donne le prix. Et je commence seulement si vous êtes d'accord.</p>{tel()}</div></div></section>
{chantiers(REAL,'Mes réalisations','<p>De vraies photos, prises sur mes chantiers.</p>')}
<section class="av"><div class="w"><div class="hd"><h2>Ce que mes clients écrivent sur Google</h2><p>Quatre avis choisis parmi ceux de ma fiche Google. Le lien plus bas mène à tous les avis.</p></div><ul>{''.join(f'<li><blockquote>{esc(t)}</blockquote><p>{esc(n)}</p></li>' for n,t in json.loads(lire_('avis.json')))}</ul><p class="end"><a class="lk" href="{MAPS}" target="_blank" rel="noopener">Lire tous les avis sur Google</a></p></div></section>
<section class="st"><div class="w"><div class="hd"><h2>Comment ça se passe</h2></div><ol><li><h3>Vous m'appelez</h3><p>Ou vous m'envoyez une photo sur WhatsApp. Je vous dis quand je peux passer.</p></li><li><h3>Je vous donne le prix</h3><p>Je regarde la panne et je vous remets un devis avant de commencer.</p></li><li><h3>Je répare et je teste</h3><p>Je laisse l'endroit propre, et vous recevez votre facture.</p></li></ol></div></section>
<section class="pr" id="tarifs"><div class="w"><div class="hd"><h2>Prix d'un plombier à Paris : mes tarifs</h2><p>{NOTE} Hors zone (77, 78, 91) : +20&nbsp;€. Taux horaire de main-d'œuvre : 50&nbsp;€ TTC, toute heure commencée est due. <a href="/tarif-plombier-paris/">Exemples de prix et conseils</a></p><p class="n"><b>-10&nbsp;% sur votre première intervention.</b> Dites-le simplement au téléphone.</p></div><dl>{''.join(f'<div><dt>{n}</dt><dd>dès {v} €</dd></div>' for n,v in ac['prix'])}</dl></div></section>
<section style="padding-top:0"><div class="w"><div class="hd"><h2>{ac['texte_h']}</h2></div><div class="duo2">{''.join(f'<div><h3>{a}</h3>{b}</div>' for a,b in ac['texte'])}</div></div></section>
<section class="z" id="zones"><div class="w"><div class="hd"><h2>Plombier à Paris, 92, 93, 94 et 95</h2><p>Déplacement inclus dans toutes ces villes. La vôtre n'est pas citée ? Appelez, je couvre toute l'Île-de-France.</p></div><div class="g">{''.join(f'<div><h3>{a}</h3><p>{b}</p></div>' for a,b in ac['zones'])}</div><p class="zl">{''.join(f'<a href="/{p["slug"]}/">{p["nav"]}</a>' for p in P if p['grp']=='ville')}</p></div></section>
{f'<section><div class="w"><div class="hd"><h2>Conseils de plombier</h2></div>{cartes(A[:6])}<p style="margin-top:20px"><a class="lk" href="/conseils/">Tous les conseils</a></p></div></section>' if A else ''}
<section class="fq"><div class="w"><h2>Vos questions</h2><div>{faqh(ac['faq'])}</div></div></section>
<section class="dv" id="devis"><div class="w"><div class="hd"><h2>Votre devis de plomberie gratuit</h2><p>Décrivez le problème en quelques mots, je vous rappelle. Pour une urgence, appelez directement, c'est plus rapide.</p>{tel(c='tel xl')}</div>{form}<div class="qdone" id="ok" role="status" hidden><h2 id="ok-t"></h2><p id="ok-p"></p><a class="tel" id="ok-wa" href="{WA}" target="_blank" rel="noopener"></a></div></div></section>''',js)
page('404-tmp','Page introuvable | AquaPro Express',"Cette page n'existe pas.",ld_(PRO),f'<div class="hero in"><div class="w"><h1>Cette page n\'existe pas</h1><p>Elle a peut-être changé d\'adresse. Revenez à l\'accueil, ou appelez-moi directement.</p><div class="cta">{tel(c="tel xl")}<a class="sec" href="/">Accueil</a></div></div></div>{liens()}',robots='\n<meta name="robots" content="noindex">')
h=(S/'404-tmp/index.html').read_text(encoding='utf-8'); (S/'404.html').write_text(re.sub(r'<link rel="canonical"[^>]*>\n','',h),encoding='utf-8'); shutil.rmtree(S/'404-tmp')
urls=['/']+[f"/{p['slug']}/" for p in P]+(['/conseils/'] if A else [])
x=''.join(f'  <url><loc>{U}{u}</loc></url>\n' for u in urls)+''.join(f"  <url><loc>{U}/conseils/{a['slug']}/</loc><lastmod>{a['date']}</lastmod></url>\n" for a in A)
(S/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+x+'</urlset>\n',encoding='utf-8')
(S/'suivi').mkdir(exist_ok=True); shutil.copy(C/'suivi.html',S/'suivi/index.html')  # page privée, hors plan du site
print(len(P),'pages,',len(A),'articles')
