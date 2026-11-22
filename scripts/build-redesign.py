"""Build the reviewable visual redesign using the production content and routes."""
from pathlib import Path
source=Path(__file__).with_name('build-site.py').read_text()
start=source.index("for LANG in ['en','de']:")
exec(source[:start])

IMAGES={'real-estate':'architecture','technology':'workplace','creative-marketing':'team','sales':'workplace','finance':'architecture','executive-support':'team','pharma-healthcare':'workplace'}
def photo(slug,cls=''):
    return '<img class="'+cls+'" src="/preview-assets/'+IMAGES.get(slug,'team')+'.jpg" alt="'+e(t(P('Professional working environment','Professionelles Arbeitsumfeld'))) +'" loading="lazy" width="1400" height="933">'
def nav():
    return a('index.html#services',t(P('Services','Leistungen')))+a('index.html#markets',t(P('Expertise','Fachbereiche')))+a('work.html',t(P('Projects','Projekte')))
def cta():
    return '<section class="contact-band" id="contact"><div class="wrap"><h2>'+tx('Who is missing from your team?','Welche Position fehlt Ihrem Team?')+'</h2><a href="mailto:mujtaba@mujobs.de">mujtaba@mujobs.de</a></div></section>'
def footer():
    return '<footer class="new-footer wrap"><div class="brand">'+brand()+'</div><nav>'+nav()+a('insights.html',t(P('Insights','Einblicke')))+'<a href="mailto:mujtaba@mujobs.de">'+tx('Contact','Kontakt')+'</a></nav><p>© 2026 mujobs. · '+tx('Berlin · Germany & Switzerland','Berlin · Deutschland & Schweiz')+'</p></footer>'
original_page=page
def page(file,title,description,body,kind='website',schema=None):
    original_page(file,title,description,body,kind,schema)
    path=ROOT/('de' if LANG=='de' else ('en' if file=='index.html' else ''))/file
    html=path.read_text().replace('</head>','<meta name="robots" content="noindex,nofollow"><link rel="stylesheet" href="/redesign.css"><script src="/redesign.js" defer></script></head>')
    html=html.replace('<body class="','<body class="redesign ').replace('<body>','<body class="redesign">')
    path.write_text(html)
def hero(kicker,title,intro,back=None):
    key=next((m['slug'] for m in MARKETS if t(m['kicker'])==kicker),'technology')
    return '<section class="wrap visual-page-hero"><div><span class="eyebrow">'+e(kicker)+'</span><h1>'+e(title)+'</h1><p class="lead">'+e(intro)+'</p>'+a('index.html#markets',t(P('Explore our expertise','Unsere Fachbereiche')),'text-link')+'</div><figure>'+photo(key)+'</figure></section>'
def card(c):
    d=c['locales'][LANG];cat=sector_for(c)
    return '<article class="work-card" data-sector="'+cat+'"><a class="project-image" href="'+url(c['file'])+'">'+photo(cat)+'</a><div class="project-copy"><span class="eyebrow">'+e(t(sector(cat)['name']))+'</span><h3>'+a(c['file'],d['title'])+'</h3><p>'+e(d['intro'])+'</p>'+a(c['file'],t(P('View project','Projekt ansehen')),'text-link')+'</div></article>'
