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
| `dati/*.json` | music (selezioni del mese, artisti), offclub (episodi), interviews (Before e After the Drop), shop, tickets, about |
| `immagini/` | immagini delle sezioni fisse (music, offclub, shop, artisti, copertine) |
| `assets/` | font, loghi, `site.css`, `site.js` |
| `tools/fetch_media.py` | gira nella build in cloud: scarica le miniature YouTube degli episodi OFFCLUB e le cover dei reel Before the Drop che mancano, e la build le salva in `immagini/` |
| `build.py` | il generatore: legge tutto quanto sopra e scrive `out/` (che non si salva nel repo) |

## Articoli che arrivano da soli dal gestionale (dal 15/12/2026)
Quando un post esce su Instagram dal gestionale (`tsm-gestionale.fly.dev`), il gestionale prepara l'articolo e le
immagini pulite in formato web. La build di questo repository, **ogni ora**, li legge da `/sito/feed.json` con
`tools/dal_gestionale.py`, li copia in `articoli/` e `media/`, li salva qui e pubblica il sito.
- Gli articoli nati cosi' hanno `gestionale: <numero>` nell'intestazione. Solo quelli vengono aggiornati dalla build.
- La build aggiunge e aggiorna, **non cancella mai**. Per togliere o correggere un articolo: modificare o eliminare qui il
  file in `articoli/` (e la sua cartella in `media/`). Se si corregge a mano, togliere la riga `gestionale:` dall'intestazione,
  altrimenti al giro dopo torna la versione del gestionale finche' il gestionale la tiene (30 giorni).
- Un articolo che romperebbe la build viene lasciato fuori: il sito resta quello di prima e la build lo segnala.
- Gli originali delle immagini stanno su Google Drive, nella cartella del post (`materiali/`, e `articolo/` con questa stessa versione web).

## Aggiungere un articolo
1. `articoli/AAAA-MM-GG_titolo-breve.md` con l'intestazione come gli altri.
2. I suoi media in `media/AAAA-MM-GG_titolo-breve/`, numerati nell'ordine dell'intestazione:
   immagini `NN.jpg` (lato lungo max 1400 px). **Solo immagini, niente video** (decisione del 14/12/2026): diventano
   articolo solo i post con immagini; reel, caroselli video e clip dei DJ set non diventano articolo.
   **Cover e slide pulite, senza il titolo in overlay di Instagram.**
   Le immagini pulite si prendono dall'archivio su Google Drive, cartella `materiali/` del post.
3. Commit su `main`: la build parte da sola.

Se la build trova un media citato nell'intestazione che non e' in `media/`, si ferma e dice quale manca:
il sito online resta quello di prima.

## Aggiungere un episodio OFFCLUB o un'intervista Before the Drop
- OFFCLUB: una voce in `dati/offclub.json` (`n`, `guest`, `quote`, `date`, `duration`, `yt` = codice del video YouTube,
  `sp` = codice dell'episodio Spotify se c'e', `text`). La miniatura la scarica la build. L'episodio piu' recente apre la home.
- Interviste (Before / After the Drop): una voce in `dati/interviews.json` (`artist`, `date`, `ig` = codice del post, `series`, `with`, `note`).
- I video si guardano sul sito: la miniatura diventa il player di YouTube; i reel si aprono in una finestra sopra la pagina.

## Animazione di apertura
Solo in home, una volta per sessione del browser (per rivederla: aggiungere `?intro` all'indirizzo).
Markup in `intro_overlay()` dentro `build.py`, stile e movimento in fondo a `assets/site.css`.

## Provare in locale (facoltativo)
`pip install -r requirements.txt && python build.py`, poi aprire `out/index.html`.
Con gli originali a portata (`TSM_ORIGINALI=/percorso/di/DOCUMENTS/TSM`) e ffmpeg installato, `build.py`
rifa' da solo le versioni web dei media nuovi dentro `media/`.

## Storia
Fino al 3/11/2026 il sito si costruiva sul Mac "A" e si pubblicava dal repository
`technostateofmind10-sys/out`. Dal 14/12/2026 vive qui. Le scelte, con il motivo, sono in `decisioni.md`.
