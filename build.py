#!/usr/bin/env python3
"""Builds the Autonomous Systems Lab website from data/*.json.
Edit the JSON files, then run:  python3 build.py   (Python 3, no packages needed)."""
import json, html, urllib.parse, datetime, pathlib, hashlib

ROOT = pathlib.Path(__file__).parent
D = lambda n: json.loads((ROOT / 'data' / n).read_text())
tracks, people, news, partners, positions = D('tracks.json'), D('people.json'), D('news.json'), D('partners.json'), D('positions.json')
news.sort(key=lambda n: n['date'], reverse=True)
PI = people['pi'][0]
CONTACT = PI['email']
VER = hashlib.md5((ROOT/'assets/site.css').read_bytes()+(ROOT/'assets/site.js').read_bytes()).hexdigest()[:8]
e = html.escape
MON = 'January February March April May June July August September October November December'.split()

def when(d, short=False):
    p = d.split('-')
    if len(p) == 3: return f"{int(p[2])} {MON[int(p[1]) - 1]} {p[0]}"
    if len(p) == 2: return f"{MON[int(p[1]) - 1][:3] if short else MON[int(p[1]) - 1]} {p[0]}"
    return d

def link(p):
    if p.get('doi'): return 'https://doi.org/' + p['doi']
    if p.get('url'): return p['url']
    return 'https://scholar.google.com/scholar?q=' + urllib.parse.quote('"' + p['title'] + '"')

NAV = [('index.html', 'Home'), ('research.html', 'Research'), ('people.html', 'People'),
       ('publications.html', 'Publications'), ('news.html', 'News'), ('positions.html', 'Open positions'), ('contact.html', 'Contact')]
SYMBOL = (ROOT / 'assets/brand/asl-symbol-white.svg').read_text().replace('<svg ', '<svg class="mark" role="img" aria-label="ASL" ', 1)
CREDITS = 'Photographs © Autonomous Systems Lab. Partner logos belong to their owners.'

def page(path, title, desc, body, active, cta=True):
    depth = path.count('/')
    r = '../' * depth
    links = ''.join(f'<li><a href="{r}{h}"{" aria-current=\"page\"" if h == active else ""}>{n}</a></li>' for h, n in NAV)
    cta_band = f'''<section class="cta" aria-labelledby="cta-h"><div class="wrap">
  <div><h2 id="cta-h">Work with us</h2><p>Students, researchers and partners: write to ASL's principal investigator, {e(PI["name"])}.</p></div>
  <a class="btn" href="{r}contact.html">Get in touch</a></div></section>''' if cta else ''
    out = f'''<!doctype html>
<html lang="en" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="theme-color" content="#06525c">
<link rel="icon" href="{r}assets/brand/favicon.ico" sizes="any">
<link rel="icon" href="{r}assets/brand/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{r}assets/brand/apple-touch-icon.png">
<link rel="manifest" href="{r}assets/brand/site.webmanifest">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:opsz,wght@9..40,400;9..40,500;9..40,700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{r}assets/site.css?v={VER}">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="wrap">
  <a class="brand" href="{r}index.html" aria-label="Autonomous Systems Lab, home"><img src="{r}assets/brand/asl-horizontal.svg" alt="Autonomous Systems Lab" width="320" height="80"></a>
  <nav aria-label="Main"><ul class="nav nav-wide">{links}</ul>
    <details class="menu"><summary>Menu</summary><ul class="nav">{links}</ul></details></nav>
</div></header>
<main id="main">
{body.replace('{r}', r)}
</main>
{cta_band}
<footer class="foot"><div class="wrap">
  {SYMBOL if cta else ''}
  <div class="cols">
    <div><b>Lab</b>{''.join(f'<a href="{r}{h}">{n}</a>' for h, n in NAV[1:])}</div>
    <div><b>Research</b>{''.join(f'<a href="{r}research/{t["id"]}.html">{e(t["short"])}</a>' for t in tracks)}</div>
    <div><b>Contact</b><a href="mailto:{CONTACT}">{CONTACT}</a><a href="tel:{PI["phone"].replace(" ", "")}">{PI["phone"]}</a><span>{e(PI["name"])}, Principal Investigator</span></div>
    <div><b>Visit</b><span>College of Computing and AI<br>UAE University, Al Ain<br>Abu Dhabi, United Arab Emirates</span><a href="https://www.uaeu.ac.ae/en/">uaeu.ac.ae</a></div>
  </div>
  <p class="credits">{CREDITS.replace('href="', 'href="')}</p>
  <div class="last"><span>© {datetime.date.today().year} Autonomous Systems Lab, UAE University</span><a href="#main">Back to top</a></div>
</div></footer>
<script src="{r}assets/site.js?v={VER}"></script>
</body>
</html>'''
    f = ROOT / path
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(out)