def home():
    body='<section class="wrap visual-hero"><div class="hero-copy"><span class="eyebrow">'+tx('RECRUITMENT · GERMANY & SWITZERLAND','PERSONALBERATUNG · DEUTSCHLAND & SCHWEIZ')+'</span><h1>'+tx('The people who move your business forward.','Die Menschen, die Ihr Unternehmen weiterbringen.')+'</h1><p>'+tx('Recruitment and active sourcing for the expertise your team needs.','Personalberatung und Active Sourcing für die Expertise, die Ihr Team braucht.')+'</p><a class="button" href="mailto:mujtaba@mujobs.de">'+tx('Discuss your vacancy','Position besprechen')+'</a></div><figure class="visual-collage"><div class="orange-orbit"></div>'+photo('creative-marketing','hero-main')+'<div class="blue-inset">'+photo('technology')+'<span>'+tx('People. Possibilities. Progress.','Menschen. Möglichkeiten. Fortschritt.')+'</span></div></figure></section>'
    body+='<section class="wrap expertise-section" id="markets"><div class="section-heading"><span class="eyebrow">'+tx('YOUR FIELD. OUR FOCUS.','IHR FACHBEREICH. UNSER FOKUS.')+'</span><h2>'+tx('Expertise that understands your world.','Recruiting, das Ihre Welt versteht.')+'</h2></div><div class="visual-markets">'
    for m in MARKETS:
        body+='<a class="visual-market" href="'+url(m['slug']+'.html')+'">'+photo(m['slug'])+'<div><h3>'+e(t(m['name']))+'</h3><span>'+tx('Explore expertise','Fachbereich entdecken')+'</span></div></a>'
    body+='</div></section><section class="services-section wrap" id="services"><span class="eyebrow">'+tx('WHAT WE TAKE ON','WAS WIR ÜBERNEHMEN')+'</span><h2>'+tx('Your next hire starts beyond the inbox.','Ihre nächste Besetzung beginnt außerhalb des Posteingangs.')+'</h2><div class="service-pair"><article><span class="service-symbol">◎</span><h3>'+tx('Reach relevant talent','Relevante Talente erreichen')+'</h3><p>'+tx('We research the market and approach suitable people personally, including those who are not actively applying.','Wir recherchieren den Markt und sprechen geeignete Personen persönlich an – auch diejenigen, die sich nicht aktiv bewerben.')+'</p></article><article><span class="service-symbol">≋</span><h3>'+tx('Make informed decisions','Fundiert entscheiden')+'</h3><p>'+tx('We clarify experience, motivation and practical conditions, then prepare a reasoned shortlist for your interviews.','Wir klären Erfahrung, Motivation und Rahmenbedingungen und bereiten eine begründete Vorauswahl für Ihre Gespräche vor.')+'</p></article></div></section>'
    body+='<section class="visual-process" id="method"><div class="wrap"><span class="eyebrow">'+tx('THE MUJOBS APPROACH','DER MUJOBS-ANSATZ')+'</span><h2>'+tx('From an open role to a clear decision.','Von der offenen Position zur klaren Entscheidung.')+'</h2><div class="process-track">'
    for head,copy in [(P('Clarify the role','Rolle klären'),P('Agree priorities and responsibilities.','Anforderungen und Verantwortung abstimmen.')),(P('Reach talent','Talente erreichen'),P('Research and approach relevant profiles.','Relevante Profile recherchieren und ansprechen.')),(P('Assess fit','Passung prüfen'),P('Explore evidence and motivation.','Erfahrung und Motivation prüfen.')),(P('Support the decision','Entscheidung vorbereiten'),P('A reasoned shortlist and coordinated interviews.','Begründete Vorauswahl und koordinierte Gespräche.'))]:
        body+='<article><span class="process-node"></span><h3>'+e(t(head))+'</h3><p>'+e(t(copy))+'</p></article>'
    body+='</div></div></section><section class="wrap section" id="work"><div class="section-heading"><span class="eyebrow">'+tx('SELECTED PROJECTS','AUSGEWÄHLTE PROJEKTE')+'</span><h2>'+tx('Every search has its own story.','Jede Suche hat ihre eigene Geschichte.')+'</h2></div>'+work_cards(['leiter-vermarktung','project-developer','creative-director'])+'<div class="section-footer">'+a('work.html',t(P('All projects','Alle Projekte')),'button outline')+'</div></section>'+cta()
    page('index.html',t(P('Recruitment & Active Sourcing | MuJobs','Personalberatung & Active Sourcing | MuJobs')),t(P('Recruitment for specialist and leadership roles in Germany and Switzerland.','Personalberatung für Fach- und Führungspositionen in Deutschland und der Schweiz.')),body)

exec(source[start:])
