"""Build MuJobs' bilingual static website. Run python3 scripts/build-site.py."""
import random
from pathlib import Path
from html import escape as esc
from urllib.parse import quote
import json,sys,math,re,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'content'))
from editorial import MARKETS,ARTICLE_SECTIONS,CASE_DETAIL,P
cases=json.loads((ROOT/'content/cases.json').read_text()); articles=json.loads((ROOT/'content/articles.json').read_text())
dated_articles=json.loads((ROOT/'content/dated-articles.json').read_text()) if (ROOT/'content/dated-articles.json').exists() else []
BASE='https://www.mujobs.de'; LANG='en'; built=[]
def t(pair):return pair[0 if LANG=='en' else 1]
def e(x):return esc(str(x),quote=True)
def tx(en,de):return e(t(P(en,de)))
def th(en,de):return t(P(en,de))
def url(file='index.html',lang=None):
    language=lang or LANG
    filename,separator,fragment=file.partition('#')
    if filename=='index.html':
        route='/de/' if language=='de' else '/en/'
    else:
        slug=filename.removesuffix('.html')
        german_slugs={'work':'projekte','insights':'einblicke','real-estate':'immobilien','technology':'technologie','creative-marketing':'marketing-kreation','sales':'vertrieb','finance':'finanzen','executive-support':'operations-personal','pharma-healthcare':'pharma-gesundheit'}
        route=('/de/'+german_slugs.get(slug,slug)) if language=='de' else '/'+slug
    return route+('#'+fragment if separator else '')

def a(file,label,cls=''):return f'<a class="{cls}" href="{url(file)}">{e(label)}</a>'
def p(s):return '<p>'+e(s)+'</p>'
def bullets(items):return '<ul class="check-list">'+''.join('<li>'+e(x)+'</li>' for x in items)+'</ul>'
def brand():return a('index.html','mujobs','wordmark')+'<span class="brand-dot" aria-hidden="true">.</span>'
def nav():return a('work.html',t(P('Our work','Unsere Projekte')))+a('index.html#markets',t(P('Industries & specialisms','Branchen & Fachbereiche')))+a('insights.html',t(P('Insights','Einblicke')))+a('index.html#method',t(P('Our approach','Unser Ansatz')))
def cta():return f'<section class="closing wrap" id="contact"><div><span class="eyebrow">{tx("LET’S DISCUSS YOUR HIRING NEEDS","LASSEN SIE UNS IHREN PERSONALBEDARF BESPRECHEN")}</span><h2>{tx("Specialist recruitment. A clear next step.","Ihre offene Position. Unser gezielter Recruiting-Ansatz.")}</h2><p>{tx("Tell us about the position, the responsibilities and the experience you need. We will agree a recruitment brief and define the next steps with you.","Beschreiben Sie uns die Position, die Aufgaben und die erforderliche Erfahrung. Gemeinsam entwickeln wir ein klares Anforderungsprofil und stimmen die nächsten Schritte ab.")}</p></div><a class="button light" href="mailto:mujtaba@mujobs.de">{tx("Discuss your vacancy","Eine Position besprechen")}</a></section>'
def footer():
    body='<footer class="site-footer"><div class="wrap"><div class="footer-grid"><div class="footer-intro"><div class="brand">'+brand()+'</div><h2>'+tx('Specialist recruitment. Informed decisions.','Spezialisierte Personalberatung. Fundierte Entscheidungen.')+'</h2><p>'+tx('Independent recruitment and active sourcing for specialist and leadership roles in Germany and Switzerland.','Unabhängige Personalberatung und Active Sourcing für Fach- und Führungspositionen in Deutschland und der Schweiz.')+'</p><a class="text-link" href="mailto:mujtaba@mujobs.de">mujtaba@mujobs.de</a></div><nav aria-label="'+tx('Explore MuJobs','MuJobs entdecken')+'"><span class="eyebrow">'+tx('EXPLORE','ENTDECKEN')+'</span>'+nav()+'</nav><nav aria-label="'+tx('Recruitment specialisms','Recruiting-Fachbereiche')+'"><span class="eyebrow">'+tx('INDUSTRIES & ROLES','BRANCHEN & FACHBEREICHE')+'</span>'+''.join(a(m['slug']+'.html',t(m['name'])) for m in MARKETS)+'</nav></div><div class="bigmark" aria-hidden="true">mujobs.</div><div class="footer-base"><span>© 2026 MuJobs</span><span>'+tx('Based in Berlin · Recruiting across Germany and Switzerland','Mit Sitz in Berlin · Personalsuche in Deutschland und der Schweiz')+'</span></div></div></footer>'
    return body

def page(file,title,description,body,kind='website',schema=None):
    description=description.strip()
    if len(description)>175:description=description[:172].rsplit(' ',1)[0]+'…'
    canonical=BASE+url(file)
    switch='<div class="language-switch" role="group" aria-label="'+tx('Choose language','Sprache wählen')+'">'+''.join(f'<a href="{url(file,l)}" lang="{l}" hreflang="{l}" aria-label="{label}"'+(' aria-current="page"' if l==LANG else '')+'>'+l.upper()+'</a>' for l,label in [('en','English'),('de','Deutsch')])+'</div>'
    alternates=''.join(f'<link rel="alternate" hreflang="{l}" href="{BASE+url(file,"de" if l=="x-default" else l)}">' for l in ['en','de','x-default'])
    data=schema or {'@context':'https://schema.org','@type':'WebPage','name':title,'description':description,'url':canonical,'inLanguage':LANG}
    is_blog=file=='insights.html' or file.startswith('insight-')
    blog_style='<link rel="stylesheet" href="/insights-design.css"><script src="/insights-design.js" defer></script>' if is_blog else ''
    html=f'''<!doctype html><html lang="{LANG}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="icon" type="image/png" sizes="192x192" href="/favicon.png"><link rel="icon" type="image/x-icon" sizes="16x16 32x32 48x48 64x64" href="/favicon.ico"><link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png"><title>{e(title)}</title><meta name="description" content="{e(description)}"><link rel="canonical" href="{canonical}">{alternates}<meta property="og:type" content="{kind}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(description)}"><meta property="og:url" content="{canonical}"><meta property="og:site_name" content="MuJobs"><meta property="og:locale" content="{'de_DE' if LANG=='de' else 'en_GB'}"><meta property="og:image" content="{BASE}/preview-assets/architecture.jpg"><meta name="twitter:card" content="summary_large_image"><link rel="stylesheet" href="/editorial.css"><script src="/site.js" defer></script>{blog_style}<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,400;0,9..144,500;1,9..144,400&family=Inter:wght@400;500;600&display=swap"><link rel="stylesheet" href="/redesign.css"><link rel="stylesheet" href="/home2.css"><link rel="stylesheet" href="/inner.css"><script src="/global.js" defer></script><script type="application/ld+json">{json.dumps(data,ensure_ascii=False).replace('<','\\u003c')}</script></head><body class="{'journal-page' if is_blog else ''}"><a class="skip" href="#main">{tx('Skip to content','Zum Inhalt springen')}</a><header class="header"><div class="wrap nav-row"><div class="brand">{brand()}</div><nav class="desktop" aria-label="{tx('Main navigation','Hauptnavigation')}">{nav()}</nav>{switch}<a class="contact-link" href="mailto:mujtaba@mujobs.de">{tx('Let’s talk','Kontakt')}</a><details class="menu"><summary>{tx('Menu','Menü')}</summary><nav aria-label="{tx('Mobile navigation','Mobile Navigation')}">{nav()}<a href="mailto:mujtaba@mujobs.de">{tx('Contact','Kontakt')}</a></nav></details></div></header><main id="main">{body}</main>{footer()}</body></html>'''
    path=ROOT/('de' if LANG=='de' else ('en' if file=='index.html' else ''))/file;path.parent.mkdir(parents=True,exist_ok=True);path.write_text(html+'\n');built.append((file,LANG))
def hero(kicker,title,intro,back=None):return '<section class="wrap page-hero">'+(f'<div class="breadcrumb">{a(back[0],back[1])}<span>/</span><span>{e(kicker)}</span></div>' if back else f'<span class="eyebrow">{e(kicker)}</span>')+f'<h1>{e(title)}</h1><p class="lead">{e(intro)}</p></section>'
def sector_for(c):return CASE_DETAIL[c['file'][11:-5]][0]
def sector(slug):return next(m for m in MARKETS if m['slug']==slug)
def card(c):
    d=c['locales'][LANG]; cat=sector_for(c);slug=c['file'][11:-5]
    status=t(P('Completed hire','Erfolgreiche Besetzung'))
    return f'<article class="work-card rv" data-sector="{cat}"><div class="card-meta"><span>{e(t(sector(cat)["name"]))}</span><span>{e(status)}</span></div><h3>{a(c["file"],d["title"])}</h3><p>{e(d["intro"])}</p><div class="card-bottom"><span>{e(d["metrics"][0][0])} {e(d["metrics"][0][1])}</span>{a(c["file"],t(P('View the case study','Projekt ansehen')),'text-link')}</div></article>'
def work_cards(tags=None):
    selected=cases if tags is None else [next(c for c in cases if c['file']=='case-study-'+tag+'.html') for tag in tags]
    return '<div class="work-grid">'+''.join(card(c) for c in selected)+'</div>'
def related_article(slug):
    ar=next(x for x in articles if x['slug']==slug);d=ar['locales'][LANG]
    return f'<aside class="related"><span class="eyebrow">{tx("READ NEXT","WEITERLESEN")}</span><h3>{a("insight-"+slug+".html",d["title"])}</h3><p>{e(d["intro"])}</p></aside>'
def insight_card(ar,i):
    d=ar['locales'][LANG]
    return f'<article class="insight-card"><span class="article-number">{i+1:02d}</span><div><span class="eyebrow">{e(t(P(["PASSIVE TALENT","ACTIVE SOURCING","REAL ESTATE","TALENT PIPELINES","CANDIDATE ASSESSMENT","GERMANY & SWITZERLAND"],["PASSIVE KANDIDATEN","ACTIVE SOURCING","IMMOBILIEN","KANDIDATENPIPELINES","EIGNUNGSPRÜFUNG","DEUTSCHLAND & SCHWEIZ"]))[i])}</span><h2>{a("insight-"+ar["slug"]+".html",d["title"])}</h2><p>{e(d["intro"])}</p>{a("insight-"+ar["slug"]+".html",t(P("Read article","Artikel lesen")),"text-link")}</div></article>'