def has_img(t): return (ROOT / 'assets/img' / t['image']).exists()
def thumb(t, cls='thumb', w=800):
    if not has_img(t): return ''
    return f'<div class="{cls}"><img src="{{r}}assets/img/{t["image"]}" alt="{e(t["alt"])}" loading="lazy" width="1586" height="992"></div>'
ROUTE = '''<svg class="route" viewBox="-14 15 416 235" aria-hidden="true"><path class="r-line" pathLength="1" d="M22 214 L68.09 42 L114.18 214 L193 214 A43 43 0 0 0 193 128 A43 43 0 0 1 193 42 L280 42 L280 214 L346 214"/><circle class="r-start" cx="22" cy="214" r="15.5"/><circle class="r-goal" cx="366" cy="214" r="22"/></svg>'''

def papers_html(ps, show_track=False):
    tname = {t['id']: t['short'] for t in tracks}
    out = []
    for p in ps:
        k = f'<span class="k">{e(tname[p["_t"]])}</span>' if show_track else ''
        out.append(f'<li data-r style="--i:{len(out)%6}"{" data-track=\"" + p["_t"] + "\"" if show_track else ""}><a href="{e(link(p))}">{k}<span class="t">{e(p["title"])}</span>'
                   f'<span class="v">{e(p["venue"])} · {e(", ".join(p["pis"]))}</span><span class="d">{when(p["date"], True)}</span></a></li>')
    return '<ul class="papers">' + ''.join(out) + '</ul>'

for t in tracks:
    for p in t['papers']: p['_t'] = t['id']
allp = sorted((p for t in tracks for p in t['papers']), key=lambda p: p['date'], reverse=True)
n_partners = len(partners['academic']) + len(partners['industry'])

def ndate(n):
    return n.get('when') or when(n['date'])
def news_grid(items, r='{r}'):
    lis = []
    for i, n in enumerate(items):
        if n['images']:
            src, alt = n['images'][0]
            media = f'<div class="ph{" logo" if n.get("logo") else ""}"><img src="{r}assets/img/{src}" alt="{e(alt)}" loading="lazy" width="1200" height="900"></div>'
        else:
            media = f'<div class="ph soon"><span>{"Coming up" if n.get("upcoming") else ""}</span><b>{e(ndate(n))}</b></div>'
        lis.append(f'<li data-r style="--i:{i}">{media}<h3>{e(n["title"])}</h3><time datetime="{n["date"]}">{e(ndate(n))}</time><p>{e(n["text"])}</p></li>')
    return '<ul class="news-grid two">' + ''.join(lis) + '</ul>'

def board(r='{r}'):
    a = ''.join(f'<li><img src="{r}assets/logos/{f}" alt="{e(n)}" width="300" height="200"></li>' for n, f in partners['academic'])
    i = ''.join(f'<li><img src="{r}assets/logos/{f}" alt="{e(n)}" width="300" height="200"></li>' for n, f in partners['industry'])
    return f'<p class="board-label">Universities</p><ul class="board">{a}</ul><p class="board-label">Industry and government</p><ul class="board">{i}</ul>'

# ---------- home
rows = ''.join(f'''<li class="row" data-r style="--i:{i}"><a href="{{r}}research/{t["id"]}.html">
  <div><span class="num">{i+1:02d}</span><h3>{e(t["short"])}</h3><span class="n">Explore recent papers</span></div><p>{e(t["summary"])}</p>{thumb(t)}</a></li>''' for i, t in enumerate(tracks))
