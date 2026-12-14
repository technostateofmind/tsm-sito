# Sito Techno State of Mind

Sito statico generato da `build.py`. **Si costruisce in cloud**: nessun computer del team serve
per aggiornarlo. Chiunque modifichi questo repository (una persona da GitHub, o Claude da una chat
del progetto TSM) fa ripartire la build, e un paio di minuti dopo il sito e' aggiornato.

- Sito in prova: https://technostateofmind.github.io/tsm-sito/
- Build: tab **Actions** → workflow "Sito" (a ogni modifica su `main`, ogni lunedi' mattina, o a mano
  con "Run workflow").

## Cosa c'e' dentro
| Cartella | Cosa |
| --- | --- |
| `articoli/*.md` | un file per articolo: intestazione (title, dek, date, tags, media, instagram, likes, focus, details) e testo |
| `media/<slug>/` | foto e video dell'articolo gia' in formato web (`01.jpg`, `02.mp4` + `02.jpg` di anteprima, `hero.jpg`) |
| `dati/*.json` | music (selezioni del mese, artisti), offclub (episodi), shop, tickets, about |
| `immagini/` | immagini delle sezioni fisse (music, offclub, shop, artisti, copertine) |
| `assets/` | font, loghi, `site.css`, `site.js` |
| `build.py` | il generatore: legge tutto quanto sopra e scrive `out/` (che non si salva nel repo) |

## Aggiungere un articolo
1. `articoli/AAAA-MM-GG_titolo-breve.md` con l'intestazione come gli altri.
2. I suoi media in `media/AAAA-MM-GG_titolo-breve/`, numerati nell'ordine dell'intestazione:
   immagini `NN.jpg` (lato lungo max 1400 px), video `NN.mp4` (larghi 640 px) con il fotogramma `NN.jpg`.
   **Cover e slide pulite, senza il titolo in overlay di Instagram.**
3. Commit su `main`: la build parte da sola.

Se la build trova un media citato nell'intestazione che non e' in `media/`, si ferma e dice quale manca:
il sito online resta quello di prima.

## Provare in locale (facoltativo)
`pip install -r requirements.txt && python build.py`, poi aprire `out/index.html`.
Con gli originali a portata (`TSM_ORIGINALI=/percorso/di/DOCUMENTS/TSM`) e ffmpeg installato, `build.py`
rifa' da solo le versioni web dei media nuovi dentro `media/`.

## Storia
Fino al 3/11/2026 il sito si costruiva sul Mac "A" e si pubblicava dal repository
`technostateofmind10-sys/out`. Dal 14/12/2026 vive qui. Le scelte, con il motivo, sono in `decisioni.md`.