def comparison():
    body='<section class="comparison wrap section" id="search-comparison"><div class="section-heading"><span class="eyebrow">'+tx('INBOUND VS. ACTIVE SOURCING','INBOUND VS. ACTIVE SOURCING')+'</span><h2>'+tx('Less screening. More relevant conversations.','Weniger Sichtungsaufwand. Qualifizierte Gespräche.')+'</h2><p>'+tx('Two recruitment projects. Two different routes to a successful hire.','Zwei Recruiting-Projekte. Zwei unterschiedliche Wege zur erfolgreichen Besetzung.')+'</p></div><div class="comparison-grid recruitment-funnels">'
    examples=[('traditional',P('INBOUND APPLICATIONS','EINGEHENDE BEWERBUNGEN'),P('A large funnel. Months of work.','Viele Bewerbungen. Monatelanger Aufwand.'),P('Frontend recruitment','Frontend-Recruiting'),[('1,071',P('applications received','eingegangene Bewerbungen')),('90',P('first conversations','Erstgespräche')),('13',P('technical interviews','technische Interviews')),('5',P('passed assessment','fachlich geeignet')),('1',P('successful hire','erfolgreiche Besetzung'))],P('Months of recruitment work','Monatelanger Recruiting-Aufwand'),P(['High application volume means extensive CV screening.','Repeated screening and interview rounds take internal team time.','Reach depends on who is actively applying.'],['Viele Bewerbungen erfordern eine umfangreiche Sichtung von Lebensläufen.','Wiederholte Auswahl- und Interviewrunden binden interne Kapazitäten.','Die Reichweite hängt davon ab, wer sich aktiv bewirbt.'])),('focused',P('THE MUJOBS METHOD','DIE MUJOBS-METHODE'),P('A focused search. A faster decision.','Gezielte Suche. Schnellere Entscheidung.'),P('Head of Real Estate Marketing · Switzerland','Leiter Vermarktung · Schweiz'),[('30',P('relevant profiles sourced','passende Profile recherchiert')),('20',P('positive responses','positive Rückmeldungen')),('5',P('first calls','Erstgespräche')),('1',P('successful hire','erfolgreiche Besetzung'))],P('1.5 weeks to hire','1,5 Wochen bis zur Besetzung'),P(['Targeted research around the role and the business.','Personal outreach engages qualified candidates who are not actively applying.','Motivation and experience checked before the shortlist.','A smaller, relevant pool reduces the client’s screening workload.'],['Gezielte Recherche anhand von Stellenprofil und Unternehmensbedarf.','Persönliche Direktansprache erreicht qualifizierte Kandidaten, die nicht aktiv auf Stellensuche sind.','Motivation und Erfahrung werden vor der Vorauswahl geprüft.','Eine gezielte Vorauswahl reduziert den Aufwand für die Prüfung von Bewerbungsunterlagen.']))]
    for cls,kicker,head,context,metrics,timing,points in examples:
        body+='<article class="comparison-card '+cls+'"><span class="eyebrow">'+e(t(kicker))+'</span><h3>'+e(t(head))+'</h3><p class="funnel-context">'+e(t(context))+'</p><ol class="pipeline">'
        for i,(number,label) in enumerate(metrics):
            if LANG=='de':number=number.replace(',','.')
            body+='<li style="--stage:'+str(i)+'"><strong>'+number+'</strong><span>'+e(t(label))+'</span></li>'
        body+='</ol><p class="time-result">'+e(t(timing))+'</p>'+bullets(t(points))+'</article>'
    body+='</div><p class="comparison-note">'+tx('Figures from two separate projects with different roles and requirements. Results illustrate these searches; timing varies by assignment.','Zahlen aus zwei eigenständigen Projekten mit unterschiedlichen Positionen und Anforderungen. Die Ergebnisse beziehen sich auf diese Suchen; die Dauer variiert je Auftrag.')+'</p></section>'
    return body

def home_classic():
    title=t(P('Recruitment & Active Sourcing in Germany and Switzerland | MuJobs','Personalberatung & Active Sourcing in Deutschland und der Schweiz | MuJobs'))
    intro=t(P('Specialist recruitment and active sourcing for real estate, technology, marketing and sales. We assess experience, present qualified candidates and support your hiring decisions.','Spezialisierte Personalberatung und Active Sourcing für Immobilien, IT, Marketing und Vertrieb. Wir prüfen relevante Erfahrung, stellen qualifizierte Kandidaten vor und begleiten Ihre Personalentscheidung.'))
    body=f'<section class="wrap home-hero"><div><span class="eyebrow">{tx("INDEPENDENT SEARCH · GERMANY & SWITZERLAND","UNABHÄNGIGE PERSONALSUCHE · DEUTSCHLAND & SCHWEIZ")}</span><h1>{tx("Specialist recruitment for", "Spezialisierte Personalberatung für")}<br><em>{tx("your next hire.","Ihre nächste Besetzung.")}</em></h1><p class="lead">{e(intro)}</p><div class="actions"><a class="button" href="mailto:mujtaba@mujobs.de">{tx("Discuss your next hire","Ihre nächste Besetzung besprechen")}</a>{a("work.html",t(P("Explore our work","Unsere Projekte entdecken")),"text-link")}</div></div><figure class="hero-image"><img src="/preview-assets/art-network.svg" width="800" height="1100" alt="{tx("People working together around a shared project","Menschen, die gemeinsam an einem Projekt arbeiten")}" fetchpriority="high"><div class="image-inset"><img src="/preview-assets/architecture.jpg" width="1400" height="933" alt="{tx("Commercial buildings representing the real estate sector","Gewerbeimmobilien als Motiv für die Immobilienbranche")}"></div><figcaption>{tx("RECRUITMENT WITH INDUSTRY EXPERTISE.","PERSONALBERATUNG MIT BRANCHENVERSTÄNDNIS.")}</figcaption><div class="fl a"><i>30</i><div>{tx("relevant profiles","passende Profile")}<small>{tx("sourced for one search","gezielt recherchiert")}</small></div></div><div class="fl b"><i>20</i><div>{tx("positive responses","positive Rückmeldungen")}<small>{tx("from personal outreach","persönliche Ansprache")}</small></div></div></figure></section>'
    de=LANG=='de';num=lambda x:x.replace('.',',') if de else x
    body+='<section class="wrap" aria-label="'+tx('Key figures','Kennzahlen')+'"><div class="stats-band rv"><div><b data-count="'+num('1.5')+'">'+num('1.5')+'</b><span>'+tx('weeks to hire for a Head of Real Estate Marketing','Wochen bis zur Besetzung – Leiter Vermarktung')+'</span></div><div><b data-count="110" data-suffix="+">110+</b><span>'+tx('candidates identified for a Creative Director search','Kandidaten identifiziert – Creative Director')+'</span></div><div><b data-count="7">7</b><span>'+tx('specialist fields, from real estate to pharma','Fachbereiche, von Immobilien bis Pharma')+'</span></div><div><b>DE · CH</b><span>'+tx('Recruiting across Germany and Switzerland','Personalsuche in Deutschland und der Schweiz')+'</span></div></div></section>'
    ICO=['<circle cx="11" cy="11" r="7"/><path d="M21 21l-5-5"/>','<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.4A8 8 0 1 1 21 12z"/>','<rect x="5" y="4" width="14" height="17" rx="2"/><path d="M9 4h6v3H9zM9 14l2 2 4-4"/>']
    body+='<section id="why" class="wrap service-intro"><div class="section-heading"><span class="eyebrow">'+tx('WHAT WE DO','WAS WIR FÜR SIE TUN')+'</span><h2>'+tx('We recruit the specialists and leaders your business needs.','Wir rekrutieren Fach- und Führungskräfte für Ihr Unternehmen.')+'</h2><p>'+tx('MuJobs manages candidate research, direct outreach and interview coordination, from the initial brief to a qualified shortlist.','Von der ersten Recherche bis zur qualifizierten Vorauswahl übernimmt MuJobs die Kandidatensuche, die persönliche Ansprache und die Koordination des Auswahlprozesses.')+'</p></div><div class="service-deliverables">'
    for head,copy in [(P('Recruit qualified specialists','Geeignete Fachkräfte gezielt rekrutieren'),P('A targeted market map built around your position, sector and location.','Eine gezielte Marktübersicht für Ihre Position, Branche und Region.')),(P('Start relevant conversations','Relevante Gespräche führen'),P('Personal outreach, follow-ups and initial checks on experience and motivation.','Persönliche Ansprache, gezielte Rückfragen und eine erste Prüfung von Erfahrung und Motivation.')),(P('Bring the shortlist together','Eine fundierte Vorauswahl erstellen'),P('Clear candidate summaries and interview coordination, ready for your decision.','Aussagekräftige Kandidatenprofile und abgestimmte Interviews als Grundlage Ihrer Entscheidung.'))]:
        body+='<article class="rv"><div class="ico"><svg viewBox="0 0 24 24" aria-hidden="true">'+ICO.pop(0)+'</svg></div><h3>'+e(t(head))+'</h3><p>'+e(t(copy))+'</p></article>'
    body+='</div></section>'
    body+=f'<section id="markets" class="wrap section"><div class="section-heading"><span class="eyebrow">{tx("INDUSTRIES & SPECIALISMS","BRANCHEN & FACHBEREICHE")}</span><h2>{tx("Recruitment expertise across your industry.","Personalberatung für Ihre Branche.")}</h2><p>{tx("Explore our recruitment expertise in real estate, technology, marketing, sales and other specialist fields, including the positions we fill and our approach to each assignment.","Erfahren Sie mehr über unsere Fachbereiche, die Positionen, die wir besetzen, und unseren jeweiligen Recruiting-Ansatz – von Immobilien und IT bis zu Marketing und Vertrieb.")}</p></div><div class="market-grid">'
    for i,m in enumerate(MARKETS):body+=f'<a class="market-card rv" href="{url(m["slug"]+".html")}"><span class="eyebrow">0{i+1}</span><h3>{e(t(m["name"]))}</h3><p>{e(t(m["kicker"]))}</p><span class="text-link">{tx("Explore the sector and roles","Branche und Positionen entdecken")}</span></a>'
    body+='</div></section>'
    body+=comparison()
    body+='<section id="method" class="method-section"><div class="wrap section"><div class="section-heading"><span class="eyebrow">'+tx('THE MUJOBS METHOD','DIE MUJOBS-METHODE')+'</span><h2>'+tx('A clear path to your next hire.','Ein klarer Weg zu Ihrer nächsten Besetzung.')+'</h2><p>'+tx('You retain control of the hiring decision. We coordinate each stage of the recruitment process, with clear responsibilities and documented results.','Sie behalten die Entscheidung in der Hand. Wir koordinieren die Suche – mit klaren Schritten und nachvollziehbaren Ergebnissen in jeder Phase.')+'</p></div><ol class="method-cards">'
    stages=[(P('Understand','Verstehen'),P('Define the role, responsibilities and must-have experience together.','Position, Aufgaben und erforderliche Erfahrung gemeinsam definieren.'),P('Your agreed search brief','Ihr abgestimmtes Suchprofil')),(P('Identify & engage','Identifizieren & direkt ansprechen'),P('Research the market and personally approach relevant candidates.','Den Markt recherchieren und passende Kandidaten persönlich ansprechen.'),P('A focused candidate pipeline','Eine gezielte Kandidatenpipeline')),(P('Qualify','Qualifizieren'),P('Explore experience, motivation and availability before introducing candidates.','Erfahrung, Motivation und Verfügbarkeit vor der Vorstellung prüfen.'),P('A shortlist with clear recommendations','Eine fundierte Vorauswahl')),(P('Move to a decision','Zur Entscheidung kommen'),P('Coordinate interviews, collect feedback and support the final steps.','Interviews koordinieren, Feedback einholen und die letzten Schritte begleiten.'),P('A coordinated hiring process','Ein abgestimmter Besetzungsprozess'))]
    for head,copy,result in stages:
        body+='<li class="rv"><h3>'+e(t(head))+'</h3><p>'+e(t(copy))+'</p><div class="method-result"><span>'+tx('YOU RECEIVE','IHR ERGEBNIS')+'</span><strong>'+e(t(result))+'</strong></div></li>'
    body+='</ol></div></section>'
    body+=f'<section id="work" class="tinted"><div class="wrap section"><div class="section-heading"><span class="eyebrow">{tx("SELECTED WORK","AUSGEWÄHLTE PROJEKTE")}</span><h2>{tx("Selected work. Successful hires.","Ausgewählte Projekte. Erfolgreiche Besetzungen.")}</h2><p>{tx("Explore selected recruitment projects: the hiring requirements, our approach and the results achieved.","Erfahren Sie mehr über die Ausgangslage, unseren Suchansatz und das Ergebnis ausgewählter Projekte für Fach- und Führungspositionen.")}</p></div>'+work_cards(['leiter-vermarktung','project-developer','creative-director'])+f'<div class="section-footer"><p>{tx("Each assignment has specific requirements and circumstances.","Jedes Projekt hat eigene Anforderungen und Rahmenbedingungen.")}</p>{a("work.html",t(P("Browse all work","Alle Projekte ansehen")),"button outline")}</div></div></section>'
    body+=f'<section class="wrap section"><div class="section-heading"><span class="eyebrow">{tx("INSIGHTS","EINBLICKE")}</span><h2>{tx("Practical ideas for hard-to-fill roles.","Impulse für anspruchsvolle Besetzungen.")}</h2></div><div class="insight-list">'+''.join(insight_card(x,i) for i,x in enumerate(articles[:2]))+'</div><div class="section-footer">'+a('insights.html',t(P('Explore all insights','Alle Einblicke ansehen')),'button outline')+'</div></section>'+cta()
    page('index.html',title,intro,body)
