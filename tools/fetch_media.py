#!/usr/bin/env python3
"""Downloads the images the site needs and does not have yet. Run by the cloud build before build.py
(it needs open internet, which GitHub Actions has and the team's computers do not need to have).

- OFFCLUB: the YouTube thumbnail of every episode in dati/offclub.json -> immagini/offclub/tsm-offclub-NNN.jpg
- Before the Drop: the cover of every reel in dati/interviews.json -> immagini/btd/<code>.jpg
  (only when the workflow is started by hand with the link to an Apify dataset of our Instagram profile)

Whatever it manages to download is then saved in the repository by the workflow, so it is fetched once.
A failed download is never an error: the build falls back (YouTube thumbnail linked directly, text-only card)."""
import io, json, os, sys, urllib.request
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
    """Instagram does not hand its pages to a build server, so the covers come from an Apify run on our profile:
    the workflow is started by hand with the link to that run's dataset (APIFY_DATASET_URL), which lists every
    post with the address of its cover. Without the link this step does nothing."""
    b = load('interviews') or {'interviews': []}
    missing = [i for i in b['interviews'] if not os.path.exists(os.path.join(ROOT, 'immagini', 'btd', i['ig'] + '.jpg'))]
    src = os.environ.get('APIFY_DATASET_URL', '').strip()
    wanted = [w for w in (load('_da_scaricare') or []) if not os.path.exists(os.path.join(ROOT, w['to']))]
    if not missing and not wanted: return
    if not src:
        print('Interviews: ' + ', '.join(i['artist'] for i in missing) + ' without cover (no APIFY_DATASET_URL given)'); return
    try:
        sep = '&' if '?' in src else '?'
        items = json.loads(get(src + sep + 'fields=shortCode,displayUrl&clean=true&limit=1000', 60))
    except Exception as ex:
        print(f'Before the Drop: dataset not readable: {ex}'); return
    covers = {x.get('shortCode'): x.get('displayUrl') for x in items if x.get('displayUrl')}
    # other covers asked for by hand: dati/_da_scaricare.json = [{"ig": "<post code>", "to": "immagini/..."}]
    for w in (load('_da_scaricare') or []):
        dst = os.path.join(ROOT, w['to'])
        if os.path.exists(dst): continue
        print(f'Cover {w["ig"]}')
        url = covers.get(w['ig'])
        if not url: print('  not in the dataset'); continue
        try: save(get(url), dst, 300)
        except Exception as ex: print(f'  {ex}')
    for i in missing:
        print(f'Interview {i["artist"]} ({i["ig"]})')
        url = covers.get(i['ig'])
        if not url: print('  not in the dataset'); continue
        try: save(get(url), os.path.join(ROOT, 'immagini', 'btd', i['ig'] + '.jpg'), 300)
        except Exception as ex: print(f'  {ex}')

if __name__ == '__main__':
    offclub(); before_the_drop()
    sys.exit(0)