home = f'''
<section class="hero"><div class="wrap">
  <div class="copy">
    <h1 data-r>Autonomous<br>Systems Lab</h1>
    <p class="lead" data-r style="--i:1">Advancing intelligent, safe and adaptive autonomous systems at the College of Computing and AI, UAE University.</p>
    <div class="actions" data-r style="--i:2"><a class="btn" href="{{r}}research.html">Explore our research</a><a class="btn ghost" href="{{r}}people.html">Meet the team</a></div>
  </div>
  <div class="art">{ROUTE}</div>
</div></section>

<section class="sec mission" aria-labelledby="m-h"><div class="wrap">
  <div><h2 id="m-h" class="sr-only">Mission</h2><p class="say" data-r>We build autonomous systems that see, decide and act reliably, from drones over farms to cameras on the reef.</p></div>
  <ul class="dots">
    <li data-r style="--i:1">Intelligent, reliable and human-aware systems</li>
    <li data-r style="--i:2">Perception, decision-making, control and coordination</li>
    <li data-r style="--i:3">Fundamental research carried into practical use</li>
    <li data-r style="--i:4">Talent developed with academia, government and industry</li>
  </ul>
</div></section>

<section class="sec" aria-labelledby="r-h" style="padding-top:0"><div class="wrap">
  <div class="sec-head"><h2 id="r-h" data-r>Research directions</h2><a class="more" href="{{r}}research.html">All directions</a></div>
  <ul class="rows">{rows}</ul>
</div></section>

<section class="sec" aria-labelledby="n-h" style="padding-top:0"><div class="wrap">
  <div class="sec-head"><h2 id="n-h" data-r>Latest news</h2><a class="more" href="{{r}}news.html">All news</a></div>
  {news_grid(news[:2])}
</div></section>

<section class="sec" aria-labelledby="p-h" style="padding-top:0"><div class="wrap">
  <div class="sec-head"><h2 id="p-h" data-r>Partners</h2><p>{n_partners} universities, agencies and companies we research and publish with.</p></div>
  {board()}
</div></section>'''
page('index.html', 'Autonomous Systems Lab · UAE University',
     'The Autonomous Systems Lab at the College of Computing and AI, UAE University, advances intelligent, safe and adaptive autonomous systems.', home, 'index.html')

# ---------- research overview
splits = ''.join(f'''<article class="split{'' if has_img(t) else ' solo'}">{f'<figure data-r>{thumb(t, "ph", 1600)}</figure>' if has_img(t) else ''}
  <div><span class="num" data-r>{tracks.index(t)+1:02d}</span><h2 data-r>{e(t["short"])}</h2><p class="full" data-r style="--i:1">{e(t["name"])}</p><p data-r style="--i:2">{e(t["summary"])}</p>
  <p class="meta">Led by {e(", ".join(sorted({x for p in t["papers"] for x in p["pis"]})))}</p>
  <a class="more" href="{{r}}research/{t["id"]}.html">Explore recent papers</a></div></article>''' for t in tracks)
research = f'''<section class="phead"><div class="wrap"><h1 data-r>Research</h1>
  <p class="lead" data-r style="--i:1">Five directions, from what an autonomous system sees to how it stays connected and how it reads the people around it.</p></div></section>
<section class="sec" style="padding-top:0"><div class="wrap"><div class="splits">{splits}</div></div></section>'''
page('research.html', 'Research · Autonomous Systems Lab', 'The five research directions of the Autonomous Systems Lab at UAE University.', research, 'research.html')

# ---------- one page per direction
for i, t in enumerate(tracks):
    prev, nxt = tracks[i - 1], tracks[(i + 1) % len(tracks)]
    ps = sorted(t['papers'], key=lambda p: p['date'], reverse=True)
    pis = sorted({x for p in ps for x in p['pis']})
    body = f'''<section class="phead"><div class="wrap"><div>
  <span class="num" data-r>Direction {i+1:02d}</span>
  <h1 data-r>{e(t["short"])}</h1></div>
  <p class="lead" data-r style="--i:1">{e(t["name"])}</p></div></section>
<section class="dir-hero"><div class="wrap{'' if has_img(t) else ' solo'}">
  {f'<figure data-r>{thumb(t, "ph", 1600)}</figure>' if has_img(t) else ''}
  <div><p class="lead" data-r style="--i:1">{e(t["summary"])}</p>
  <dl class="facts" data-r style="--i:2"><div><dt>Led by</dt><dd>{e(", ".join(pis))}</dd></div></dl></div>
</div></section>
<section class="sec" aria-labelledby="pp-h"><div class="wrap">
  <div class="sec-head"><h2 id="pp-h" data-r>Recent papers</h2><a class="more" href="{{r}}publications.html#{t["id"]}">Open in publications</a></div>
  {papers_html(ps)}
  <nav class="pager" aria-label="Other directions"><a href="{prev["id"]}.html"><span>Previous direction · {tracks.index(prev)+1:02d}</span><b>{e(prev["short"])}</b></a><a href="{nxt["id"]}.html"><span>Next direction · {tracks.index(nxt)+1:02d}</span><b>{e(nxt["short"])}</b></a></nav>
</div></section>'''
    page(f'research/{t["id"]}.html', f'{t["short"]} · Autonomous Systems Lab', t['summary'], body, 'research.html')