ICONS={'real-estate':'<path d="M4 21V8l8-5 8 5v13M9 21v-6h6v6M8 11h2M14 11h2"/>','technology':'<path d="M8 8l-5 4 5 4M16 8l5 4-5 4M14 5l-4 14"/>','creative-marketing':'<path d="M12 3l2.4 5.6L20 11l-5.6 2.4L12 19l-2.4-5.6L4 11l5.6-2.4z"/>','sales':'<path d="M3 17l6-6 4 4 8-8M15 7h6v6"/>','finance':'<path d="M4 20V10M10 20V4M16 20v-8M22 20H2"/>','executive-support':'<circle cx="9" cy="8" r="3.5"/><path d="M2 20c0-3.5 3-6 7-6s7 2.5 7 6M17 5a3 3 0 0 1 0 6M19 14c2 .7 3 2.5 3 5"/>','pharma-healthcare':'<path d="M10 3h4v7h7v4h-7v7h-4v-7H3v-4h7z"/>'}
IMG={k:'art-'+k+'.svg' for k in ['real-estate','technology','creative-marketing','sales','finance','executive-support','pharma-healthcare']}
ARW='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17L17 7M8 7h9v9"/></svg>'
def sold_problem():
    cards=[(P('Nobody sees your vacancy.','Niemand sieht Ihre Vakanz.'),P('The ad is one of thousands on the portal. The people you want are not looking, so they never apply. Reach costs money, but it does not create hires.','Die Anzeige ist eine von Tausenden auf dem Portal. Die Menschen, die Sie suchen, schauen dort nicht, also bewerben sie sich nie. Reichweite kostet Geld, erzeugt aber keine Besetzung.'),'eye'),
           (P('The right people never reply.','Die Richtigen antworten nicht.'),P('A generic message gets ignored. We reach out personally, with a reason why this role fits this person.','Eine Standardnachricht wird ignoriert. Wir sprechen persönlich an, mit einem Grund, warum diese Position zu dieser Person passt.'),'chat'),
           (P('Nobody can say why it is stuck.','Niemand kann sagen, warum es stockt.'),P('The role stays open and the reasons stay vague. We show who was approached, who replied and what holds the search up.','Die Position bleibt offen, die Gründe bleiben vage. Wir zeigen, wer angesprochen wurde, wer geantwortet hat und was die Suche aufhält.'),'q')]
    icons={'eye':'<path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/><path d="M4 20L20 4"/>','chat':'<path d="M21 12a8 8 0 01-11.6 7.1L4 20l1-4.6A8 8 0 1121 12z"/><path d="M9 11h6M9 14h4"/>','q':'<circle cx="12" cy="12" r="9"/><path d="M9.5 9.5a2.5 2.5 0 114 2c-.9.6-1.5 1.1-1.5 2.2M12 17v.01"/>'}
    cs=''.join(f'<article class="psc" data-i="{i}"><div class="psi"><span class="n">0{i+1}</span><svg viewBox="0 0 24 24" aria-hidden="true">{icons[k]}</svg><i></i></div><div><h3>{e(t(h))}</h3><p>{e(t(p))}</p></div></article>' for i,(h,p,k) in enumerate(cards))
    return f'<section class="ps" id="problem" data-ps><div class="psin"><div class="psl"><h2>{th("It is not the role that is the problem. <em>The search</em> is.","Nicht die Position ist das Problem. <em>Die Suche</em> ist es.")}</h2><a class="button" href="#method">{tx("Find the new way","Den neuen Weg finden")} <span aria-hidden="true">›</span></a></div><div class="psr">{cs}</div></div></section>'

def sold_blind():
    r=random.Random(7);idx=list(range(100));r.shuffle(idx);act=set(idx[:30])
    order=list(range(100));r.shuffle(order)
    dots=''.join(f'<i class="{"a" if i in act else "p"}" style="--d:{order[i]*14}ms"></i>' for i in range(100))
    src='https://business.linkedin.com/content/dam/business/talent-solutions/global/en_us/c/pdfs/Ultimate-List-of-Hiring-Stats-v02.04.pdf'
    return (f'<section class="bl sec2" id="blind"><div class="wrap blg"><div class="blt"><span class="kick">{tx("The blind spot","Der blinde Fleck")}</span>'
      f'<h2 class="h2t">{th("Your job ad is seen by people who are looking. <em>Not by the ones working elsewhere.</em>","Ihre Anzeige sehen Menschen, die suchen. <em>Nicht die, die woanders arbeiten.</em>")}</h2>'
      f'<p>{tx("Applications arrive, but only from people who are looking for a job. Qualified people who are building their career somewhere else are not on job boards, so they never see your ad and never apply.","Bewerbungen kommen an, aber nur von Menschen, die gerade einen Job suchen. Qualifizierte Menschen, die woanders ihre Karriere aufbauen, sind nicht auf Jobbörsen, sehen Ihre Anzeige also nie und bewerben sich nicht.")}</p>'
      f'<div class="seg" role="group" aria-label="{tx("Choose approach","Vorgehen wählen")}"><button type="button" data-b="in" aria-pressed="true">{tx("Job ad only","Nur Stellenanzeige")}</button><button type="button" data-b="all" aria-pressed="false">{tx("Plus direct search","Plus Direktansprache")}</button></div>'
      f'<p class="blk" aria-live="polite"><b data-n>70</b><span data-l>{tx("of 100 qualified professionals never see your ad. They are working elsewhere.","von 100 qualifizierten Fachkräften sehen Ihre Anzeige nie. Sie arbeiten woanders.")}</span></p>'
      f'<p class="fnote">{tx("About 70% of professionals are not actively job hunting (LinkedIn Talent Trends, global survey, 2015). Illustration of that ratio for qualified professionals; the real share varies by role.","Rund 70 % der Fachkräfte suchen nicht aktiv nach einem Job (LinkedIn Talent Trends, globale Befragung, 2015). Darstellung dieses Verhältnisses für qualifizierte Fachkräfte; der tatsächliche Anteil variiert je nach Position.")} <a href="{src}" rel="noopener" target="_blank">{tx("Source","Quelle")}</a></p></div>'
      f'<div class="bld" data-bl data-in="{tx("of 100 qualified professionals never see your ad. They are working elsewhere.","von 100 qualifizierten Fachkräften sehen Ihre Anzeige nie. Sie arbeiten woanders.")}" data-all="{tx("people we can approach directly, even though they would never apply. Not everyone will reply.","Personen, die wir direkt ansprechen können, obwohl sie sich nie bewerben würden. Nicht jede:r wird antworten.")}"><div class="blb"><span>{tx("Your vacancy","Ihre Vakanz")}</span></div><div class="bdots" aria-hidden="true">{dots}</div>'
      f'<div class="bleg"><span><i class="a"></i>{tx("Looking: they see your ad","Suchen: sehen Ihre Anzeige")}</span><span><i class="p"></i>{tx("Working elsewhere: never see it","Arbeiten woanders: sehen sie nie")}</span></div></div></div></section>')

def sold_vs():
    L=[P('Post an ad and wait','Anzeige schalten und warten'),P('1,071 applications for one hire','1.071 Bewerbungen für eine Besetzung'),P('Months of recruitment work','Monate an Recruiting-Aufwand'),P('Little insight into why it is slow','Wenig Einblick, warum es dauert')]
    R=[P('Direct search for the people you need','Direkte Suche nach den Menschen, die Sie brauchen'),P('30 profiles sourced, 20 positive replies','30 Profile recherchiert, 20 positive Rückmeldungen'),P('1.5 weeks to the hire','1,5 Wochen bis zur Besetzung'),P('You see who we approached and why','Sie sehen, wen wir angesprochen haben und warum')]
    li=''.join(f'<li style="--i:{i}"><span>{e(t(x))}</span><i></i></li>' for i,x in enumerate(L))
    ri=''.join(f'<li style="--i:{i}"><b></b><span>{e(t(x))}</span></li>' for i,x in enumerate(R))
    return f'<section class="vs sec2"><div class="wrap"><h2 class="h2t c">{th("Two ways, <em>the same vacancy.</em>","Zwei Wege, <em>dieselbe Vakanz.</em>")}</h2><div class="vsg rv"><div class="vsl"><h3>{tx("Classic hiring","Klassisches Recruiting")}</h3><ul>{li}</ul></div><div class="vsm"><span>vs</span></div><div class="vsr"><div class="vsc"><div class="logo">mujobs.</div><ul>{ri}</ul></div><a class="button" href="#kontakt">{tx("The same for your vacancy","Dasselbe für Ihre Vakanz")} <span aria-hidden="true">›</span></a></div></div><p class="fnote" style="text-align:center">{tx("Figures from two separate projects with different roles. Timing varies by assignment.","Zahlen aus zwei eigenständigen Projekten mit unterschiedlichen Positionen. Zeiten variieren je nach Auftrag.")}</p></div></section>'

def sold_pipeline():
    stages=[(P('Brief','Briefing'),'<div class="m1"><u></u><u></u><u></u><s></s><s></s></div>'),
            (P('Market map','Marktkarte'),'<div class="m2"><i></i><i></i><i></i><i></i><i></i><i></i><i></i></div>'),
            (P('Personal outreach','Persönliche Ansprache'),'<div class="m3"><span>'+t(P('Hello Anna, your work on the Zurich project caught my eye.','Guten Tag Anna, Ihre Arbeit am Zürcher Projekt ist mir aufgefallen.'))+'</span><em></em></div>'),
            (P('Replies','Rückmeldungen'),'<div class="m4"><p><b></b>'+t(P('Replied','Antwort'))+'<small>09:12</small></p><p><b></b>'+t(P('Replied','Antwort'))+'<small>09:40</small></p><p><b class="o"></b>'+t(P('Opened','Geöffnet'))+'<small>10:05</small></p><p><b></b>'+t(P('Replied','Antwort'))+'<small>11:31</small></p></div>'),
            (P('First calls','Erstgespräche'),'<div class="m5"><div class="av"></div><div class="wv"><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i></div></div>'),
            (P('Shortlist','Vorauswahl'),'<div class="m6"><p><b></b><s style="--w:92%"></s></p><p><b></b><s style="--w:78%"></s></p><p><b></b><s style="--w:64%"></s></p></div>'),
            (P('Interviews','Gespräche'),'<div class="m7"><i></i><i class="x"></i><i></i><i class="x"></i><i></i><i></i></div>'),
            (P('Hire','Besetzung'),'<div class="m8"><b>✓</b><span>'+t(P('Offer accepted','Angebot angenommen'))+'</span></div>')]
    cards=''.join(f'<div class="pc" data-s="{i}" style="--k:{i}"><small>0{i}</small><div class="pm">{m}</div><h3>{e(t(h))}</h3></div>' for i,(h,m) in enumerate(stages))
    bub=f'<div class="pbub"><b>{tx("Reply tracker","Rückmeldungs-Tracker")}</b><span>{tx("3 of 4 candidates replied within 48 hours. Worth a call.","3 von 4 Kandidat:innen haben innerhalb von 48 Stunden geantwortet. Ein Anruf lohnt sich.")}</span></div>'
    return f'<section class="pl sec2" id="pipeline"><div class="wrap"><h2 class="h2t c">{th("From first message to hire. <em>Everything visible.</em>","Von der ersten Nachricht bis zur Besetzung. <em>Alles sichtbar.</em>")}</h2></div><div class="plw"><div class="pls" data-pl>{bub}{cards}</div></div><p class="fnote" style="text-align:center">{tx("Illustrative screens of the steps in a search.","Illustrative Ansichten der Schritte einer Suche.")}</p></section>'

