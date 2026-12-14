#!/usr/bin/env python3
"""
TSM website builder.

  python3 build.py            -> prepares media (only what is new) and writes the site in out/
  python3 build.py --no-media -> pages only, media untouched
  python3 build.py --remake-video -> re-encode every video (after changing VID_W / VID_CRF)
  python3 build.py --preview      -> build for the claude.ai preview link (no embedded Spotify player)

Sources:  articoli/*.md   (frontmatter YAML + markdown body)
          dati/*.json     (music, offclub, shop, tickets, about)
          media/<slug>/   (web-ready media of each article, committed to the repo)
          immagini/       (images of the fixed sections)
          assets/         (fonts, logo, css, js)
Output:   out/            (static site, built in the cloud by GitHub Actions; not committed)

The build needs no computer of the team: everything it reads is in this repository.
Original photos and videos are only needed to ADD media: when they are reachable
(env TSM_ORIGINALI, or the folder above this one) their web versions are (re)made in media/.
"""
import random, math
import os, sys, re, json, shutil, subprocess, html, datetime
import yaml, markdown
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))      # sito/
TSM  = os.environ.get('TSM_ORIGINALI') or os.path.dirname(ROOT)   # where the original photos/videos live, if reachable
OUT  = os.path.join(ROOT, 'out')
PROVA = os.environ.get('SITO_PUBBLICO') != '1'             # trial period: search engines are asked to stay out
LIB  = os.path.join(ROOT, 'media')
import hashlib
def _ver():
    h = hashlib.sha1()
    for f in ('site.css', 'site.js'): h.update(open(os.path.join(ROOT, 'assets', f), 'rb').read())
    return h.hexdigest()[:8]
VER = _ver()   # changes whenever css or js change: browsers never pair a new page with an old stylesheet                      # web-ready media of the articles, in the repo
ART  = os.path.join(ROOT, 'articoli')
NO_MEDIA = '--no-media' in sys.argv

IMG_MAX = 1400      # long side, px
VID_W   = 640       # width of web videos
VID_CRF = '31'      # h264 quality (higher = smaller); preview build must stay under ~55 MB total
REMAKE  = '--remake-video' in sys.argv
PREVIEW = '--preview' in sys.argv   # claude.ai preview blocks embedded players: link to Spotify instead of framing it
SITE_NAME = 'Techno State of Mind'
IG = 'https://www.instagram.com/techno.state.of.mind/'
SPOTIFY_PLAYLIST = '4u2btfwg3st2f2wZVAWOSU'