# ---------- people
ICON = {
 'email': '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M3 6.5h18v11H3z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="m3.5 7 8.5 6.5L20.5 7" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg>',
 'scholar': '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M12 3 1.5 9 12 15l10.5-6z" fill="currentColor"/><path d="M5.5 11.6v4.2c0 1.6 2.9 3.2 6.5 3.2s6.5-1.6 6.5-3.2v-4.2L12 15.3z" fill="currentColor"/></svg>',
 'phone': '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M6.6 3.5h3l1.5 4-2 1.3a11 11 0 0 0 6.1 6.1l1.3-2 4 1.5v3a2 2 0 0 1-2.2 2A16.5 16.5 0 0 1 4.6 5.7a2 2 0 0 1 2-2.2z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg>',
 'pin': '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M12 21s7-6.2 7-11.5a7 7 0 0 0-14 0C5 14.8 12 21 12 21z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><circle cx="12" cy="9.5" r="2.6" fill="currentColor"/></svg>',
 'box': '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M3.5 8 12 3.5 20.5 8v8L12 20.5 3.5 16z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="M3.5 8 12 12.5 20.5 8M12 12.5v8" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg>',
 'linkedin': '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><rect x="2.5" y="2.5" width="19" height="19" rx="3.5" fill="currentColor"/><rect x="6.2" y="10" width="2.6" height="7.8" fill="var(--icon-bg)"/><circle cx="7.5" cy="7" r="1.6" fill="var(--icon-bg)"/><path d="M10.8 10h2.5v1.2c.5-.8 1.4-1.4 2.7-1.4 2 0 3 1.2 3 3.6v4.4h-2.6v-4c0-1.2-.4-1.8-1.4-1.8s-1.6.7-1.6 1.9v3.9h-2.6z" fill="var(--icon-bg)"/></svg>'}
def links(p, mail=True):
    out = []
    if mail and p.get('email'): out.append(f'<a class="ic" href="mailto:{p["email"]}" aria-label="Email {e(p["name"])}" title="{p["email"]}">{ICON["email"]}</a>')
    if p.get('scholar'): out.append(f'<a class="ic" href="{p["scholar"]}" aria-label="{e(p["name"])} on Google Scholar" title="Google Scholar">{ICON["scholar"]}</a>')
    if p.get('linkedin'): out.append(f'<a class="ic" href="{p["linkedin"]}" aria-label="{e(p["name"])} on LinkedIn" title="LinkedIn">{ICON["linkedin"]}</a>')
    return f'<div class="icons">{"".join(out)}</div>' if out else ''
def card(p, i, r='{r}'):
    face = (f'<div class="face"><img src="{r}assets/team/{p["photo"]}" alt="{e(p["name"])}" width="400" height="400" loading="lazy"></div>'
            if p.get('photo') else '<div class="face empty" aria-hidden="true"></div>')
    return f'<li class="person" data-r style="--i:{i}">{face}<b>{e(p["name"]).replace("-", "\u2011")}</b><span>{e(p["role"])}</span>{links(p)}</li>'
pi_links = f'<a class="btn" href="mailto:{PI["email"]}">{PI["email"]}</a>' + (f'<a class="btn ghost" href="{PI["scholar"]}">Google Scholar</a>' if PI.get('scholar') else '')
def grp(i, n, ps, c=''):
    return f'<div><h2 id="g{i}" data-r>{n}</h2><ul class="people{c}">{"".join(card(p, j) for j, p in enumerate(ps))}</ul></div>'
gl = (f'<section class="group" aria-labelledby="g0"><div class="wrap">{grp(0, "Faculty investigators", people["faculty"], " big")}</div></section>'
      f'<section class="group" aria-labelledby="g1 g2"><div class="wrap pair">{grp(1, "Postdoctoral fellows", people["postdocs"])}{grp(2, "Master&#39;s students", people["masters"])}</div></section>'
      f'<section class="group" aria-labelledby="g3"><div class="wrap">{grp(3, "Research students", people["students"])}</div></section>')