def sold_proof():
    ks=[('110+',P('candidates mapped','Kandidat:innen erfasst')),('78%+',P('positive replies','positive Rückmeldungen')),('2.5',P('weeks to hire','Wochen bis zur Besetzung'))]
    st='<svg class="stamp" viewBox="0 0 100 100" aria-hidden="true"><defs><path id="sp" d="M50 50m-38 0a38 38 0 1 1 76 0a38 38 0 1 1-76 0"/></defs><circle cx="50" cy="50" r="46" fill="none" stroke="currentColor" stroke-width="1.5"/><text font-size="9.5" fill="currentColor"><textPath href="#sp" textLength="236" lengthAdjust="spacing">MUJOBS · COMPLETED SEARCH · HIRE ·</textPath></text><path d="M36 51l10 10 18-22" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    cs=''.join(f'<div class="kp rv" style="--r:{r}deg;--i:{i}">{st}<b data-count="{e(v.rstrip("+%"))}" data-suffix="{e(v[len(v.rstrip("+%")):])}">{e(v)}</b><span>{e(t(l))}</span></div>' for i,((v,l),r) in enumerate(zip(ks,[-3,2,-2])))
    return f'<section class="kpx sec2"><div class="wrap"><div class="kps">{cs}</div><p class="fnote" style="text-align:center">{tx("Selected figures from completed searches. Each project is different.","Ausgewählte Zahlen aus abgeschlossenen Suchen. Jedes Projekt ist anders.")}</p></div></section>'

def sold_fit():
    fit=[P('You hire for specialist roles in real estate, technology, marketing, sales or pharma.','Sie besetzen Spezialistenrollen in Immobilien, Technologie, Marketing, Vertrieb oder Pharma.'),P('Ads have not brought the right people.','Anzeigen haben nicht die richtigen Menschen gebracht.'),P('You want to see the evidence behind a shortlist.','Sie möchten die Begründung hinter einer Vorauswahl sehen.')]
    nof=[P('You need many entry-level hires at once.','Sie brauchen viele Einstiegsrollen gleichzeitig.'),P('You want CV volume rather than a shortlist.','Sie möchten Lebenslauf-Volumen statt einer Vorauswahl.'),P('Nobody can describe what the role needs yet.','Noch kann niemand beschreiben, was die Position braucht.')]
    steps=[(P('Brief','Briefing'),P('Agree what is essential for the role.','Das Wesentliche der Position klären.')),(P('Map and reach out','Markt und Ansprache'),P('Research the market and contact people personally.','Markt recherchieren und persönlich ansprechen.')),(P('Conversations','Gespräche'),P('Talk to those who reply and assess fit.','Mit den Antwortenden sprechen und Passung prüfen.')),(P('Shortlist','Vorauswahl'),P('Present candidates with clear reasoning.','Kandidat:innen mit klarer Begründung vorstellen.'))]
    li=lambda xs,c:''.join(f'<li><i class="{c}"></i>{e(t(x))}</li>' for x in xs)
    tl=''.join(f'<li class="tli" style="--i:{i}"><i>{i+1}</i><div><h3>{e(t(h))}</h3><p>{e(t(c))}</p></div></li>' for i,(h,c) in enumerate(steps))
    faq=[(P('Which fields do you recruit in?','In welchen Fachbereichen rekrutieren Sie?'),P('Real estate, technology, marketing and creative, sales, finance, executive support, pharma and healthcare.','Immobilien, Technologie, Marketing und Kreativ, Vertrieb, Finanzen, Executive Support sowie Pharma und Healthcare.')),(P('Where do you search?','Wo suchen Sie?'),P('In Germany and Switzerland.','In Deutschland und der Schweiz.')),(P('How is this different from posting a job ad?','Was unterscheidet das von einer Stellenanzeige?'),P('We search for the right people directly instead of waiting for applications. You get a shortlist, not a pile of CVs.','Wir suchen direkt nach den richtigen Menschen, statt auf Bewerbungen zu warten. Sie erhalten eine Vorauswahl statt eines Stapels Lebensläufe.')),(P('What do I receive at the end?','Was erhalte ich am Ende?'),P('A shortlist with clear reasoning. Open questions stay visible.','Eine Vorauswahl mit klarer Begründung. Offene Fragen bleiben sichtbar.')),(P('How do we start?','Wie fangen wir an?'),P('Tell us about the role. We will tell you honestly whether we can reach the right people.','Beschreiben Sie uns die Position. Wir sagen Ihnen ehrlich, ob wir die richtigen Menschen erreichen.'))]
    fq=''.join(f'<details><summary>{e(t(q))}<i></i></summary><p>{e(t(a))}</p></details>' for q,a in faq)
    return f'<section class="ft sec2"><div class="wrap"><h2 class="h2t c">{th("Is this <em>right for you?</em>","Passt das <em>zu Ihnen?</em>")}</h2><div class="ftg"><div class="ftc yes rv"><h3>{tx("A good fit","Passt")}</h3><ul>{li(fit,"y")}</ul></div><div class="ftc no rv"><h3>{tx("Probably not a fit","Passt eher nicht")}</h3><ul>{li(nof,"n")}</ul></div></div></div></section><section class="tl sec2"><div class="wrap tlw"><div class="tlh"><span class="kick">{tx("How a search runs","Wie eine Suche abläuft")}</span><h2 class="h2t">{th("From brief to shortlist. <em>Step by step.</em>","Vom Briefing zur Vorauswahl. <em>Schritt für Schritt.</em>")}</h2></div><ol class="tlo" data-tl><span class="tlr"><span class="tlf"></span></span>{tl}</ol></div></section><section class="fq sec2"><div class="wrap fqw"><h2 class="h2t">{th("Questions, <em>answered.</em>","Fragen, <em>beantwortet.</em>")}</h2><div>{fq}</div></div></section>'