NAV = [
  ('News',    'news/index.html',    [('Latest','news/index.html'),('Ibiza','news/index.html#ibiza'),('Festivals','news/index.html#festivals'),('Releases','news/index.html#releases')]),
  ('Music',   'music/index.html',   [('Top tracks','music/index.html#top-tracks'),('TSM playlist','music/index.html#playlist'),('Interviews','music/index.html#interviews'),('Artists to discover','music/index.html#discover')]),
  ('Shop',    'shop/index.html',    [('Merchandising','shop/index.html')]),
  ('Tickets', 'tickets/index.html', [('Ibiza','tickets/index.html#ibiza'),('Worldwide','tickets/index.html#worldwide')]),
  ('OFFCLUB', 'offclub/index.html', [('The podcast','offclub/index.html'),('All episodes','offclub/index.html#episodes')]),
  ('About',   'about/index.html',   [('Who we are','about/index.html#who'),('Services','about/index.html#services'),('Contact','about/index.html#contact')]),
]
SOCIAL = [('Instagram','https://www.instagram.com/techno.state.of.mind/','ig'),('TikTok','https://www.tiktok.com/@techno.state.of.mind','tt'),('Spotify','https://open.spotify.com/playlist/4u2btfwg3st2f2wZVAWOSU','sp'),('YouTube','https://www.youtube.com/@Techno_State_Of_Mind','yt')]
ICONS = {
 'ig': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor" stroke="none"/></svg>',
 'tt': '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M13 3h3c.3 2.4 1.7 3.9 4 4.2v3c-1.5 0-2.9-.5-4-1.3V15a5.5 5.5 0 1 1-5.5-5.5c.3 0 .7 0 1 .1v3.1a2.5 2.5 0 1 0 1.5 2.3V3z"/></svg>',
 'sp': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="12" r="9"/><path d="M7.5 9.5c3.2-.9 6.3-.6 9 .8M8 12.5c2.6-.7 5-.5 7.2.6M8.6 15.3c1.9-.5 3.7-.4 5.4.4" stroke-linecap="round"/></svg>',
 'yt': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="2.5" y="6" width="19" height="12" rx="4"/><path d="M10 9.5v5l4.5-2.5z" fill="currentColor" stroke="none"/></svg>'}
def social_bar(section='News'):
    links = ''.join(f'<a href="{u}" target="_blank" rel="noopener" aria-label="{n}" title="{n}">{ICONS[k]}</a>' for n,u,k in SOCIAL)
    return f'<div class="social-bar"><div class="wrap"><button class="sb-section" aria-expanded="false">{esc(section)} <span class="caret">▾</span></button><div class="sb-links">{links}</div></div></div>'

# ------------------------------------------------------------------ helpers
def esc(s): return html.escape(str(s), quote=True)

def read_article(path):
    txt = open(path, encoding='utf-8').read()
    m = re.match(r'^---\n(.*?)\n---\n(.*)$', txt, re.S)
    if not m: raise SystemExit(f'frontmatter mancante: {path}')
    meta = yaml.safe_load(m.group(1)) or {}
    body = m.group(2).strip()
    meta['slug'] = os.path.splitext(os.path.basename(path))[0]
    meta['body_html'] = markdown.markdown(body)
    meta['date'] = str(meta.get('date'))
    meta.setdefault('media', []); meta.setdefault('tags', [])
    meta['excerpt'] = re.sub(r'<[^>]+>', '', meta['body_html']).split('\n')[0][:220]
    return meta

def nice_date(iso):
    d = datetime.date.fromisoformat(iso)
    return d.strftime('%-d %B %Y')

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: raise SystemExit(f'errore: {" ".join(cmd)}\n{r.stderr[-800:]}')

def newer(src, dst):
    return os.path.exists(dst) and os.path.getmtime(dst) >= os.path.getmtime(src)

def prep_media(a):
    """Web versions of every media item live in media/<slug>/NN.jpg|mp4 (+ poster), inside the repo.
    If the original is reachable and newer, the web version is (re)made; otherwise the one in the repo is used."""
    d = os.path.join(LIB, a['slug']); os.makedirs(d, exist_ok=True)
    def need(dst, src):
        if not os.path.exists(dst): raise SystemExit(f'media mancante: {os.path.relpath(dst, ROOT)} non e\' nel repo e l\'originale {src} non e\' raggiungibile ({a["slug"]})')
    items = []
    for i, m in enumerate(a['media'], 1):
        src = os.path.join(TSM, m['src']); have = os.path.exists(src)
        if m['type'] == 'image':
            dst = os.path.join(d, f'{i:02d}.jpg')
            if have and not NO_MEDIA and not newer(src, dst):
                im = Image.open(src).convert('RGB'); im.thumbnail((IMG_MAX, IMG_MAX))
                im.save(dst, 'JPEG', quality=82, optimize=True, progressive=True)
            need(dst, src)
            items.append({'type':'image','web':f'media/{a["slug"]}/{i:02d}.jpg','caption':m.get('caption','')})
        else:
            dst = os.path.join(d, f'{i:02d}.mp4'); poster = os.path.join(d, f'{i:02d}.jpg')
            if have and not NO_MEDIA and (REMAKE or not newer(src, dst)):
                run(['ffmpeg','-y','-loglevel','error','-i',src,'-vf',f'scale={VID_W}:-2','-c:v','libx264','-crf',VID_CRF,'-preset','medium','-r','30',
                     '-pix_fmt','yuv420p','-c:a','aac','-b:a','96k','-movflags','+faststart',dst])
                run(['ffmpeg','-y','-loglevel','error','-ss','0.5','-i',dst,'-frames:v','1','-q:v','4',poster])
            need(dst, src); need(poster, src)
            items.append({'type':'video','web':f'media/{a["slug"]}/{i:02d}.mp4','poster':f'media/{a["slug"]}/{i:02d}.jpg','caption':m.get('caption','')})
    a['web_media'] = items
    cov = next((x for x in items if x['type']=='image'), None) or items[0]
    a['cover'] = cov['web'] if cov['type']=='image' else cov['poster']
    # optional landscape image for the home hero (4:3): `hero_src: foto/xxx.jpg` in the frontmatter
    a['hero_img'] = a['cover']
    if a.get('hero_src'):
        src = os.path.join(TSM, a['hero_src']); dst = os.path.join(d, 'hero.jpg')
        if os.path.exists(src) and not NO_MEDIA and not newer(src, dst):
            im = Image.open(src).convert('RGB'); im.thumbnail((1600, 1600)); im.save(dst, 'JPEG', quality=84, optimize=True, progressive=True)
        need(dst, src)
        a['hero_img'] = f'media/{a["slug"]}/hero.jpg'

# ------------------------------------------------------------------ html pieces
def head(title, depth, desc='', og=None):
    p = '../'*depth
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
{'<meta name="robots" content="noindex, nofollow">' if PROVA else ''}
{f'<meta property="og:image" content="{esc(p+og)}">' if og else ''}
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
<link rel="icon" href="{p}assets/monogram-white.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap">
<link rel="stylesheet" href="{p}assets/site.css?v={VER}">
</head><body>'''

def header(depth, section='News'):
    p = '../'*depth
    items = ''
    for label, href, subs in NAV:
        sub = ''.join(f'<a href="{p}{h}">{esc(l)}</a>' for l,h in subs)
        items += f'<li class="nav-item"><a class="nav-top" href="{p}{href}">{esc(label)}</a><div class="dropdown">{sub}</div></li>'
    return f'''<header class="site-header"><div class="wrap">
<a class="brand" href="{p}index.html"><img src="{p}assets/wordmark-white.png" alt="{SITE_NAME}"></a>
<button class="burger" aria-label="Menu" aria-expanded="false"><span></span><span></span><span></span></button>
<nav class="site-nav"><ul>{items}</ul></nav>
</div>{social_bar(section)}</header>'''

def footer(depth):
    p = '../'*depth
    year = datetime.date.today().year
    return f'''<footer class="site-footer"><div class="wrap">
<img class="foot-logo" src="{p}assets/monogram-white.png" alt="TSM">
<p class="foot-claim">We talk with the scene, not about it.</p>
<p class="foot-links"><a href="{IG}" target="_blank" rel="noopener">Instagram</a> · <a href="https://open.spotify.com/playlist/{SPOTIFY_PLAYLIST}" target="_blank" rel="noopener">Spotify</a> · <a href="{p}about/index.html#contact">Contact</a></p>
<p class="foot-copy">© {year} {SITE_NAME}.{' Preview build, not public.' if PROVA else ''}</p>
</div></footer>
<script src="{p}assets/site.js?v={VER}"></script></body></html>'''

def card(a, depth, big=False):
    p = '../'*depth
    return f'''<a class="card{' card-big' if big else ''}" href="{p}news/{a['slug']}.html" data-tags="{esc('|'.join(a['tags']))}">
<div class="card-img"><img src="{p}{a['hero_img']}" alt="" loading="lazy" style="object-position:{a.get('focus','50% 30%')}"></div>
<div class="card-body"><span class="kicker">News · {nice_date(a['date'])}</span><h3>{esc(a['title'])}</h3>{f'<p>{esc(a["dek"])}</p>' if big and a.get('dek') else ''}</div></a>'''

def spotify_embed():
    if PREVIEW:
        return f'<a class="spotify-card" href="https://open.spotify.com/playlist/{SPOTIFY_PLAYLIST}" target="_blank" rel="noopener"><img src="{{P}}assets/monogram-white.png" alt=""><span class="sc-title">TSM playlist</span><span class="sc-sub">Our playlist on Spotify.</span><span class="btn">Listen on Spotify</span></a>'
    return f'<iframe class="spotify" src="https://open.spotify.com/embed/playlist/{SPOTIFY_PLAYLIST}?theme=0" width="100%" height="452" frameborder="0" allow="autoplay; clipboard-write; encrypted-media; fullscreen; picture-in-picture" loading="lazy"></iframe><a class="btn" href="https://open.spotify.com/playlist/{SPOTIFY_PLAYLIST}" target="_blank" rel="noopener">Open on Spotify</a>'

def spotify_box():
    m = dati('music'); rows = ''
    for t in (m or {}).get('playlist_preview', [])[:6]:
        c = web_image(t['cover'], f'media/covers/{t["spotify"]}.jpg', 300)
        rows += f'<a class="pl-row" href="https://open.spotify.com/track/{t["spotify"]}" target="_blank" rel="noopener"><img src="{c}" alt=""><span><b>{esc(t["title"])}</b><small>{esc(t["artist"])}</small></span></a>'
    inner = f'<div class="pl-list">{rows}</div><a class="btn" href="https://open.spotify.com/playlist/{SPOTIFY_PLAYLIST}" target="_blank" rel="noopener">Listen on Spotify</a>' if rows else spotify_embed().replace('{P}', '')
    return f'<aside class="side"><div class="side-block"><h4 class="side-title">TSM playlist</h4><p class="pl-sub">The tracks we are playing, updated every month.</p>{inner}</div></aside>'

# ------------------------------------------------------------------ OFFCLUB / Before the Drop pieces
PLAY = '<span class="play" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M8 5v14l11-7z" fill="currentColor"/></svg></span>'

def oc_thumb(e, size=1280):
    """Episode thumbnail: the file in immagini/offclub/ when it is there (tools/fetch_media.py downloads the
    missing ones during the cloud build), otherwise the YouTube one, linked directly. Returns (url, is_local)."""
    rel = e.get('thumb') or f'immagini/offclub/tsm-offclub-{e["n"]:03d}.jpg'
    if os.path.exists(os.path.join(ROOT, rel)):
        return web_image(rel, f'media/offclub/{e["n"]:03d}.jpg', size), True
    return f'https://i.ytimg.com/vi/{e["yt"]}/hqdefault.jpg', False

def yt_player(e, p, cls='', badge='', size=1280, text=''):
    """A thumbnail that becomes the YouTube player when clicked (site.js); without JS it is a link to YouTube."""
    t, local = oc_thumb(e, size)
    src = (p + t) if local else t
    b = f'<span class="play-badge">{esc(badge)}</span>' if badge else ''
    return f'<a class="yt {cls}" data-yt="{e["yt"]}" href="https://www.youtube.com/watch?v={e["yt"]}" target="_blank" rel="noopener" aria-label="Play OFFCLUB #{e["n"]:03d} {esc(e["guest"])}"><img src="{src}" alt="" loading="lazy">{b}{PLAY}{text}</a>'

def interview_cards(p, limit=None):
    """Before the Drop / After the Drop: one card per interview, with the cover of the Instagram post;
    the post opens in a window over the page (site.js)."""
    b = dati('interviews')
    if not b: return ''
    out = ''
    for i in sorted(b['interviews'], key=lambda x: x['date'], reverse=True)[:limit]:
        rel = f'immagini/btd/{i["ig"]}.jpg'
        img = ''
        if os.path.exists(os.path.join(ROOT, rel)):
            img = f'<img src="{p}{web_image(rel, "media/btd/" + i["ig"] + ".jpg", 900)}" alt="" loading="lazy">'
        w = f' With {esc(i["with"])}.' if i.get('with') else ''
        cls = 'btd' if img else 'btd btd-noimg'
        # the cover already carries the artist's name: with the cover the text goes under the card, not over it
        over = '' if img else f'<span class="btd-text"><span class="kicker">{esc(i["series"])}</span><b>{esc(i["artist"])}</b></span>'
        out += (f'<div class="btd-item"><a class="{cls}" data-ig="{i["ig"]}" href="https://www.instagram.com/p/{i["ig"]}/" target="_blank" rel="noopener" aria-label="{esc(i["series"])}: {esc(i["artist"])}">'
                f'{img}{PLAY}{over}</a><p class="btd-cap"><span class="kicker">{esc(i["series"])} · {nice_date(i["date"])}</span><b>{esc(i["artist"])}</b>{esc(i.get("note",""))}{w}</p></div>')
    return out

def intro_overlay():
    """Opening screen of the home page. Silence first, then "press play": the sound starts and the screen opens.
    Default look (rings): the TSM monogram inside its white outline, a ring of dots around it and a few circles;
    on play the dots become a circular sound wave, the circles ripple outwards, four soft kicks play.
    Second look, kept for comparison (address ending in ?intro=line): a flat line that becomes a waveform.
    Shown once per browser session; with reduced motion it opens straight away."""
    rnd = random.Random(126)
    # --- rings
    n = 96; rb = ''
    prev = .6
    for k in range(n):
        prev = max(.22, min(1, prev + (rnd.random() - .5) * .55))
        h = 1.0 if k % 12 == 0 else prev
        rb += f'<i style="--a:{k * 360 / n:.2f}deg"><b style="--h:{h:.2f};--k:{min(k, n - k)};--t:{.3 + .34 * rnd.random():.2f}s"></b></i>'
    circles = ''.join(f'<span class="sig-ring" style="--r:{r};--o:{o};--i:{i}"></span>' for i, (r, o) in enumerate([(31, .5), (36, .34), (42, .22), (49, .12)]))
    rings = ('<div class="ir"><div class="sig">'
             f'{circles}<span class="sig-ping"></span><span class="sig-ping"></span><span class="sig-ping"></span>'
             f'<div class="sig-bars" aria-hidden="true">{rb}</div>'
             '<span class="sig-logo"><img src="assets/monogram-white.png" alt=""></span></div>'
             f'<img class="ir-word" src="assets/wordmark-white.png" alt="{SITE_NAME}">'
             '<button class="intro-enter" type="button"><svg viewBox="0 0 24 24" aria-hidden="true"><path class="i-play" d="M8 5v14l11-7z"/><path class="i-pause" d="M7 5.5h3.6v13H7zM13.4 5.5H17v13h-3.6z"/></svg><span>Press play</span></button></div>')
    # --- line
    m = 161; half = m // 2; bars = ''
    for k in range(m):
        d = abs(k - half)
        fall = 1 - .88 * (d / half) ** 1.5
        h = max(.05, fall * (.28 + .72 * rnd.random()))
        if d % 8 == 4: h = max(h, fall * .95)
        bars += f'<i style="--h:{h:.3f};--d:{d};--t:{.32 + .36 * rnd.random():.2f}s"></i>'
    line = (f'<div class="il"><div class="intro-brand"><img class="intro-mono" src="assets/monogram-white.png" alt=""><img class="intro-word" src="assets/wordmark-white.png" alt=""></div>'
            f'<div class="intro-line" aria-hidden="true">{bars}</div>'
            '<button class="intro-play" type="button" aria-label="Press play to enter"><svg viewBox="0 0 24 24" aria-hidden="true"><path class="i-play" d="M8.5 5.5v13l10.5-6.5z"/><path class="i-pause" d="M7 5.5h3.6v13H7zM13.4 5.5H17v13h-3.6z"/></svg></button>'
            '<span class="intro-hint">Press play</span></div>')
    seen = ("var i=document.getElementById('intro'),q=location.search;"
            "try{if(sessionStorage.getItem('tsm-intro')&&!/[?&]intro\\b/.test(q))i.remove();else document.documentElement.classList.add('intro-on')}catch(e){document.documentElement.classList.add('intro-on')}"
            "if(/[?&]intro=line\\b/.test(q)){i.classList.remove('v-rings');i.classList.add('v-line')}")
    return f'<div id="intro" class="intro v-rings" role="dialog" aria-label="{SITE_NAME}"><script>{seen}</script>{rings}{line}</div>'

# ------------------------------------------------------------------ pages
def page_home(arts):
    o = dati('offclub'); eps = sorted(o['episodes'], key=lambda e: e['n'], reverse=True) if o else []
    news = arts[:5]
    oc = ''
    og = news[0]['cover'] if news else None
    if eps:
        e0 = eps[0]; t0, local = oc_thumb(e0, 1600)
        if local: og = t0
        # the latest episode, big: it opens the OFFCLUB page, where the episode is watched (nothing plays on the home)
        oc = (f'<a class="home-oc" href="offclub/index.html#ep{e0["n"]}" aria-label="OFFCLUB #{e0["n"]:03d} {esc(e0["guest"])}: watch the episode">'
              f'<img src="{t0}" alt="">'
              f'<span class="hero-text"><span class="kicker">OFFCLUB #{e0["n"]:03d} · New episode<span class="k-date"> · {nice_date(e0["date"])}</span></span>'
              f'<span class="h1">{esc(e0["guest"])}</span><span class="q">“{esc(e0["quote"])}”</span>'
              f'<span class="cta">Watch the episode <i>→</i></span></span></a>')
    grid = ''.join(card(a, 0) for a in news) + '<a class="card card-more" href="news/index.html"><span>All news</span><i>→</i></a>'
    body = (f'<main class="wrap"><div class="cols"><section class="main">{oc}'
            f'<h2 class="sec-title">Latest news <a class="sec-more" href="news/index.html">All news</a></h2><div class="grid grid-home">{grid}</div></section>'
            f'{spotify_box()}</div></main>')
    return head(SITE_NAME, 0, 'Electronic music, club culture and the people behind it. News, interviews, music and the OFFCLUB podcast.', og) + intro_overlay() + header(0) + body + footer(0)

def page_news(arts):
    grid = ''.join(card(a, 1) for a in arts)
    return head('News — ' + SITE_NAME, 1, 'All the news from Techno State of Mind.') + header(1) + f'''
<main class="wrap"><h1 class="page-title">News</h1>
<div class="filters"><button data-f="" class="on">All</button><button data-f="ibiza">Ibiza</button><button data-f="festivals">Festivals</button><button data-f="releases">Releases</button></div>
<div class="grid grid-3" id="newsgrid">{grid}</div></main>''' + footer(1)

def details_box(a):
    d = a.get('details')
    if not d: return ''
    rows = ''.join(f'<div class="dt"><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>' for k,v in d.items())
    return f'<aside class="details"><h4>The details</h4><dl>{rows}</dl></aside>'

def carousel(a):
    slides = ''
    for i, m in enumerate(a['web_media']):
        if m['type']=='image':
            slides += f'<figure class="slide"><img src="../{m["web"]}" alt="" loading="{"eager" if i==0 else "lazy"}"><figcaption>{esc(m["caption"])}</figcaption></figure>'
        else:
            slides += f'<figure class="slide"><video src="../{m["web"]}" poster="../{m["poster"]}" controls playsinline preload="metadata"></video><figcaption>{esc(m["caption"])}</figcaption></figure>'
    n = len(a['web_media'])
    nav = f'<button class="c-prev" aria-label="Previous">‹</button><button class="c-next" aria-label="Next">›</button><span class="c-count">1/{n}</span>' if n>1 else ''
    return f'<div class="carousel"><div class="track">{slides}</div>{nav}</div>'

def page_article(a, arts):
    more = [x for x in arts if x is not a][:3]
    tags = ''.join(f'<span>{esc(t)}</span>' for t in a['tags'])
    ig = f'<p class="ig-link"><a href="{esc(a["instagram"])}" target="_blank" rel="noopener">Read this story on Instagram →</a></p>' if a.get('instagram') else ''
    return head(a['title'] + ' — ' + SITE_NAME, 1, a.get('dek',''), a['cover']) + header(1) + f'''
<main class="wrap article">
<p class="crumbs"><a href="../index.html">Home</a> / <a href="index.html">News</a></p>
<h1>{esc(a['title'])}</h1>
{f'<p class="dek">{esc(a["dek"])}</p>' if a.get('dek') else ''}
<p class="byline">TSM Editorial · {nice_date(a['date'])} · News</p>
{carousel(a)}
<div class="body">{a['body_html']}</div>
{details_box(a)}
<div class="tags">{tags}</div>
{f'<p class="credits">{esc(a["credits"])}</p>' if a.get('credits') else ''}
{ig}
<section class="more"><h2 class="sec-title">More news</h2><div class="grid grid-3">{''.join(card(x,1) for x in more)}</div></section>
</main>''' + footer(1)

def page_simple(title, blocks, depth=1, desc=''):
    body = ''.join(f'<section id="{i}" class="block">{f"<h2>{esc(h)}</h2>" if h else ""}{c}</section>' for i,h,c in blocks)
    return head(title + ' — ' + SITE_NAME, depth, desc) + header(depth, title) + f'<main class="wrap"><h1 class="page-title">{esc(title)}</h1>{body}</main>' + footer(depth)

SOON = '<p class="soon">Coming soon. This section is being built.</p>'
DATI = os.path.join(ROOT, 'dati')
def dati(name):
    p = os.path.join(DATI, name + '.json')
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else None

def web_image(rel, dst_rel, maxpx=1400):
    """copy an image from sito/<rel> to out/<dst_rel>, resized"""
    src = os.path.join(ROOT, rel); dst = os.path.join(OUT, dst_rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if not os.path.exists(src): raise SystemExit(f'immagine mancante: {src}')
    if not NO_MEDIA and not newer(src, dst):
        im = Image.open(src).convert('RGB'); im.thumbnail((maxpx, maxpx)); im.save(dst, 'JPEG', quality=84, optimize=True, progressive=True)
    return dst_rel

# Spotify link: a green round play button (drop the official icon in assets/spotify.svg to use it instead)
def sp_icon(track_id, p, label='Open on Spotify'):
    icon = f'<img src="{p}assets/spotify.svg" alt="">' if os.path.exists(os.path.join(ROOT,'assets','spotify.svg')) else '<span class="sp-play"></span>'
    return f'<a class="sp" href="https://open.spotify.com/track/{track_id}" target="_blank" rel="noopener" aria-label="{esc(label)}" title="{esc(label)}">{icon}</a>'

def track_list(tracks, p, cls='tracks'):
    rows = ''
    for i, t in enumerate(tracks, 1):
        label = f'<small>{esc(t["label"])}</small>' if t.get('label') else ''
        rows += f'<li class="tr"><span class="tr-n">{i:02d}</span><span class="tr-main"><b>{esc(t["artist"])}</b> — {esc(t["title"])}{label}</span>{sp_icon(t["spotify"], p) if t.get("spotify") else ""}</li>'
    return f'<ol class="{cls}">{rows}</ol>'

def month_card(sel, p, big=False):
    img = web_image(sel['image'], f'media/music/{sel["slug"]}.jpg')
    names = ', '.join(t['artist'].split(',')[0] for t in sel['tracks'])
    return f'<a class="card" href="{p}music/{sel["slug"]}.html"><div class="card-img"><img src="{p}{img}" alt="" loading="lazy"></div><div class="card-body"><span class="kicker">Top tracks · {esc(sel["month"])} {sel["year"]}</span><h3 class="up">{esc(sel["month"])} selection</h3><p>{esc(names)}</p></div></a>'

def page_music():
    m = dati('music')
    if not m: return page_simple('Music', [('top-tracks','Top tracks of the month', SOON)])
    p = '../'
    latest, rest = m['selections'][0], m['selections'][1:]
    img = web_image(latest['image'], f'media/music/{latest["slug"]}.jpg')
    feat = f'''<div class="feat"><a class="feat-img" href="{latest["slug"]}.html"><img src="{p}{img}" alt=""><div class="feat-text"><span class="kicker">Top tracks · {esc(latest["month"])} {latest["year"]}</span><h2 class="up">{esc(latest["month"])} selection</h2></div></a>
<div class="feat-side"><h4 class="side-title">The five tracks</h4>{track_list(latest["tracks"], p)}<a class="tiny" href="{latest["slug"]}.html">Open the month</a></div></div>'''
    grid = '<div class="grid grid-3">' + ''.join(month_card(s, p) for s in rest) + '</div>'
    top = feat + '<h3 class="sec-title" style="margin-top:36px">Previous months</h3>' + grid
    # artists to discover
    disc = ''
    posts = sorted(m.get('discover', []), key=lambda d: d['date'], reverse=True)
    if posts:
        d0 = posts[0]
        img0 = web_image(d0['image'], f'media/music/{d0["slug"]}.jpg', 900)
        arts = ''.join(artist_block(a, p, compact=True) for a in d0['artists'])
        disc += f'''<div class="feat"><a class="feat-img sq" href="{d0["slug"]}.html"><img src="{p}{img0}" alt=""><div class="feat-text"><span class="kicker">{nice_date(d0["date"])}</span><h2>{esc(d0["title"])}</h2></div></a><div class="feat-side"><p class="tr-note">{esc(d0["intro"])}</p><div class="artists">{arts}</div><a class="tiny" href="{d0["slug"]}.html">Open the feature</a></div></div>'''
        if posts[1:]:
            cards = ''
            for d in posts[1:]:
                im = web_image(d['image'], f'media/music/{d["slug"]}.jpg', 900)
                cards += f'<a class="card" href="{d["slug"]}.html"><div class="card-img"><img src="{p}{im}" alt="" loading="lazy"></div><div class="card-body"><span class="kicker">{nice_date(d["date"])}</span><h3>{esc(d["title"])}</h3><p>{esc(", ".join(a["name"] for a in d["artists"]))}</p></div></a>'
            disc += '<h3 class="sec-title" style="margin-top:36px">Previous features</h3><div class="grid grid-3">' + cards + '</div>'
    b = dati('interviews'); blocks = [('top-tracks','Top tracks of the month', top)]
    if b: blocks.append(('interviews', b['title'], f'<p class="lead btd-lead">{esc(b["intro"])}</p><p class="kicker btd-partner">Before the Drop · After the Drop · {esc(b["partner"])}</p><div class="btd-grid">{interview_cards(p)}</div>'))
    blocks += [('discover','Artists to discover', disc or SOON), ('playlist','TSM playlist', spotify_embed().replace('{P}','../'))]
    return page_simple('Music', blocks, desc='Top tracks of the month, interviews, artists to discover and the TSM playlist, chosen by Techno State of Mind.')

def artist_block(a, p, compact=False):
    im = web_image(a['image'], f'media/artisti/{a["ig"]}.jpg', 640)
    tracks = ''.join(f'<li><span>{esc(t["title"])}<small>{esc(t["artist"])}</small></span>{sp_icon(t["spotify"], p)}</li>' for t in a['tracks'])
    return f'''<div class="artist{" compact" if compact else ""}"><img class="avatar" src="{p}{im}" alt="">
<div class="artist-main"><h4>{esc(a["name"])}</h4><a class="tiny" href="https://www.instagram.com/{a["ig"]}/" target="_blank" rel="noopener">@{a["ig"]}</a><ul class="mini-tracks">{tracks}</ul></div></div>'''

def page_month(sel, m):
    p = '../'
    img = web_image(sel['image'], f'media/music/{sel["slug"]}.jpg')
    others = [s for s in m['selections'] if s is not sel][:3]
    note = f'<p class="dek">{esc(sel["note"])}</p>' if sel.get('note') else ''
    body = f'''<main class="wrap article wide">
<p class="crumbs"><a href="../index.html">Home</a> / <a href="index.html">Music</a></p>
<h1>{esc(sel["month"])} {sel["year"]}: the five tracks of the month</h1>{note}
<p class="byline">Top tracks · TSM selection · <a href="{esc(sel["instagram"])}" target="_blank" rel="noopener">See the post</a></p>
<div class="feat"><div class="feat-img"><img src="{p}{img}" alt=""></div><div class="feat-side"><h4 class="side-title">The five tracks</h4>{track_list(sel["tracks"], p)}<p class="tr-note" style="margin-top:14px">Vote for your favourite inside the Members group: the most voted track of each month goes into our end-of-year selection.</p></div></div>
<section class="more"><h2 class="sec-title">Other months</h2><div class="grid grid-3">{''.join(month_card(s, p) for s in others)}</div></section></main>'''
    return head(f'{sel["month"]} {sel["year"]} selection — {SITE_NAME}', 1, f'The five tracks of {sel["month"]} {sel["year"]} chosen by Techno State of Mind.', img) + header(1, 'Music') + body + footer(1)

def page_artists_post(d, m):
    p = '../'
    img = web_image(d['image'], f'media/music/{d["slug"]}.jpg', 900)
    arts = ''.join(artist_block(a, p) for a in d['artists'])
    body = f'''<main class="wrap article wide">
<p class="crumbs"><a href="../index.html">Home</a> / <a href="index.html">Music</a></p>
<h1>{esc(d["title"])}</h1><p class="dek">{esc(d["intro"])}</p>
<p class="byline">Artists to discover · {nice_date(d["date"])} · <a href="{esc(d["instagram"])}" target="_blank" rel="noopener">See the post</a></p>
<div class="artists big">{arts}</div></main>'''
    return head(d['title'] + ' — ' + SITE_NAME, 1, d['intro'], img) + header(1, 'Music') + body + footer(1)

def page_offclub():
    o = dati('offclub')
    if not o: return page_simple('OFFCLUB', [('podcast','The podcast', SOON)])
    p = '../'
    logo = f'<img class="oc-logo" src="{p}{o["logo"]}" alt="OFFCLUB">' if o.get('logo') else '<h1 class="page-title">OFFCLUB</h1>'
    eps = sorted(o['episodes'], key=lambda e: e['n'], reverse=True)
    def btns(e):
        b = f'<a class="btn btn-s" href="https://www.youtube.com/watch?v={e["yt"]}" target="_blank" rel="noopener">Watch on YouTube</a>'
        return b
    e0 = eps[0]; t0, local0 = oc_thumb(e0)
    feat = (f'<div class="feat oc-feat" id="ep{e0["n"]}">' + yt_player(e0, p, 'feat-img wide16', 'Latest episode') +
            f'<div class="feat-side"><span class="ep-n">#{e0["n"]:03d}</span><h2 class="ep-title">{esc(e0["guest"])}</h2><p class="ep-q">“{esc(e0["quote"])}”</p>'
            f'<p class="ep-meta">{nice_date(e0["date"])} · {esc(e0["duration"])}</p><p class="ep-txt">{esc(e0["text"])}</p><div class="ep-btns">{btns(e0)}</div></div></div>')
    cards = ''
    for e in eps[1:]:
        cards += (f'<article class="ep" id="ep{e["n"]}">' + yt_player(e, p, 'ep-img', size=900) +
                  f'<div class="ep-body"><span class="ep-n">#{e["n"]:03d}</span><h3>{esc(e["guest"])}</h3><p class="ep-q">“{esc(e["quote"])}”</p>'
                  f'<p class="ep-meta">{nice_date(e["date"])} · {esc(e["duration"])}</p><div class="ep-btns">{btns(e)}</div></div></article>')
    intro = f'<div class="oc-head">{logo}<p class="lead">{esc(o["intro"])}</p><div class="ep-btns"><a class="btn" href="{o["youtube"]}" target="_blank" rel="noopener">YouTube channel</a><a class="btn" href="{o["spotify"]}" target="_blank" rel="noopener">Show on Spotify</a></div></div>'
    body = f'<main class="wrap">{intro}{feat}<h2 class="sec-title" id="episodes" style="margin-top:40px">All episodes</h2><div class="eps">{cards}</div></main>'
    return head('OFFCLUB — ' + SITE_NAME, 1, 'OFFCLUB, the interview series by Techno State of Mind with Ibiza Sonica, recorded in Ibiza.', t0 if local0 else None) + header(1, 'OFFCLUB') + body + footer(1)

def event_rows(evs):
    rows = ''
    for e in sorted(evs, key=lambda x: x['date']):
        d = datetime.date.fromisoformat(e['date'])
        rows += (f'<li class="ev"><div class="ev-date"><b>{d.day}</b><span>{d.strftime("%b")}</span></div>'
                 f'<div class="ev-main"><h3>{esc(e["title"])}</h3><p class="ev-club">{esc(e["club"])}</p><p class="ev-line">{esc(e["lineup"])}</p></div>'
                 f'<a class="btn btn-s" href="{esc(e["url"])}" target="_blank" rel="noopener">{esc(e.get("cta","Tickets"))}</a></li>')
    return '<ul class="events">' + rows + '</ul>'

def page_tickets():
    t = dati('tickets')
    if not t: return page_simple('Tickets', [('ibiza','Ibiza', SOON), ('worldwide','Worldwide', SOON)])
    return page_simple('Tickets', [('ibiza','Ibiza', event_rows(t['ibiza'])), ('worldwide','Worldwide', event_rows(t['worldwide']))], desc='The nights we are following, in Ibiza and around the world, with links to the official ticket pages.')

def page_about():
    a = dati('about')
    if not a: return page_simple('About', [('who','Who we are', SOON)])
    who = f'<p class="lead">{esc(a["intro"])}</p><p>{esc(a["p1"])}</p><p>{esc(a["p2"])}</p>'
    who += '<div class="pillars">' + ''.join(f'<div class="pillar"><h4>{esc(p["k"])}</h4><p>{esc(p["t"])}</p></div>' for p in a['pillars']) + '</div>'
    nums = ''
    for n in a['numbers']:
        if n.get('num'): nums += f'<div class="num"><b class="count" data-to="{n["num"]}">0</b><span>{esc(n["l"])}</span></div>'
        else: nums += f'<div class="num"><b>{esc(n["n"])}</b><span>{esc(n["l"])}</span></div>'
    who += '<div class="nums">' + nums + '</div>'
    serv = '<p class="lead">Content production for clubs, festivals, labels and artists, with the same editorial vision as the magazine.</p><div class="defs">' + ''.join(f'<div class="def"><h4>{esc(x["k"])}</h4><p>{esc(x["t"])}</p></div>' for x in a['services']) + '</div>'
    c = a['contact']
    contact = '<div class="ep-btns">' + f'<a class="btn" href="{c["instagram"]}" target="_blank" rel="noopener">Instagram</a><a class="btn" href="{c["tiktok"]}" target="_blank" rel="noopener">TikTok</a><a class="btn" href="{c["youtube"]}" target="_blank" rel="noopener">YouTube</a>' + (f'<a class="btn" href="mailto:{c["email"]}">{esc(c["email"])}</a>' if c.get('email') else '') + '</div>'
    return page_simple('About', [('who','Who we are', who), ('services','Services', serv), ('contact','Contact', contact)], desc='Techno State of Mind: a magazine dedicated to electronic culture and a content production platform.')

def page_shop():
    s = dati('shop')
    if not s: return page_simple('Shop', [('merch','Merchandising', SOON)])
    out = ''
    for i, p in enumerate(s['products']):
        slides = ''.join(f'<figure class="slide"><img src="../{web_image(ph, f"media/shop/{i:02d}-{k:02d}.jpg")}" alt="" loading="{"eager" if k==0 else "lazy"}"></figure>' for k, ph in enumerate(p['photos']))
        n = len(p['photos'])
        car = f'<div class="carousel"><div class="track">{slides}</div><button class="c-prev" aria-label="Previous">‹</button><button class="c-next" aria-label="Next">›</button><span class="c-count">1/{n}</span></div>'
        sold = p.get('status') == 'sold out'
        sizes = ''.join(f'<button class="size" disabled>{sz}</button>' for sz in ['S','M','L','XL'])
        status = '<span class="badge">Sold out</span>' if sold else f'<p class="price">{esc(p.get("price",""))}</p>'
        text = ''.join(f'<p>{esc(x)}</p>' for x in p['text'].split('\n\n'))
        out += (f'<div class="product">{car}'
                f'<div class="p-info"><span class="kicker">TSM merch</span><h2>{esc(p["name"])}</h2><p class="p-sub">{esc(p["subtitle"])}</p>{status}'
                f'<div class="sizes">{sizes}</div><button class="buy" disabled>{"Sold out" if sold else "Add to cart"}</button>'
                f'<div class="p-text">{text}</div><a class="tiny" href="{esc(p["instagram"])}" target="_blank" rel="noopener">See the post</a></div></div>')
    return page_simple('Shop', [('merch','', out)], desc='TSM merchandising.')

def static_pages():
    P = {'music/index.html': page_music(), 'shop/index.html': page_shop(), 'tickets/index.html': page_tickets(),
         'about/index.html': page_about(), 'offclub/index.html': page_offclub()}
    m = dati('music')
    if m:
        for sel in m['selections']: P[f'music/{sel["slug"]}.html'] = page_month(sel, m)
        for d in m.get('discover', []): P[f'music/{d["slug"]}.html'] = page_artists_post(d, m)
    return P

# ------------------------------------------------------------------ main
def main():
    os.makedirs(OUT, exist_ok=True)
    arts = sorted((read_article(os.path.join(ART,f)) for f in os.listdir(ART) if f.endswith('.md')), key=lambda a: a['date'], reverse=True)
    for a in arts: prep_media(a)
    shutil.copytree(LIB, os.path.join(OUT, 'media'), dirs_exist_ok=True)
    dst = os.path.join(OUT,'assets'); os.makedirs(dst, exist_ok=True)
    for f in os.listdir(os.path.join(ROOT,'assets')):
        s = os.path.join(ROOT,'assets',f)
        if os.path.isdir(s): shutil.copytree(s, os.path.join(dst,f), dirs_exist_ok=True)
        else: shutil.copy2(s, dst)
    pages = {'index.html': page_home(arts), 'news/index.html': page_news(arts)}
    for a in arts: pages[f'news/{a["slug"]}.html'] = page_article(a, arts)
    pages.update(static_pages())
    for rel, htm in pages.items():
        fp = os.path.join(OUT, rel); os.makedirs(os.path.dirname(fp), exist_ok=True)
        open(fp,'w',encoding='utf-8').write(htm)
    # root page for the claude.ai artifact: same home, without the outer document tags (the artifact adds its own)
    home = pages['index.html']
    stripped = re.sub(r'^<!doctype html><html lang="en"><head>', '', home).replace('</head><body>', '').replace('</body></html>', '')
    stripped = stripped.replace('<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1">\n', '')
    open(os.path.join(OUT,'_artifact-index.html'),'w',encoding='utf-8').write(stripped)
    files = []
    for dp, dn, fn in os.walk(OUT):
        for f in fn:
            if f.startswith('.') or f in ('manifest.json','_artifact-index.html'): continue
            full = os.path.join(dp,f); files.append({'path': os.path.relpath(full, OUT), 'bytes': os.path.getsize(full)})
    json.dump(files, open(os.path.join(OUT,'manifest.json'),'w'), indent=1)
    tot = sum(f['bytes'] for f in files)
    print(f'{len(arts)} articoli, {len(pages)} pagine, {len(files)} file, {tot/1e6:.1f} MB in out/')

if __name__ == '__main__': main()