ppl = f'''<section class="phead"><div class="wrap"><h1 data-r>People</h1>
  <p class="lead" data-r style="--i:1">Faculty, postdoctoral fellows and students of the College of Computing and AI, working with partners in six countries.</p></div></section>
<section class="group" aria-labelledby="g-pi"><div class="wrap"><h2 id="g-pi" data-r>Principal investigator</h2>
  <div class="pi" data-r><div class="pi-photo"><img src="{{r}}assets/team/{PI["photo"]}" alt="{e(PI["name"])}" width="600" height="600"></div>
  <div class="pi-text"><h3>{e(PI["name"])}</h3><p class="pi-role">{e(PI["role"])}</p><p class="pi-title">{e(PI["title"])}</p>
    <ul class="pi-contact"><li><a href="mailto:{PI["email"]}">{ICON["email"]}<span>{PI["email"]}</span></a></li><li><a href="tel:{PI["phone"].replace(" ", "")}">{ICON["phone"]}<span>{PI["phone"]}</span></a></li></ul>
    {links(PI, mail=False)}</div></div></div></section>
{gl}'''
page('people.html', 'People · Autonomous Systems Lab', 'Faculty, postdoctoral fellows and students of the Autonomous Systems Lab, UAE University.', ppl, 'people.html')

# ---------- publications
btns = '<button type="button" data-f="all" aria-pressed="true">All directions</button>' + ''.join(
    f'<button type="button" data-f="{t["id"]}" aria-pressed="false">{e(t["short"])}</button>' for t in tracks)
years = {}
for p in allp: years.setdefault(p['date'][:4], []).append(p)
yrs = ''.join(f'<section class="year" aria-labelledby="y{y}"><h2 id="y{y}" data-r>{y}</h2>{papers_html(ps, True)}</section>' for y, ps in years.items())
pubs = f'''<section class="phead"><div class="wrap"><h1 data-r>Publications</h1>
  <p class="lead" data-r style="--i:1">Papers by ASL's investigators since September 2025. Choose a direction to narrow the list.</p></div></section>
<section class="sec" style="padding-top:0"><div class="wrap">
  <div class="filters" role="group" aria-label="Filter by research direction">{btns}<p class="count sr-only" aria-live="polite">{len(allp)} papers</p></div>
  {yrs}
</div></section>'''
page('publications.html', 'Publications · Autonomous Systems Lab', 'Publications of the Autonomous Systems Lab, UAE University.', pubs, 'publications.html')

# ---------- news
def news_media(n):
    cls = 'ph' + (' logo' if n.get('logo') else '') + (' duo' if len(n['images']) > 1 else '')
    imgs = ''.join(f'<img src="{{r}}assets/img/{s}" alt="{e(a)}" loading="lazy" width="1200" height="900">' for s, a in n['images'])
    return f'<div class="{cls}">{imgs}</div>'
def stamp(n):
    y = n['date'][:4]
    rest = n.get('when', when(n['date'])).replace(' ' + y, '')
    return f'<div class="stamp"><b>{y}</b><span>{e(rest)}</span>{"<em>Coming up</em>" if n.get("upcoming") else ""}</div>'
nl = ''.join(f'''<li>{stamp(n)}<div class="entry"><div data-r>{news_media(n)}</div><div><h2 data-r>{e(n["title"])}</h2><p data-r style="--i:1">{e(n["text"])}</p></div></div></li>''' for n in news)
nws = f'''<section class="phead"><div class="wrap"><h1 data-r>News</h1>
  <p class="lead" data-r style="--i:1">Funding, exhibitions, patents and milestones from ASL.</p></div></section>
<section class="sec" style="padding-top:0"><div class="wrap"><ol class="timeline">{nl}</ol></div></section>'''
page('news.html', 'News · Autonomous Systems Lab', 'News from the Autonomous Systems Lab, UAE University.', nws, 'news.html')