def home():
    de=LANG=='de'
    title=t(P('Recruitment & Active Sourcing in Germany and Switzerland | MuJobs','Personalberatung & Active Sourcing in Deutschland und der Schweiz | MuJobs'))
    desc=t(P('Specialist recruitment and active sourcing for real estate, technology, marketing and sales. We assess experience, present qualified candidates and support your hiring decisions.','Spezialisierte Personalberatung und Active Sourcing für Immobilien, IT, Marketing und Vertrieb. Wir prüfen relevante Erfahrung, stellen qualifizierte Kandidaten vor und begleiten Ihre Personalentscheidung.'))
    num=lambda x:x.replace('.',',') if de else x
    b='<div class="h2">'
    # hero
    b+='<section class="wrap hx"><div class="blob a"></div><div class="blob b"></div><div><span class="kick">'+tx('Independent search · Germany & Switzerland','Unabhängige Personalsuche · Deutschland & Schweiz')+'</span><h1 data-words>'+th('Hire the people who <em>aren’t looking.</em>','Finden Sie die Menschen, die <em>nicht suchen.</em>')+'</h1><p class="sub">'+tx('Specialist recruitment and direct search for real estate, tech, marketing and sales.','Spezialisierte Personalberatung und Direktsuche für Immobilien, Tech, Marketing und Vertrieb.')+'</p><div class="acts"><a class="button" href="#kontakt">'+tx('Discuss your next hire','Ihre nächste Besetzung besprechen')+'</a>'+a('work.html',t(P('See our work','Projekte ansehen')),'text-link')+'</div></div>'
    b+='<div class="vis"><div class="arch" data-par="14"><img src="/preview-assets/art-network.svg" width="800" height="1100" alt="'+tx('Illustrated network of people being connected','Illustriertes Netzwerk verbundener Personen')+'" fetchpriority="high"></div><div class="ring" data-par="-24"><img src="/preview-assets/art-real-estate.svg" width="1400" height="933" alt="'+tx('Illustrated city skyline','Illustrierte Stadtansicht')+'"></div>'
    b+='<div class="live" data-par="28" aria-label="'+tx('Example search','Beispielsuche')+'"><small>'+tx('One search, start to hire','Eine Suche, vom Start zur Besetzung')+'</small><div class="row"><b>30</b><span>'+tx('profiles sourced','Profile recherchiert')+'</span></div><div class="row"><b>20</b><span>'+tx('positive replies','positive Rückmeldungen')+'</span></div><div class="row"><b>5</b><span>'+tx('first calls','Erstgespräche')+'</span></div><div class="row"><b>1</b><span>'+tx('hire · 1.5 weeks','Besetzung · 1,5 Wochen')+'</span></div></div>'
    b+='<div class="chipf"><i></i>'+tx('Germany & Switzerland','Deutschland & Schweiz')+'</div></div></section>'
    # ticker of real roles
    roles=[]
    for m in MARKETS:
        for r in t(m['roles']): roles.append(r.split(' / ')[0])
    spans=''.join('<span>'+e(r)+'</span>' for r in roles)
    b+='<div class="tick" aria-label="'+tx('Roles we recruit for','Positionen, die wir besetzen')+'"><div aria-hidden="true">'+spans+spans+'</div></div>'
    b+=sold_problem()+sold_blind()
    # picker
    b+='<section class="pick sec2" id="markets"><div class="wrap"><span class="kick">'+tx('Industries & specialisms','Branchen & Fachbereiche')+'</span><h2 class="h2t">'+th('What are you <em>hiring for?</em>','Was möchten Sie <em>besetzen?</em>')+'</h2><div class="tabs" role="tablist" aria-label="'+tx('Choose an industry','Branche wählen')+'">'
    for i,m in enumerate(MARKETS):
        b+=f'<button type="button" role="tab" id="tab-{i}" aria-controls="pnl-{i}" aria-selected="{"true" if i==0 else "false"}" tabindex="{0 if i==0 else -1}"><svg viewBox="0 0 24 24" aria-hidden="true">{ICONS[m["slug"]]}</svg>{e(t(m["name"]))}</button>'
    b+='</div>'
    for i,m in enumerate(MARKETS):
        rl=''.join('<span>'+e(r.split(' / ')[0])+'</span>' for r in t(m['roles'])[:6])
        case=next((c for c in cases if c['file']=='case-study-'+m['tags'][0]+'.html'),None) if m['tags'] else None
        if case:
            d=case['locales'][LANG];val,lab=d['metrics'][0]
            side=f'<a class="pcase" href="{url(case["file"])}"><div><small>{tx("Recent search","Aktuelles Projekt")}</small><b>{e(val)}</b><span>{e(lab)}</span></div><em>{e(d["title"])} →</em></a>'
        else:
            side='<div class="pnone">'+tx('Tell us about the role. We will tell you honestly whether we can reach the right people.','Beschreiben Sie uns die Position. Wir sagen Ihnen ehrlich, ob wir die richtigen Menschen erreichen.')+'</div>'
        b+=f'<div class="panel{" on" if i==0 else ""}" role="tabpanel" id="pnl-{i}" aria-labelledby="tab-{i}"><div><h3>{e(t(m["name"]))}</h3><p class="k">{e(t(m["kicker"]))}</p><div class="roles">{rl}</div><div class="go"><a class="button" href="{url(m["slug"]+".html")}">{tx("Explore this field","Fachbereich ansehen")}</a><a class="button outline" href="#kontakt">{tx("Start a search","Suche starten")}</a></div></div>{side}</div>'
    b+='</div></section>'
    # funnel
    fd={'inbound':{'stages':[[1071,t(P('applications received','eingegangene Bewerbungen'))],[90,t(P('first conversations','Erstgespräche'))],[13,t(P('technical interviews','technische Interviews'))],[5,t(P('passed assessment','fachlich geeignet'))],[1,t(P('successful hire','erfolgreiche Besetzung'))]],'time':t(P('Months of recruitment work','Monatelanger Recruiting-Aufwand'))},
        'direct':{'stages':[[30,t(P('relevant profiles sourced','passende Profile recherchiert'))],[20,t(P('positive responses','positive Rückmeldungen'))],[5,t(P('first calls','Erstgespräche'))],[1,t(P('successful hire','erfolgreiche Besetzung'))]],'time':t(P('1.5 weeks to hire','1,5 Wochen bis zur Besetzung'))}}
    b+=f'<section class="fx sec2" id="search-comparison" data-funnel="{e(json.dumps(fd,ensure_ascii=False))}"><div class="wrap"><span class="kick">{tx("Inbound vs. active sourcing","Inbound vs. Active Sourcing")}</span><h2 class="h2t">{th("1,071 applications. Or <em>30 profiles, 5 conversations.</em>","1.071 Bewerbungen. Oder <em>30 Profile, 5 Gespräche.</em>")}</h2>'
    b+=f'<div class="seg" role="group" aria-label="{tx("Compare approaches","Vorgehen vergleichen")}"><button type="button" data-m="inbound" aria-pressed="true">{tx("Inbound applications","Eingehende Bewerbungen")}</button><button type="button" data-m="direct" aria-pressed="false">{tx("MuJobs direct search","MuJobs-Direktsuche")}</button></div>'
    b+='<div class="fgrid"><div class="dots2" aria-hidden="true"></div><div><ul class="stages"></ul><p class="ftime" aria-live="polite"></p></div></div>'
    b+='<p class="fnote">'+tx('Figures from two separate projects with different roles and requirements. Results illustrate these searches; timing varies by assignment.','Zahlen aus zwei eigenständigen Projekten mit unterschiedlichen Positionen und Anforderungen. Die Ergebnisse beziehen sich auf diese Suchen; die Dauer variiert je Auftrag.')+'</p></div></section>'
    b+=sold_vs()+sold_pipeline()
    # method
    st=[(P('Understand','Verstehen'),P('Define the role together.','Position gemeinsam definieren.'),P('Search brief','Suchprofil')),(P('Identify & engage','Identifizieren & ansprechen'),P('Map the market. Reach out personally.','Markt recherchieren. Persönlich ansprechen.'),P('Candidate pipeline','Kandidatenpipeline')),(P('Qualify','Qualifizieren'),P('Check experience, motivation, availability.','Erfahrung, Motivation, Verfügbarkeit prüfen.'),P('Shortlist','Vorauswahl')),(P('Decide','Entscheiden'),P('Coordinate interviews and feedback.','Interviews und Feedback koordinieren.'),P('Hiring decision','Besetzung'))]
    b+='<section class="mx sec2" id="method"><div class="wrap"><span class="kick">'+tx('The MuJobs method','Die MuJobs-Methode')+'</span><h2 class="h2t">'+th('Four steps. <em>You decide.</em>','Vier Schritte. <em>Sie entscheiden.</em>')+'</h2><ol>'
    for i,(h,c,g) in enumerate(st):
        b+=f'<li style="--i:{i}"><div class="n">{i+1}</div><h3>{e(t(h))}</h3><p>{e(t(c))}</p><span class="get">→ {e(t(g))}</span></li>'
    b+='</ol></div></section>'
    b+=sold_proof()
    # work carousel
    b+='<section class="wx sec2" id="work" data-railwrap><div class="wrap wxh"><div><span class="kick">'+tx('Selected work','Ausgewählte Projekte')+'</span><h2 class="h2t">'+th('Searches that <em>ended in hires.</em>','Suchen, die <em>zur Besetzung führten.</em>')+'</h2></div><div class="arrows"><button type="button" data-d="prev" aria-label="'+tx('Previous','Zurück')+'"><svg viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></svg></button><button type="button" data-d="next" aria-label="'+tx('Next','Weiter')+'"><svg viewBox="0 0 24 24"><path d="M9 5l7 7-7 7"/></svg></button></div></div><div class="rail" tabindex="0" aria-label="'+tx('Case studies','Projekte')+'">'
    for i,c in enumerate(cases):
        d=c['locales'][LANG];cat=sector_for(c);val,lab=d['metrics'][0]
        b+=f'<a class="cc d{i%3}" href="{url(c["file"])}"><img src="/preview-assets/{IMG[cat]}" alt="" loading="lazy" width="1400" height="933"><span class="tag">{e(t(sector(cat)["name"]))}</span><span class="arr">{ARW}</span><b>{e(val)}</b><div class="ml">{e(lab)}</div><h3>{e(d["title"])}</h3></a>'
    b+='</div><div class="wrap" style="margin-top:12px">'+a('work.html',t(P('Browse all work','Alle Projekte ansehen')),'button outline')+'</div></section>'
    # bento
    b+='<section class="bx sec2"><div class="wrap"><span class="kick">'+tx('Specialisms','Fachbereiche')+'</span><h2 class="h2t">'+th('Seven fields. <em>One standard.</em>','Sieben Fachbereiche. <em>Ein Anspruch.</em>')+'</h2><div class="bento">'
    for m in MARKETS:
        b+=f'<a class="spot" href="{url(m["slug"]+".html")}"><svg class="go" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17L17 7M8 7h9v9"/></svg><svg class="i" viewBox="0 0 24 24" aria-hidden="true">{ICONS[m["slug"]]}</svg><div><b>{e(t(m["name"]))}</b><small>{e(t(m["kicker"]))}</small></div></a>'
    b+='</div></div></section>'
    # insights
    ent=journal_entries()[:3]
    b+='<section class="sec2"><div class="wrap"><div class="wxh"><div><span class="kick">'+tx('Insights','Einblicke')+'</span><h2 class="h2t">'+th('Short reads for <em>hard-to-fill roles.</em>','Kurz gelesen für <em>schwierige Besetzungen.</em>')+'</h2></div>'+a('insights.html',t(P('All insights','Alle Einblicke')),'button outline')+'</div><div class="ix">'
    for en in ent:
        b+=f'<a class="ic spot" href="{url("insight-"+en["slug"]+".html")}"><div><small>{e(en["category"])}</small><h3>{e(en["data"]["title"])}</h3></div><span>{en["minutes"]} {tx("min read","Min. Lesezeit")} →</span></a>'
    b+='</div></div></section>'
    b+=sold_fit()
    # final cta
    subj=t(P('Search request','Suchanfrage'));body=t(P('Hello MuJobs, I would like to discuss a hire.','Guten Tag, ich möchte eine Besetzung besprechen.'))
    b+=f'<section class="wrap fin" id="kontakt"><div class="finbox"><span class="kick" style="color:var(--mint2)">{tx("Let’s talk","Sprechen wir")}</span><h2 class="h2t">{th("Which role is <em>hardest to fill?</em>","Welche Position ist <em>am schwersten zu besetzen?</em>")}</h2><form class="rf" id="rolefill" data-subject="{e(subj)}" data-body="{e(body)}"><label class="sr-only" for="rf-in" style="position:absolute;left:-999px">{tx("Role","Position")}</label><input id="rf-in" placeholder="{tx("e.g. Head of Sales, Switzerland","z. B. Vertriebsleiter, Schweiz")}"><button class="button" type="submit">{tx("Send request","Anfrage senden")}</button></form><a class="mail" href="mailto:mujtaba@mujobs.de">mujtaba@mujobs.de</a></div></section></div>'
    b+='<link rel="stylesheet" href="/sold.css"><script src="/sold.js" defer></script><script src="/home2.js" defer></script>'
    page('index.html',title,desc,b)

def sec_img(cat):return '/preview-assets/'+IMG[cat]
def case_cc(c,i,sector_attr=False):
    d=c['locales'][LANG];cat=sector_for(c);val,lab=d['metrics'][0]
    at=f' data-sector="{cat}"' if sector_attr else ''
    return f'<a class="cc d{i%3} spot" href="{url(c["file"])}"{at}><img src="{sec_img(cat)}" alt="" loading="lazy" width="1400" height="933"><span class="tag">{e(t(sector(cat)["name"]))}</span><span class="arr">{ARW}</span><b>{e(val)}</b><div class="ml">{e(lab)}</div><h3>{e(d["title"])}</h3></a>'
def rail_section(kick,headline,items,more=None):
    out=f'<section class="wx sec3" data-railwrap><div class="wrap wxh"><div><span class="kick">{kick}</span><h2 class="h2t">{headline}</h2></div><div class="arrows"><button type="button" data-d="prev" aria-label="{tx("Previous","Zurück")}"><svg viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></svg></button><button type="button" data-d="next" aria-label="{tx("Next","Weiter")}"><svg viewBox="0 0 24 24"><path d="M9 5l7 7-7 7"/></svg></button></div></div><div class="rail" tabindex="0" aria-label="{tx("Case studies","Projekte")}">{items}</div>'
    if more:out+='<div class="wrap" style="margin-top:12px">'+more+'</div>'
    return out+'</section>'
def cta2(role=''):
    subj=t(P('Search request','Suchanfrage'));body=t(P('Hello MuJobs, I would like to discuss a hire.','Guten Tag, ich möchte eine Besetzung besprechen.'))
    return f'<section class="wrap fin" id="kontakt"><div class="finbox"><span class="kick" style="color:var(--mint2)">{tx("Let’s talk","Sprechen wir")}</span><h2 class="h2t">{th("Which role is <em>hardest to fill?</em>","Welche Position ist <em>am schwersten zu besetzen?</em>")}</h2><form class="rf" data-subject="{e(subj)}" data-body="{e(body)}"><label style="position:absolute;left:-999px" for="rf-in">{tx("Role","Position")}</label><input id="rf-in" value="{e(role)}" placeholder="{tx("e.g. Head of Sales, Switzerland","z. B. Vertriebsleiter, Schweiz")}"><button class="button" type="submit">{tx("Send request","Anfrage senden")}</button></form><a class="mail" href="mailto:mujtaba@mujobs.de">mujtaba@mujobs.de</a></div></section>'
def crumbs(*parts):
    return '<nav class="crumb" aria-label="'+tx('Breadcrumb','Brotkrumen')+'">'+'<span>/</span>'.join(parts)+'</nav>'

