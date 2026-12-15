#!/usr/bin/env python3
"""Porta nel sito gli articoli preparati dal gestionale.

Il gestionale, quando un post esce su Instagram, prepara l'articolo (testo e immagini pulite in formato web) e lo espone
in <gestionale>/sito/feed.json. Questo script gira nella build in cloud, ogni ora: legge il feed, copia in `articoli/` e
`media/` quello che manca o è cambiato, e la build li salva nel repository. Così il sito si aggiorna da solo e le
immagini stanno qui dentro: il gestionale dopo un mese toglie le sue copie, gli originali restano su Google Drive.

Regole:
  - aggiunge e aggiorna, non cancella mai;
  - tocca solo gli articoli nati dal gestionale (hanno `gestionale: <numero>` nell'intestazione): un articolo scritto a
    mano con lo stesso nome non viene sovrascritto;
  - quello che arriva dal feed è trattato come dato esterno: nomi controllati, intestazione letta, immagini verificate;
  - se il gestionale non risponde, la build va avanti con quello che c'è.

Uso:  python tools/dal_gestionale.py            (indirizzo in GESTIONALE_URL, di serie quello di produzione)
"""
import hashlib
import io
import json
import os
import re
import sys
import urllib.request

import yaml
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.environ.get("GESTIONALE_URL", "https://tsm-gestionale.fly.dev").rstrip("/")
SLUG = re.compile(r"^\d{4}-\d{2}-\d{2}_[a-z0-9-]{1,80}$")
IMG = re.compile(r"^\d{2}\.jpg$")
MAX_MD, MAX_IMG, MAX_ARTICOLI, MAX_IMMAGINI = 60_000, 3_000_000, 500, 12


def prendi(url, massimo):
    req = urllib.request.Request(url, headers={"User-Agent": "tsm-sito-build"})
    with urllib.request.urlopen(req, timeout=90) as r:
        dati = r.read(massimo + 1)
    if len(dati) > massimo:
        raise ValueError("risposta troppo grande")
    return dati


def intestazione(md):
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", md, re.S)
    if not m:
        raise ValueError("intestazione mancante")
    meta = yaml.safe_load(m.group(1)) or {}
    if not isinstance(meta, dict) or not str(meta.get("title", "")).strip() or not m.group(2).strip():
        raise ValueError("titolo o testo mancante")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(meta.get("date", ""))):
        raise ValueError("data non valida")
    if not isinstance(meta.get("media"), list) or not meta["media"]:
        raise ValueError("nessuna immagine nell'intestazione")
    if any(not isinstance(x, dict) or x.get("type") != "image" for x in meta["media"]):
        raise ValueError("un articolo usa solo immagini")
    if meta.get("instagram") and not re.match(r"https://(www\.)?instagram\.com/", str(meta["instagram"])):
        raise ValueError("link Instagram non valido")
    return meta


def porta(voce):
    """Copia un articolo del feed nel repository. Restituisce 'nuovo', 'aggiornato', '' (già a posto) o alza ValueError."""
    slug, md = str(voce.get("slug", "")), str(voce.get("md", ""))
    if not SLUG.match(slug) or len(md.encode()) > MAX_MD:
        raise ValueError("nome o testo non validi")
    meta = intestazione(md)
    if "gestionale" not in meta:
        raise ValueError("manca il segno del gestionale")
    immagini = voce.get("immagini") or []
    if len(immagini) != len(meta["media"]) or len(immagini) > MAX_IMMAGINI:
        raise ValueError("le immagini non corrispondono all'intestazione")
    if [str(x.get("nome", "")) for x in immagini] != [f"{i:02d}.jpg" for i in range(1, len(immagini) + 1)]:
        raise ValueError("nomi delle immagini non validi")
    file_md = os.path.join(ROOT, "articoli", slug + ".md")
    esiste = os.path.exists(file_md)
    if esiste:
        vecchio = open(file_md, encoding="utf-8").read()
        try:
            if "gestionale" not in intestazione(vecchio):
                return ""  # scritto a mano: non si tocca
        except ValueError:
            return ""
    cartella = os.path.join(ROOT, "media", slug)
    da_scrivere = []
    for x in immagini:
        nome, url = x["nome"], str(x.get("url", ""))
        dst = os.path.join(cartella, nome)
        if os.path.exists(dst) and hashlib.md5(open(dst, "rb").read()).hexdigest() == x.get("md5"):
            continue
        if not url.startswith(BASE + "/sito/media/"):
            raise ValueError("indirizzo di un'immagine fuori dal gestionale")
        dati = prendi(url, MAX_IMG)
        im = Image.open(io.BytesIO(dati))
        im.verify()
        if im.format != "JPEG" or max(im.size) > 4000:
            raise ValueError(f"{nome} non è un jpg in formato web")
        da_scrivere.append((dst, dati))
    cambiato = not esiste or vecchio != md or bool(da_scrivere)
    if not cambiato:
        return ""
    os.makedirs(cartella, exist_ok=True)
    for dst, dati in da_scrivere:  # prima le immagini, poi l'articolo: la build non trova mai un articolo senza immagini
        with open(dst, "wb") as fh:
            fh.write(dati)
    with open(file_md, "w", encoding="utf-8") as fh:
        fh.write(md)
    return "aggiornato" if esiste else "nuovo"


def main():
    try:
        feed = json.loads(prendi(BASE + "/sito/feed.json", 5_000_000))
        voci = feed.get("articoli") or []
    except Exception as e:  # il gestionale dorme o non risponde: il sito resta com'è
        print(f"gestionale non raggiungibile ({type(e).__name__}: {e}): nessun articolo nuovo")
        return 0
    fatti = 0
    for voce in voci[:MAX_ARTICOLI]:
        try:
            esito = porta(voce)
        except Exception as e:
            print(f"saltato {str(voce.get('slug'))[:90]!r}: {type(e).__name__}: {e}")
            continue
        if esito:
            fatti += 1
            print(f"{esito}: {voce['slug']}")
    print(f"feed letto: {len(voci)} articoli, {fatti} portati nel sito")
    return 0


if __name__ == "__main__":
    sys.exit(main())