# ---------- open positions
def plist(xs, c='dots'): return f'<ul class="{c}">' + ''.join(f'<li>{e(x)}</li>' for x in xs) + '</ul>' if xs else ''
idx = ''.join(f'''<li data-r style="--i:{i}"><a href="#{p["id"]}"><b>{e(p["title"])}</b><span>{e(p["type"])}</span><span>{e(p["place"])}</span></a></li>''' for i, p in enumerate(positions))
idx += f'''<li data-r style="--i:{len(positions)}"><a href="{{r}}contact.html"><b>Students and visiting researchers</b><span>Open call</span><span>Write to {e(PI["name"])}</span></a></li>'''
roles = ''.join(f'''<section class="role{" dark" if i % 2 else ""}" id="{p["id"]}" aria-labelledby="role-{p["id"]}"><div class="wrap">
  <div class="side"><h2 id="role-{p["id"]}" data-r>{e(p["title"])}</h2>
    <dl class="meta" data-r style="--i:1"><div><dt>Position</dt><dd>{e(p["type"])}</dd></div><div><dt>Where</dt><dd>{e(p["place"])}</dd></div><div><dt>Contact</dt><dd><a href="mailto:{CONTACT}">{e(PI["name"])}</a></dd></div></dl>
    <a class="btn" data-r style="--i:2" href="{e(p["apply"]["href"])}">{"Apply now" if p["apply"]["href"].startswith("http") else "Email your application"}</a></div>
  <div class="body">
    <p class="lead" data-r>{e(p["summary"])}</p>
    <h3 data-r>Research areas</h3>{plist(p["areas"], "dots two")}
    {f'<h3 data-r>Requirements</h3>{plist(p["requirements"])}' if p["requirements"] else ''}
    <h3 data-r>How to apply</h3><p data-r>{e(p["how"])} {f'<a href="mailto:{CONTACT}">{CONTACT}</a>' if not p["apply"]["href"].startswith("http") else ''}</p>
  </div>
</div></section>''' for i, p in enumerate(positions))
jobs = f'''<section class="phead"><div class="wrap"><h1 data-r>Open positions</h1>
  <p class="lead" data-r style="--i:1">Research roles at the College of Computing and AI, UAE University, in vision-language models, autonomous systems and AI.</p></div></section>
<section class="sec" style="padding-top:0" aria-label="All roles"><div class="wrap"><ul class="roles">{idx}</ul></div></section>
{roles}'''
page('positions.html', 'Open positions · Autonomous Systems Lab', 'PhD and postdoctoral positions at the Autonomous Systems Lab, UAE University.', jobs, 'positions.html')

# ---------- contact
opts = ''.join(f'<option>{e(t["name"])}</option>' for t in tracks)
ct = f'''<section class="phead"><div class="wrap"><h1 data-r>Contact</h1>
  <p class="lead" data-r style="--i:1">For research collaboration, student positions and visits, write to ASL's principal investigator.</p></div></section>
<section class="sec contact" style="padding-top:0"><div class="wrap">
  <div>
    <div class="card-pi" data-r><div class="face"><img src="{{r}}assets/team/{PI["photo"]}" alt="{e(PI["name"])}" width="600" height="600"></div>
      <div><b>{e(PI["name"])}</b><span>{e(PI["role"])}</span>{links(PI, mail=False)}</div></div>
    <ul class="ways">
      <li data-r><a href="mailto:{CONTACT}"><i>{ICON["email"]}</i><span>Email</span><b>{CONTACT}</b></a></li>
      <li data-r style="--i:1"><a href="tel:{PI["phone"].replace(" ", "")}"><i>{ICON["phone"]}</i><span>Phone</span><b>{PI["phone"]}</b></a></li>
      <li data-r style="--i:2"><a href="https://www.google.com/maps/search/?api=1&amp;query=UAE+University+Al+Ain"><i>{ICON["pin"]}</i><span>Visit</span><b>College of Computing and AI, UAE University, Al Ain</b></a></li>
      <li data-r style="--i:3"><div><i>{ICON["box"]}</i><span>Mail</span><b>P.O. Box 15551, Al Ain, United Arab Emirates</b></div></li>
    </ul>
  </div>
  <div class="coupon" data-r style="--i:1"><h2>Join ASL</h2><p class="sub">Tell us who you are and which direction interests you. The form opens an email to {e(PI["name"])}, ready to send.</p>
    <form id="join-form" data-to="{CONTACT}" novalidate>
      <label for="f-name">Name</label><input id="f-name" name="name" autocomplete="name" placeholder="Fatima Al Mansoori…" required>
      <label for="f-email">Email</label><input id="f-email" name="email" type="email" autocomplete="email" spellcheck="false" placeholder="name@uaeu.ac.ae…" required>
      <label for="f-track">Research direction</label><select id="f-track" name="track">{opts}<option>Not sure yet</option></select>
      <label for="f-msg">Message</label><textarea id="f-msg" name="message" placeholder="Your background and what you would like to work on…"></textarea>
      <p class="err" role="alert"></p><button class="btn" type="submit">Write to ASL</button>
    </form></div>
</div></section>'''
page('contact.html', 'Contact · Autonomous Systems Lab', 'Contact the Autonomous Systems Lab at UAE University.', ct, 'contact.html', cta=False)

print('built', 7 + len(tracks), 'pages ·', len(allp), 'papers')