def works():
    sectors=[m for m in MARKETS if any(sector_for(c)==m['slug'] for c in cases)]
    fb='<div class="fbar" data-filterbar role="group" aria-label="'+tx('Filter work by sector','Projekte nach Branche filtern')+'"><button type="button" data-f="all" aria-pressed="true">'+tx('All work','Alle Projekte')+'</button>'+''.join(f'<button type="button" data-f="{m["slug"]}" aria-pressed="false">{e(t(m["name"]))}</button>' for m in sectors)+'<output data-count-out aria-live="polite"></output></div>'
    body='<section class="wrap ph2">'+crumbs(a('index.html',t(P('Home','Start'))),tx('Our work','Unsere Projekte'))+'<span class="kick">'+tx('Our work','Unsere Projekte')+'</span><h1 data-words>'+th('Searches that <em>ended in hires.</em>','Suchen, die <em>zur Besetzung führten.</em>')+'</h1><p class="lead">'+tx('Real estate, tech, marketing, sales and pharma. Pick a project.','Immobilien, Tech, Marketing, Vertrieb und Pharma. Wählen Sie ein Projekt.')+'</p>'+fb+'</section>'
    body+='<section class="wrap"><div class="cgrid">'+''.join(case_cc(c,i,True) for i,c in enumerate(cases))+'</div></section>'+cta2()
    page('work.html',t(P('Recruitment Case Studies & Search Projects | MuJobs','Recruiting-Fallstudien & Suchprojekte | MuJobs')),t(P('Explore MuJobs recruitment projects in real estate, sales, technology, marketing and pharma. Hiring challenges, search approaches and outcomes.','MuJobs-Suchprojekte für Immobilien, Vertrieb, IT, Marketing und Pharma: Herausforderungen, Suchmethoden und Ergebnisse im Überblick.')),body)

def case_pages():
    heads=[P('The hiring challenge','Die Herausforderung bei der Besetzung'),P('Our recruitment approach','Unser Recruiting-Ansatz'),P('The outcome','Das Ergebnis')]
    for c in cases:
        d=c['locales'][LANG];slug=c['file'][11:-5];cat,heading,context,checks=CASE_DETAIL[slug];m=sector(cat)
        body='<section class="wrap"><div class="chero"><img src="'+sec_img(cat)+'" alt="" width="1400" height="933" fetchpriority="high">'+crumbs(a('index.html',t(P('Home','Start'))),a('work.html',t(P('Our work','Unsere Projekte'))),e(t(m['name'])))+'<span class="tagp">'+e(d['label'])+' · '+e(d['signal'])+'</span><h1>'+e(t(heading))+'</h1><p>'+e(d['intro'])+'</p></div>'
        body+='<div class="kband">'+''.join(f'<div class="kt rv"><b>{e(v)}</b><span>{e(l)}</span></div>' for v,l in d['metrics'])+'</div><p class="kcap">'+tx('Project-specific figures from the existing case record; outcomes for future assignments may differ.','Projektspezifische Angaben aus dem bestehenden Fallbericht; Ergebnisse künftiger Besetzungen können abweichen.')+'</p></section>'
        # journey tabs
        tabs='';panels=''
        for i,paras in enumerate(d['sections']):
            tabs+=f'<button type="button" role="tab" id="jt-{i}" aria-controls="jp-{i}" aria-selected="{"true" if i==0 else "false"}" tabindex="{0 if i==0 else -1}"><i>{i+1}</i>{e(t(heads[i]))}</button>'
            panels+=f'<div class="tp{" on" if i==0 else ""}" role="tabpanel" id="jp-{i}" aria-labelledby="jt-{i}"><h3>{e(t(heads[i]))}</h3>'+''.join(p(x) for x in paras)+'</div>'
        body+=f'<section class="wrap journey" data-jtabs><span class="kick">{tx("The assignment","Das Projekt")}</span><h2 class="h2t">{th("From brief to <em>hire.</em>","Vom Briefing zur <em>Besetzung.</em>")}</h2><div class="jt" role="tablist" aria-label="{tx("Project story","Projektverlauf")}">{tabs}</div>{panels}</section>'
        # brief checklist
        chk=''.join(f'<label><input type="checkbox"><span>{e(x)}</span></label>' for x in t(checks))
        body+=f'<section class="wrap"><div class="brief"><div class="checks" data-checks><h3>{tx("Is your brief this precise?","Ist Ihr Anforderungsprofil so präzise?")}</h3><div class="meter"><div><i data-fill></i></div><span data-prog></span></div>{chk}</div>'
        body+=f'<div class="briefcopy"><span class="kick">{tx("Understanding the position","Die Anforderungen der Position")}</span><h2 class="h2t" style="font-size:clamp(30px,3.6vw,46px)">{th("Tick what you <em>already know.</em>","Haken Sie ab, was Sie <em>schon wissen.</em>")}</h2>{p(t(context))}'
        body+=f'<div class="go"><a class="button" href="#kontakt">{tx("Discuss a similar role","Eine ähnliche Position besprechen")}</a>{a(cat+".html",t(m["title"]).rstrip("."),"text-link")}</div></div></div>'
        ar=next(x for x in articles if x['slug']==m['article']);ad=ar['locales'][LANG]
        body+=f'<a class="relart rv" href="{url("insight-"+m["article"]+".html")}"><small>{tx("Read next","Weiterlesen")}</small><h3>{e(ad["title"])}</h3><span>{tx("Read article","Artikel lesen")} →</span></a></section>'
        others=[x for x in m['tags'] if x!=slug][:4]
        if others:
            items=''.join(case_cc(next(cc for cc in cases if cc['file']=='case-study-'+tg+'.html'),i) for i,tg in enumerate(others))
            body+=rail_section(tx('Related work','Ähnliche Projekte'),th('More <em>searches</em> like this.','Weitere <em>Suchen</em> dieser Art.'),items)
        body+=cta2(t(heading).rstrip('.'))
        page(c['file'],t(heading)+' | MuJobs',d['intro'],body)

CHECK='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 6L9 17l-5-5"/></svg>'
def market_pages():
    for m in MARKETS:
        slug=m['slug'];cat=slug
        body='<section class="wrap mh"><div class="blob a"></div><div>'+crumbs(a('index.html',t(P('Home','Start'))),a('index.html#markets',t(P('Industries','Branchen'))),e(t(m['name'])))+'<span class="kick">'+e(t(m['kicker']))+'</span><h1 data-words>'+e(t(m['title']))+'</h1><p class="lead">'+e(t(m['intro']))+'</p><div class="acts" style="display:flex;gap:14px;flex-wrap:wrap;margin-top:32px;align-items:center"><a class="button" href="#kontakt">'+tx('Start a search','Suche starten')+'</a>'+(a('work.html',t(P('See our work','Projekte ansehen')),'text-link') if m['tags'] else '')+'</div></div>'
        body+='<div class="vis"><div class="arch" data-par="12"><img src="'+sec_img(cat)+'" alt="" width="1400" height="933" fetchpriority="high"></div><div class="ic2" data-par="-20"><svg viewBox="0 0 24 24" aria-hidden="true">'+ICONS[slug]+'</svg></div></div></section>'
        roles=''.join('<span>'+e(r.split(' / ')[0])+'</span>' for r in t(m['roles']))
        body+='<section class="wrap" style="padding-bottom:24px"><span class="kick">'+tx('Roles at a glance','Positionen im Überblick')+'</span><h2 class="h2t">'+th('Positions we <em>recruit for.</em>','Positionen, die wir <em>besetzen.</em>')+'</h2><div class="chipsx">'+roles+'</div></section>'
        body+='<section class="wrap sec3"><div class="pull rv"><small>'+tx('The hiring challenge','Die Herausforderung bei der Besetzung')+'</small><p>'+e(t(m['problem']))+'</p></div></section>'
        ev=''.join(f'<div class="rv spot">{CHECK}<p>{e(x)}</p></div>' for x in t(m['evidence']))
        body+='<section class="wrap" style="padding-bottom:24px"><span class="kick">'+tx('What we assess','Was wir prüfen')+'</span><h2 class="h2t">'+th('The evidence behind <em>a relevant shortlist.</em>','Die Grundlage einer <em>passenden Vorauswahl.</em>')+'</h2><div class="evg">'+ev+'</div></section>'
        sp=[(P('Brief','Briefing'),P('Agree what is essential.','Das Wesentliche klären.')),(P('Map','Markt'),P('Research the relevant market.','Relevanten Markt recherchieren.')),(P('Approach','Ansprache'),P('Personal outreach to candidates.','Persönliche Kandidatenansprache.')),(P('Shortlist','Vorauswahl'),P('Clear reasoning, open questions visible.','Klare Begründung, offene Fragen sichtbar.'))]
        body+='<section class="wrap sec3"><span class="kick">'+tx('How we search','Wie wir suchen')+'</span><h2 class="h2t">'+th('Map the market. <em>Make the connection.</em>','Den Markt verstehen. <em>Die Verbindung herstellen.</em>')+'</h2><div class="ms">'+''.join(f'<div class="rv"><i>{i+1}</i><h3>{e(t(h))}</h3><p>{e(t(c))}</p></div>' for i,(h,c) in enumerate(sp))+'</div><p class="mapcopy">'+e(t(m['map']))+'</p></section>'
        if m['tags']:
            items=''.join(case_cc(next(cc for cc in cases if cc['file']=='case-study-'+tg+'.html'),i) for i,tg in enumerate(m['tags']))
            body+=rail_section(tx('Completed work in this field','Besetzungen in diesem Fachbereich'),th('From brief <em>to hire.</em>','Vom Briefing <em>zur Besetzung.</em>'),items,a('work.html',t(P('Browse all work','Alle Projekte ansehen')),'button outline'))
        ar=next(x for x in articles if x['slug']==m['article']);ad=ar['locales'][LANG]
        body+=f'<section class="wrap"><a class="relart rv" href="{url("insight-"+m["article"]+".html")}" style="margin-top:0"><small>{tx("Read next","Weiterlesen")}</small><h3>{e(ad["title"])}</h3><span>{tx("Read article","Artikel lesen")} →</span></a></section><div style="height:96px"></div>'
        body+=cta2()
        page(slug+'.html',t(m['title']).rstrip('.')+' | MuJobs',t(m['intro']),body)

def works_classic():
    body=hero(t(P('OUR WORK','UNSERE PROJEKTE')),t(P('Recruitment projects and completed placements.','Recruiting-Projekte und erfolgreiche Besetzungen.')),t(P('Recruitment projects across real estate, technology, marketing, sales and pharmaceuticals. Review the requirements, our approach and the outcome of each assignment.','Erfolgreiche Besetzungen in Immobilien, IT, Marketing, Vertrieb und Pharma. Entdecken Sie Anforderungsprofil, Markt, Direktansprache und Ergebnis jedes Suchprojekts.')))
    body+='<section class="wrap section compact"><div class="filters" hidden aria-label="'+tx('Filter work by sector','Projekte nach Branche filtern')+'"><button type="button" data-filter="all" aria-pressed="true">'+tx('All work','Alle Projekte')+'</button>'
    for m in MARKETS:
        if any(sector_for(c)==m['slug'] for c in cases):body+=f'<button type="button" data-filter="{m["slug"]}" aria-pressed="false">{e(t(m["name"]))}</button>'
    body+='</div><p class="result-count" aria-live="polite"></p>'+work_cards()+'</section>'+cta()
    page('work.html',t(P('Recruitment Case Studies & Search Projects | MuJobs','Recruiting-Fallstudien & Suchprojekte | MuJobs')),t(P('Explore MuJobs recruitment projects in real estate, sales, technology, marketing and pharma. Hiring challenges, search approaches and outcomes.','MuJobs-Suchprojekte für Immobilien, Vertrieb, IT, Marketing und Pharma: Herausforderungen, Suchmethoden und Ergebnisse im Überblick.')),body)
