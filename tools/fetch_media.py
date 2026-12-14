#!/usr/bin/env python3
"""Downloads the images the site needs and does not have yet. Run by the cloud build before build.py
(it needs open internet, which GitHub Actions has and the team's computers do not need to have).

- OFFCLUB: the YouTube thumbnail of every episode in dati/offclub.json -> immagini/offclub/tsm-offclub-NNN.jpg
- Before the Drop: the cover of every reel in dati/beforethedrop.json -> immagini/btd/<code>.jpg

Whatever it manages to download is then saved in the repository by the workflow, so it is fetched once.
A failed download is never an error: the build falls back (YouTube thumbnail linked directly, text-only card)."""
import html, io, json, os, re, sys, urllib.request
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36', 'Accept-Language': 'en'}

def get(url, timeout=25):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout).read()

def save(data, dst, min_w=400):
    im = Image.open(io.BytesIO(data)).convert('RGB')
    if im.width < min_w: raise ValueError(f'too small ({im.width}px)')
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    im.save(dst, 'JPEG', quality=88)
    print(f'  saved {os.path.relpath(dst, ROOT)} {im.size}')

def load(name):
    p = os.path.join(ROOT, 'dati', name + '.json')
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else None

def offclub():
    o = load('offclub') or {'episodes': []}
    for e in o['episodes']:
        dst = os.path.join(ROOT, e.get('thumb') or f'immagini/offclub/tsm-offclub-{e["n"]:03d}.jpg')
        if os.path.exists(dst): continue
        print(f'OFFCLUB #{e["n"]:03d} {e["guest"]}')
        for q in ('maxresdefault', 'sddefault', 'hqdefault'):
            try: save(get(f'https://i.ytimg.com/vi/{e["yt"]}/{q}.jpg'), dst); break
            except Exception as ex: print(f'  {q}: {ex}')

def before_the_drop():
    b = load('beforethedrop') or {'interviews': []}
    for i in b['interviews']:
        dst = os.path.join(ROOT, 'immagini', 'btd', i['ig'] + '.jpg')
        if os.path.exists(dst): continue
        print(f'Before the Drop {i["artist"]} ({i["ig"]})')
        try:
            page = get(f'https://www.instagram.com/reel/{i["ig"]}/embed/').decode('utf-8', 'replace')
            url = None
            for pat in (r'class="EmbeddedMediaImage"[^>]*?src="([^"]+)"', r'<img[^>]+src="([^"]+)"[^>]*class="EmbeddedMediaImage"',
                        r'\\"display_url\\":\\"(.+?)\\"', r'"display_url":"(.+?)"', r'\\"thumbnail_src\\":\\"(.+?)\\"', r'poster="([^"]+)"'):
                m = re.search(pat, page)
                if m: url = m.group(1); break
            if not url: print(f'  no cover found in the embed page ({len(page)} bytes)'); continue
            url = html.unescape(url).replace('\\\\/', '/').replace('\\/', '/')
            url = re.sub(r'\\+u0026', '&', url)
            save(get(url), dst, 300)
        except Exception as ex: print(f'  {ex}')

if __name__ == '__main__':
    offclub(); before_the_drop()
    sys.exit(0)