def case_pages_classic():
    for c in cases:
        d=c['locales'][LANG];slug=c['file'][11:-5];cat,heading,context,checks=CASE_DETAIL[slug];m=sector(cat)
        body=hero(d['label'],t(heading),d['intro'],('work.html',t(P('All work','Alle Projekte'))))
        body+='<section class="wrap case-summary"><span class="pill">'+e(d['signal'])+'</span><div class="metrics">'+''.join(f'<div><strong>{e(v)}</strong><span>{e(label)}</span></div>' for v,label in d['metrics'])+'</div><p class="caption">'+tx('Project-specific figures from the existing case record; outcomes for future assignments may differ.','Projektspezifische Angaben aus dem bestehenden Fallbericht; Ergebnisse künftiger Besetzungen können abweichen.')+'</p></section>'
        body+='<div class="wrap reading-layout"><aside class="contents"><span class="eyebrow">'+tx('ABOUT THIS ASSIGNMENT','ZU DIESEM PROJEKT')+'</span>'
        heads=[P('The hiring challenge','Die Herausforderung bei der Besetzung'),P('Our recruitment approach','Unser Recruiting-Ansatz'),P('The outcome','Das Ergebnis'),P('Understanding the position','Die Anforderungen der Position'),P('Planning your next recruitment assignment','Eine vergleichbare Position besetzen')]
        body+=''.join(f'<a href="#section-{i}">{i+1:02d} · {e(t(h))}</a>' for i,h in enumerate(heads))+'</aside><article class="reading">'
        for i,paras in enumerate(d['sections']):body+=f'<section id="section-{i}"><span class="eyebrow">0{i+1}</span><h2>{e(t(heads[i]))}</h2>'+''.join(p(x) for x in paras)+'</section>'
        body+='<section id="section-3"><span class="eyebrow">04</span><h2>'+e(t(heads[3]))+'</h2>'+p(t(context))+'<div class="callout"><h3>'+tx('Questions that make the brief more precise','Fragen für ein genaueres Anforderungsprofil')+'</h3>'+bullets(t(checks))+'</div></section>'
        body+='<section id="section-4"><span class="eyebrow">05</span><h2>'+e(t(heads[4]))+'</h2>'+p(t(P('Start with the work the new person will own, the business context and the constraints that cannot change. Separate essential experience from preferences. That gives the market mapping a clear direction and makes it easier to explain why someone belongs on the shortlist.','Beginnen Sie mit der künftigen Verantwortung, dem Unternehmenskontext und unveränderlichen Rahmenbedingungen. Trennen Sie notwendige Erfahrung von Präferenzen. So erhält die Marktanalyse eine klare Richtung und die Vorauswahl eine nachvollziehbare Begründung.')))+p(t(P('A similar title is only a research starting point. In an initial conversation, we would clarify the project or team, the practical conditions and the evidence you need to make a decision. The scope of sourcing, candidate qualification and interview coordination can then be agreed around the actual requirement.','Eine ähnliche Stellenbezeichnung ist lediglich ein Ausgangspunkt für die Recherche. Im Erstgespräch klären wir Projekt oder Team, praktische Bedingungen und die benötigten Nachweise für Ihre Entscheidung. Darauf aufbauend lässt sich der Umfang von Sourcing, Kandidatenprüfung und Interviewkoordination vereinbaren.')))+a(cat+'.html',t(m['title']),'text-link')+'</section>'+related_article(m['article'])+'</article></div>'
        others=[x for x in m['tags'] if x!=slug][:2]
        if others:body+='<section class="wrap section"><div class="section-heading"><span class="eyebrow">'+tx('RELATED WORK','ÄHNLICHE PROJEKTE')+'</span><h2>'+tx('Related recruitment projects.','Weitere Recruiting-Projekte.')+'</h2></div>'+work_cards(others)+'</section>'
        body+=cta();page(c['file'],t(heading)+' | MuJobs',d['intro'],body)
def market_pages_classic():
    for m in MARKETS:
        body=hero(t(m['kicker']),t(m['title']),t(m['intro']),('index.html#markets',t(P('All industries & specialisms','Alle Branchen & Fachbereiche'))))
        roles_intro='<section id="roles"><span class="eyebrow">'+tx('ROLES AT A GLANCE','POSITIONEN IM ÜBERBLICK')+'</span><h2>'+tx('Positions we recruit for','Positionen, die wir besetzen')+'</h2><div class="role-list">'+''.join('<div>'+e(r)+'</div>' for r in t(m['roles']))+'</div></section>'
        body+='<div class="wrap sector-roles">'+roles_intro+'</div>'
        body+='<div class="wrap reading-layout"><aside class="contents"><span class="eyebrow">'+tx('IN THIS PRACTICE','IN DIESEM FACHBEREICH')+'</span>'+''.join(f'<a href="#{id}">{e(t(label))}</a>' for id,label in [('challenge',P('The hiring challenge','Die Herausforderung bei der Besetzung')),('roles',P('Positions we recruit for','Unsere Fachbereiche')),('assessment',P('What we assess','Was wir prüfen')),('approach',P('How we search','Wie wir suchen'))])+'</aside><article class="reading">'
        body+='<section id="challenge"><span class="eyebrow">01</span><h2>'+tx('Industry-specific recruitment challenges','Branchenspezifische Herausforderungen bei der Besetzung')+'</h2>'+p(t(m['problem']))+'</section>'

        body+='<section id="assessment"><span class="eyebrow">03</span><h2>'+tx('The evidence behind a relevant shortlist','Die Grundlage einer passenden Vorauswahl')+'</h2>'+p(t(P('We assess candidates against the responsibilities of the position. We agree the criteria with you for each assignment so that the shortlist reflects your specific requirements.','Wir bewerten Kandidaten anhand der Aufgaben und Verantwortlichkeiten der Position. Die Auswahlkriterien stimmen wir für jeden Auftrag mit Ihnen ab, damit die Vorauswahl Ihren konkreten Anforderungen entspricht.')))+bullets(t(m['evidence']))+'</section>'
        body+='<section id="approach"><span class="eyebrow">04</span><h2>'+tx('Map the market. Make the connection.','Den Markt verstehen. Die Verbindung herstellen.')+'</h2>'+p(t(m['map']))+'<div class="callout"><h3>'+tx('What the search can include','Was die Suche umfassen kann')+'</h3>'+bullets(t(P(['A focused briefing and role-specific market map.','Relevant profile research and personal candidate outreach.','Initial qualification, follow-ups and interview coordination.','A shortlist with clear reasoning and visible open questions.'],['Ein gezieltes Briefing und eine auf die Position abgestimmte Marktanalyse.','Recherche passender Profile und persönliche Kandidatenansprache.','Eine erste Eignungsprüfung, die weitere Kontaktpflege und die Koordination der Interviews.','Eine fundierte Vorauswahl mit transparenten offenen Fragen.'])))+'</div></section>'
        body+='<section><h2>'+tx('Define the recruitment brief','Das Anforderungsprofil gemeinsam definieren')+'</h2>'+p(t(P('Tell us about the position, location, team structure and the challenges you have faced in filling the vacancy. Together, we can distinguish what is essential from what is flexible and agree a search that fits the business.','Beschreiben Sie uns die Aufgaben der Position, den Standort, die Teamstruktur und die bisherigen Schwierigkeiten bei der Besetzung. Gemeinsam trennen wir unverzichtbare Anforderungen von flexiblen Punkten und vereinbaren eine Suche, die zum Unternehmen passt.')))+'</section>'+related_article(m['article'])+'</article></div>'
        if m['tags']:body+='<section class="wrap section"><div class="section-heading"><span class="eyebrow">'+tx('COMPLETED WORK IN THIS SECTOR','BESETZUNGEN IN DIESEM FACHBEREICH')+'</span><h2>'+tx('From the brief to the right person.','Vom Anforderungsprofil zur Besetzung.')+'</h2></div>'+work_cards(m['tags'])+'</section>'
        body+=cta();page(m['slug']+'.html',t(m['title']).rstrip('.')+' | MuJobs',t(m['intro']),body)
def journal_entries():
    entries=[]
    topics={'passive-candidate-sourcing':'sourcing','active-sourcing-vs-job-advertising':'sourcing','building-candidate-pipelines':'sourcing','evidence-led-candidate-shortlists':'assessment','recruitment-germany-switzerland':'sourcing'}
    for ar in sorted(dated_articles,key=lambda ar:ar['published'],reverse=True):
        d=ar['locales'][LANG]
        topic=ar.get('topic','real-estate')
        category=d.get('category') if ar.get('topic') else None
        category=category or (t(P('Active sourcing','Active Sourcing')) if topic=='sourcing' else t(P('Candidate assessment','Kandidatenauswahl')) if topic=='assessment' else t(P('Real estate recruitment','Immobilien-Recruiting')))
        entries.append({'ar':ar,'data':d,'slug':ar['slug'],'dated':True,'topic':topic,'category':category})
    for i,ar in enumerate(articles):
        d=ar['locales'][LANG];topic=topics.get(ar['slug'],'real-estate')
        entries.append({'ar':ar,'data':d,'slug':ar['slug'],'dated':False,'index':i,'topic':topic,'category':t(P('Candidate assessment','Kandidatenauswahl')) if topic=='assessment' else t(P('Active sourcing','Active Sourcing')) if topic=='sourcing' else t(P('Real estate recruitment','Immobilien-Recruiting'))})
    for en in entries:
        d=en['data'];paras=d['opening'][:]
        if en['dated']:
            for sec in d['sections']:
                paras+=sec.get('paragraphs',[])+sec.get('items',[])+sec.get('paragraphs_after',[])
                for group in sec.get('comparison',[]):paras+=group.get('items',[])
        else:paras += [t(sec[1]) for sec in ARTICLE_SECTIONS[en['index']]]
        en['minutes']=max(3,math.ceil(len(' '.join(paras).split())/180))
        en['date']=en['ar'].get('published','')
    return entries

def journal_date(date):
    if not date:return t(P('Practical guide','Praxiswissen'))
    y,m,d=date.split('-')
    months=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'] if LANG=='en' else ['Jan.','Feb.','März','Apr.','Mai','Juni','Juli','Aug.','Sept.','Okt.','Nov.','Dez.']
    return str(int(d))+('. ' if LANG=='de' else ' ')+months[int(m)-1]+' '+y

def journal_card(en,featured=False):
    d=en['data'];link=url('insight-'+en['slug']+'.html');date=journal_date(en['date']);mins=str(en['minutes'])+' '+t(P('min read','Min. Lesezeit'))
    cls='journal-feature' if featured else 'journal-card'
    out=f'<article class="{cls}" data-blog-item data-topic="{en["topic"]}">'
    if featured:
        out+='<div class="journal-feature-copy"><span class="journal-kicker">'+tx('LATEST ARTICLE','AKTUELLER ARTIKEL')+'</span>'
    out+='<div class="journal-meta"><span>'+e(en['category'])+'</span><span>'+e(date)+'</span></div><h2><a href="'+link+'">'+e(d['title'])+'</a></h2><p>'+e(d['intro'])+'</p><div class="journal-card-bottom"><span>'+e(mins)+'</span><a href="'+link+'" class="journal-read">'+tx('Read article','Artikel lesen')+' <span aria-hidden="true">↗</span></a></div>'
    if featured:
        hero_image=en['ar'].get('hero_image','/preview-assets/workplace.jpg')
        hero_caption=d.get('hero_caption',t(P('Reach the market. Start the right conversations.','Den Markt erreichen. Die richtigen Gespräche starten.')))
        out+='</div><a href="'+link+'" class="journal-feature-image" tabindex="-1" aria-hidden="true"><img src="'+e(hero_image)+'" alt="" width="1400" height="933" fetchpriority="high"><span>'+e(hero_caption)+'</span></a>'
    return out+'</article>'

def insight_pages():
    entries=journal_entries()
    body='<section class="wrap journal-intro"><div><span class="journal-kicker">'+tx('MUJOBS / INSIGHTS','MUJOBS / EINBLICKE')+'</span><h1>'+tx('Recruitment knowledge.','Recruiting-Wissen.')+'<br><em>'+tx('Better decisions.','Fundierte Entscheidungen.')+'</em></h1></div><p>'+tx('Practical guidance for founders, hiring managers and HR teams recruiting specialist and leadership talent across technology, marketing, commercial functions and real estate.','Praxiswissen für Gründer, Hiring Manager und HR-Teams, die Fach- und Führungskräfte in Technologie, Marketing, kaufmännischen Funktionen und Immobilien rekrutieren.')+'</p></section>'
    body+='<section class="wrap journal-library" aria-label="'+tx('Articles and guides','Artikel und Leitfäden')+'"><div class="journal-tools"><div class="journal-filters" hidden aria-label="'+tx('Filter by topic','Nach Thema filtern')+'">'
    for key,label in [('all',P('All articles','Alle Artikel')),('real-estate',P('Real estate','Immobilien')),('sourcing',P('Active sourcing','Active Sourcing')),('assessment',P('Selection','Auswahl'))]:
        body+=f'<button type="button" data-blog-filter="{key}" aria-pressed="'+('true' if key=='all' else 'false')+'">'+e(t(label))+'</button>'
    body+='</div><label class="journal-search" hidden><span class="sr-only">'+tx('Search articles','Artikel durchsuchen')+'</span><span aria-hidden="true">⌕</span><input type="search" data-blog-search placeholder="'+tx('Search articles','Artikel durchsuchen')+'"></label></div>'
    body+=journal_card(entries[0],True)+'<div class="journal-grid-heading"><span class="journal-kicker">'+tx('THE JOURNAL','ALLE BEITRÄGE')+'</span><p data-blog-count aria-live="polite">'+str(len(entries))+' '+tx('articles','Artikel')+'</p></div><div class="journal-grid">'+''.join(journal_card(en) for en in entries[1:])+'</div><p class="journal-empty" hidden>'+tx('No matching articles. Try a different topic or search term.','Keine passenden Artikel. Wählen Sie ein anderes Thema oder einen anderen Suchbegriff.')+'</p></section>'
    body+='<section class="wrap journal-contact"><span class="journal-kicker">'+tx('FROM INSIGHT TO ACTION','VOM WISSEN ZUR BESETZUNG')+'</span><div><h2>'+tx('Let’s discuss your next hire.','Sprechen wir über Ihre nächste Besetzung.')+'</h2><a class="button" href="mailto:mujtaba@mujobs.de">'+tx('Discuss your vacancy','Personalbedarf besprechen')+' <span aria-hidden="true">↗</span></a></div></section>'
    page('insights.html',t(P('Recruitment Insights & Practical Guides | MuJobs','Recruiting-Wissen und Praxisleitfäden | MuJobs')),t(P('Practical recruitment guides on active sourcing, real estate hiring and candidate assessment for employers in Germany and Switzerland.','Praxisleitfäden zu Active Sourcing, Immobilien-Recruiting und Kandidatenauswahl für Arbeitgeber in Deutschland und der Schweiz.')),body)
    for en in entries:journal_article(en,entries)

def journal_article(en,entries):
    d=en['data'];ar=en['ar'];file='insight-'+en['slug']+'.html';mins=str(en['minutes'])+' '+t(P('min read','Min. Lesezeit'))
    if en['dated']:
        sections=[]
        for sec in d['sections']:
            content=''.join(p(x) for x in sec.get('paragraphs',[]))+bullets(sec.get('items',[]))
            if sec.get('comparison'):
                content+='<div class="journal-comparison">'+''.join('<div><span class="journal-kicker">'+e(group['label'])+'</span>'+bullets(group.get('items',[]))+'</div>' for group in sec['comparison'])+'</div>'
            if sec.get('links'):
                content+='<nav class="journal-inline-links" aria-label="'+tx('Related MuJobs services','Passende MuJobs-Leistungen')+'">'+''.join('<a href="'+e(link['path'])+'">'+e(link['label'])+' ↗</a>' for link in sec['links'])+'</nav>'
            content+=''.join(p(x) for x in sec.get('paragraphs_after',[]))
            sections.append((sec['title'],content))
    else:sections=[(t(head),p(t(para))) for head,para in ARTICLE_SECTIONS[en['index']]]
    body='<div class="wrap journal-back">'+a('insights.html',t(P('← All insights','← Alle Einblicke')))+'</div><header class="wrap journal-article-header"><div class="journal-meta"><span>'+e(en['category'])+'</span><span>'+e(journal_date(en['date']))+'</span><span>'+e(mins)+'</span></div><h1>'+e(d['title'])+'</h1><p class="journal-deck">'+e(d['intro'])+'</p><div class="journal-author"><span class="journal-avatar" aria-hidden="true">m.</span><div><strong>MuJobs</strong><span>'+tx('Specialist recruitment · Germany & Switzerland','Personalberatung · Deutschland & Schweiz')+'</span></div></div></header>'
    body+='<div class="wrap journal-article-layout"><aside class="journal-toc"><details open><summary>'+tx('In this article','In diesem Artikel')+'</summary><nav aria-label="'+tx('Article contents','Artikelinhalt')+'">'+''.join('<a href="#part-'+str(i)+'"><span>'+str(i+1).zfill(2)+'</span>'+e(re.sub(r'^\d+\.\s*','',head))+'</a>' for i,(head,content) in enumerate(sections))+'</nav></details><div class="journal-aside-note"><span class="journal-kicker">'+tx('YOUR NEXT HIRE','IHRE NÄCHSTE BESETZUNG')+'</span><p>'+tx('Recruitment starts with a clear brief.','Gutes Recruiting beginnt mit klaren Anforderungen.')+'</p><a href="mailto:mujtaba@mujobs.de">'+tx('Talk to MuJobs ↗','Mit MuJobs sprechen ↗')+'</a></div></aside><article class="journal-reading"><div class="journal-opening">'+''.join(p(x) for x in d['opening'])+'</div>'
    body+=''.join('<section id="part-'+str(i)+'"><h2>'+e(head)+'</h2>'+content+'</section>' for i,(head,content) in enumerate(sections))
    if en['dated']:
        body+='<section class="journal-sources"><h2>'+tx('Sources and context','Quellen und Kontext')+'</h2>'+p(d['source_note'])+''.join('<p><a href="'+e(x['url'])+'">'+e(x['label'])+' ↗</a></p>' for x in ar['sources'])+'</section>'
        title,copy,label=d['cta_title'],d['cta_text'],d['cta_label']
    else:title=t(P('Turn the guidance into a recruitment brief.','Nutzen Sie dieses Wissen für Ihre nächste Besetzung.'));copy=t(P('Tell us about your vacancy and the experience you need. We will help you define a clear brief and a focused recruitment approach.','Beschreiben Sie uns Ihre offene Position und die erforderliche Erfahrung. Gemeinsam entwickeln wir ein klares Anforderungsprofil und einen gezielten Recruiting-Ansatz.'));label=t(P('Discuss your vacancy','Personalbedarf besprechen'))
    body+='<aside class="journal-article-cta"><span class="journal-kicker">'+tx('TAKE THE NEXT STEP','DER NÄCHSTE SCHRITT')+'</span><h2>'+e(title)+'</h2>'+p(copy)+'<a class="button light" href="mailto:mujtaba@mujobs.de">'+e(label)+' ↗</a></aside></article></div>'
    sales_led_slugs={'stellenanzeige-keine-passenden-bewerbungen-active-sourcing','zu-viele-lebenslaeufe-fundierte-vorauswahl','schluesselposition-offen-recruiting-kapazitaet','passende-profile-einstellungsentscheidung-stockt','hybride-rollen-rekrutieren-anforderungsprofil-active-sourcing','passive-kandidaten-reagieren-nicht-ansprache'}
    if en['slug']=='zu-viele-lebenslaeufe-fundierte-vorauswahl':
        related_pool=entries
    elif en['slug']=='stellenanzeige-keine-passenden-bewerbungen-active-sourcing':
        related_pool=[x for x in entries if x['slug']!='zu-viele-lebenslaeufe-fundierte-vorauswahl']
    else:
        related_pool=[x for x in entries if x['slug'] not in sales_led_slugs]
    related=[x for x in related_pool if x['slug']!=en['slug']]
    related.sort(key=lambda x:x['topic']!=en['topic'])
    body+='<section class="wrap journal-related"><div class="journal-grid-heading"><h2>'+tx('Continue reading','Weitere Einblicke')+'</h2>'+a('insights.html',t(P('All articles ↗','Alle Artikel ↗')),'text-link')+'</div><div class="journal-grid">'+''.join(journal_card(x) for x in related[:3])+'</div></section>'
    schema={'@context':'https://schema.org','@type':'Article','headline':d['title'],'description':d['intro'],'inLanguage':LANG,'author':{'@type':'Organization','name':'MuJobs','url':BASE},'publisher':{'@type':'Organization','name':'MuJobs'},'mainEntityOfPage':BASE+url(file)}
    if en['dated']:schema.update(datePublished=ar['published'],dateModified=ar['modified'])
    page(file,d['title'].rstrip('.')+' | MuJobs',d['intro'],body,'article',schema)

def dated_pages():pass

for LANG in ['en','de']:
    home();works();case_pages();market_pages();insight_pages();dated_pages()
ET.register_namespace('','http://www.sitemaps.org/schemas/sitemap/0.9');ET.register_namespace('xhtml','http://www.w3.org/1999/xhtml')
root=ET.Element('{http://www.sitemaps.org/schemas/sitemap/0.9}urlset')
for file,lang in built:
    node=ET.SubElement(root,'url');ET.SubElement(node,'loc').text=BASE+url(file,lang)
    modification_dates=[ar['modified'] for ar in dated_articles if file == 'insight-'+ar['slug']+'.html' or file == 'insights.html']
    if modification_dates: ET.SubElement(node,'lastmod').text=max(modification_dates)
    for alt in ['en','de','x-default']:ET.SubElement(node,'{http://www.w3.org/1999/xhtml}link',{'rel':'alternate','hreflang':alt,'href':BASE+url(file,'de' if alt=='x-default' else alt)})
ET.ElementTree(root).write(ROOT/'sitemap.xml',encoding='utf-8',xml_declaration=True)
# Explicit routes preserve static source files while exposing clean public URLs.
redirects=[{'source':'/','destination':'/de/','permanent':False},{'source':'/index.html','destination':'/en/','permanent':True}]
rewrites=[]
for file,lang in built:
    if file=='index.html':
        if lang=='de': redirects.append({'source':'/de/index.html','destination':'/de/','permanent':True})
        continue
    source=('/de/' if lang=='de' else '/')+file
    destination=url(file,lang)
    redirects.append({'source':source,'destination':destination,'permanent':True})
    rewrites.append({'source':destination,'destination':source})
(ROOT/'vercel.json').write_text(json.dumps({'redirects':redirects,'rewrites':rewrites},indent=2)+'\n')
print('Built',len(built),'pages in English and German')
