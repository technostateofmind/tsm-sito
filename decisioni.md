# Sito TSM — decisioni

## 11/09/2026 — Impostazione
- Sito statico generato da build.py, in inglese, nero, modello mixmag.net. Prima anteprima
  su claude.ai (artifact), poi link pubblico su GitHub Pages; il dominio vero si attacca
  li' quando Tia decide.
- Home: in copertina la news con piu' like (campo `likes`), immagini 4:3 come Mixmag
  (anche le card sotto). Colonna playlist Spotify a destra sul web (6 tracce con
  copertina), sotto i contenuti su mobile.
- Articoli: titolo in minuscolo con nomi e cifre, sottotitolo, byline, carosello 4:5
  senza overlay e senza cerchietti, corpo, riquadro "the details", tag, link al post IG.
- Menu: News, Music, Shop, Tickets, OFFCLUB, About (About ultimo). Nomi del menu accanto
  al logo; seconda riga nera con le sole icone social a destra (IG, TikTok, Spotify,
  YouTube). Su mobile la seconda riga mostra a sinistra il nome della sezione che apre
  la tendina, come Mixmag mobile.
- Music: ultimo mese in risalto (foto pulita + colonna 5 tracce con play bianco che
  apre Spotify), titoli in maiuscolo "AUGUST SELECTION", nessun testo prima della foto,
  mesi precedenti come card con pagina propria; niente "unreleased"; "Artists You
  Should Know" con 2-3 tracce per artista, ultimo post in risalto.
- OFFCLUB: logo + miniature YouTube, ultimo episodio in risalto; link canale YouTube e
  show Spotify.
- Shop: pagina prodotto classica per la IBIZA 26 Tee, SOLD OUT; carosello modello
  fronte, modello retro, grafica, tee flat; nessuna scritta "Merchandising".
- Tickets: fac-simile con le serate Ibiza verificate + worldwide, link alle biglietterie.
- About: testo delle slide, follower aggiornati (Apify) con conteggio animato, team con
  Amin (Adv · Music advisor) e Mario (Copywriter · Creative).
- Motivo GitHub Pages: link aperto a tutti, gratis, aggiornamento con un commit; Netlify
  e hosting proprio scartati da Tia (ha scelto GitHub/Cloudflare).

## Aperto
- Email di contatto per About; logo OFFCLUB vettoriale; icona Spotify ufficiale
  (`assets/spotify.svg`); miniatura episodio #003 Miluhska; Michele Tiberio e' un
  episodio?; ATARASHI pubblicato?; licenza web del font Benzin.
- Automazione: far uscire sul sito ogni nuova news in automatico (oggi: Claude scrive
  l'articolo dalla scheda e rigenera, Tia fa commit+push).

## 03/11/2026 — Primo aggiornamento dopo la prova 6
- Aggiunti 8 articoli (le news uscite su Instagram dall'11/09 al 28/10 che hanno i media
  sul computer A): ATARASHI/Franky Rizardo 05/09, Solomun b2b Bibi 21/09, Troxler vs
  Mochakk 21/09, Capriati B3B 01/10, Chinonegro 02/10, Josh Baker Top 100 08/10, Luciano
  08/10, Amnesia Gold Medallion 28/10. Totale 21 articoli.
- `likes` compilati dai numeri Blotato (ultimo snapshot per ogni post); Ironworks portato da
  367 a 438. Con la regola "in copertina la news con piu' like" la copertina della home
  passa a Chinonegro (536). Gli altri articoli di settembre restano senza `likes` come
  l'11/09 (Burning Man ne ha 2.171: se si compila, va lui in copertina). Da decidere con Tia.
- Video web: pre-codificati con `encode_pending.py` (stessi parametri di build.py, rinomina
  atomica) perche' la shell del Mac ha un limite di 180 s a chiamata e build.py codifica
  in sequenza; build.py poi li trova gia' fatti e li salta.
- Capriati B3B: i 3 video sono stati scaricati da Blotato (erano solo su B) in `video/`;
  la foto ufficiale del closing e' solo su B, quindi la copertina e' un fotogramma del
  video 2 (`foto/2026-10-01_capriati_closing_frame.jpg`, scelto per nitidezza). Da
  sostituire quando la foto arriva su A.
- Chinonegro: foto e video forniti da Tia senza autore, articolo senza riga di credito
  (come il post). Luciano: clip tagliata dal 17,5 s come pubblicata
  (`video/2026-10-08_luciano_speech_cut.mp4`). Solomun: ritaglio Glamcult ricostruito
  (`foto/2026-09-21_solomun-bibi/glamcult_1_crop.jpg`).
- Link interni fra articoli: markdown relativo (`[testo](<slug>.html)`), usato nel
  Capriati B3B verso il post del 10/09.
- Non ancora sul sito (post fatti su B, media non su A): Tresor.West 19/10, Solid Grooves
  Records / Beave 16/10, Top Track settembre 16/10 (sezione Music), Festival Stories ADE
  20/10, le sette news ADE del 20-22/10 (Gashouder, Stassy/Jobse, Mau P, Hawtin, Jamie
  Jones/Troxler, Metamorfosi ADE, Mochakk), i tre caroselli Pacha (6, 10, 14/10).

## 14/12/2026 — Il sito esce dal computer A: repository dell'organizzazione e build in cloud
- Creata l'organizzazione GitHub `technostateofmind` (piano Free, proprietario `technostateofmind10-sys`) con
  due repository: `tsm-sito` (pubblico, questo) e `tsm` (privato, per regole, template e schede). App GitHub di
  Claude installata sui soli due repository. Motivo: nessuna dipendenza dai computer A, B, C; ogni membro del
  team entra con il suo utente; GitHub Pages e' gratuito sui repository pubblici.
- `build.py`: i media web degli articoli stanno nel repository (`media/<slug>/`) e la build li usa da li';
  gli originali servono solo per aggiungerne di nuovi (variabile `TSM_ORIGINALI`). `out/` non si salva piu'
  nel repository: lo produce GitHub Actions (workflow `Sito`) a ogni modifica, ogni lunedi' e a mano.
- Punto di partenza: l'ultima versione su A (3/11/2026, 21 articoli). Nessuna modifica a pagine, stile e testi.
- Ancora da fare, deciso con Tia il 14/12: reel Instagram e video YouTube incorporati in riproduzione; cover e
  slide pulite conservate in uno storage cloud; pagine dai video del canale YouTube TSM OFF CLUB; articoli
  generati dai post usciti; periodo di prova, poi `www.technostateofmind.com` (dominio su Namecheap, posta su
  Google Workspace: si aggiunge solo il record `www`); newsletter con un servizio esterno.
- La scritta "Preview build, not public." nel footer resta per tutto il periodo di prova.
- Periodo di prova: ogni pagina porta `noindex, nofollow`, cosi' Google non mette in lista l'indirizzo di prova.
  Il giorno della messa online si imposta `SITO_PUBBLICO=1` nel workflow: spariscono sia il noindex sia la
  scritta "Preview build, not public.".
- Prima build in cloud riuscita il 14/12/2026 (build 14 s, pubblicazione 9 s). Controllo dal browser: 170 file
  su 170 rispondono, 42 link interni su 42, nessun errore in console, video degli articoli in riproduzione.

## 14/12/2026 (pomeriggio) — Modifiche chieste da Tia
- **Home:** in apertura non c'e' piu' la news con piu' like ma **OFFCLUB**, con l'ultimo episodio che si guarda sul posto
  (la miniatura diventa il player YouTube) e i tre precedenti sotto. Poi **Before the Drop** (quattro interviste), poi le
  news, **ridotte a cinque** (la piu' recente larga, le altre quattro a coppie) con il link a tutte. La playlist resta a destra.
- **OFFCLUB aggiornato** dal canale YouTube (letto con Apify il 14/12): aggiunti #009 Reelow, #010 Cristina Lazic,
  #011 AMÉMÉ (uscito oggi). **#008 Michele Tiberio non c'e'**: sul canale esistono solo due clip, nessun episodio intero.
  Senza link Spotify per #009-#011 (non letti). Il titolo YouTube del #011 dice "rhytm": sul sito e' scritto "rhythm".
- **Before the Drop** (interviste nel backstage dell'Amnesia Milano) entra in **Music**, dopo le top track: cinque reel dal
  profilo Instagram (ROSSI. 8/10, Silvie Loto 10/11, KOKO 17/11, Traumer 18/11, SOSA 24/11). "After the Drop": nessun post
  con questo nome sul profilo dal 15/8 a oggi, quindi non c'e' ancora.
- **Menu:** tutte le voci in maiuscolo, sottomenu compresi. Music: Top tracks, TSM playlist, Before the Drop, Artists to discover.
- **About:** tolte le sezioni "The team" e "The magazine" (anche dai dati: il repository e' pubblico).
- **Animazione di apertura** prima della home: un giradischi in 3D (solo CSS, nessuna libreria), il disco gira con il
  monogramma TSM sull'etichetta, il braccio scende, compare la scritta Techno State of Mind e il tasto ENTER. Al clic il
  disco viene verso lo schermo e si entra. Una volta per sessione; con "riduci movimento" attivo non gira niente.
- **Immagini che arrivano da fuori:** la build in cloud scarica le miniature YouTube e le cover dei reel che mancano e le
  salva nel repository (`tools/fetch_media.py`). Se un download non riesce il sito esce lo stesso (miniatura YouTube
  collegata direttamente, scheda senza foto).

## 14/12/2026 (sera) — Secondo giro di correzioni di Tia
- **Apertura rifatta:** il giradischi "realistico" non piaceva (vecchio stile). Ora e' stilizzata: un disco disegnato a linee
  sottili che si tracciano e pulsano a tempo, il monogramma sull'etichetta bianca, la scritta che gira attorno, il braccio
  ridotto a una linea, la forma d'onda che scorre in basso, il tasto "PRESS PLAY" per entrare. Sempre solo CSS e SVG.
- **Home:** in grande solo l'ultimo episodio OFFCLUB, con la copertina di YouTube e il titolo; il clic porta alla pagina
  OFFCLUB, dove si guarda. In home non parte nessun video e non c'e' il link diretto a YouTube. Via i tre episodi
  precedenti e via Before the Drop dalla home. Sotto, cinque news piu' piccole su tre colonne (due su mobile) con la
  casella "All news".
- **Music → Interviews:** Before the Drop e After the Drop stanno insieme sotto la voce Interviews. Sette interviste
  Before the Drop trovate sul profilo (aggiunte Bambounou & Fedele 1/10 e Darius Syrossian 23/9). **After the Drop:**
  nessun post con questo nome nelle caption dal 16/8 al 14/12: la sezione e' pronta, mancano i link.
- **OFFCLUB:** per episodio solo YouTube; resta il link allo show su Spotify in testa alla pagina.

## 14/12/2026 (sera, terzo giro) — Apertura e copertina su mobile
- **Apertura semplificata** attorno all'idea che a Tia e' piaciuta: "press play" e le onde sonore. Niente piu' disco ne'
  logo invertito su fondo bianco (non piaceva). All'inizio c'e' silenzio: i due loghi (monogramma e scritta, bianchi su
  nero), una linea piatta che attraversa lo schermo e un tasto play al centro. Premendo play la linea diventa un'onda
  sonora che si muove a tempo, partono quattro colpi di cassa a volume basso (suono generato dal browser, nessun file),
  poi lo schermo si apre in due lungo la linea e sotto c'e' il sito. Il suono si puo' togliere: funzione `kicks` in `site.js`.
- **Copertina OFFCLUB su mobile:** prima era ritagliata e tagliava il logo a sinistra. Ora l'immagine e' intera (16:9) e il
  titolo sta sotto, non sopra.

## 14/12/2026 (sera, quarto giro) — Apertura a cerchi
- Indicazioni di Tia: togliere la scritta attorno al logo, togliere l'asta del giradischi, logo non invertito (bianco su
  nero) con il suo **contorno bianco che ha anche lui le onde sonore**, e attorno solo i cerchi delle onde.
- Fatto cosi': monogramma dentro il suo cerchio bianco; attorno al cerchio una corona di puntini che al play diventano
  un'onda sonora circolare; piu' fuori quattro cerchi sottili che al play si allargano a tempo, come onde. Sotto la
  scritta Techno State of Mind e il tasto PRESS PLAY. Restano i quattro colpi di cassa al play (in attesa del si' o no di Tia).
- La versione "linea piatta che diventa onda" (terzo giro) non e' stata buttata: si vede aggiungendo `?intro=line`
  all'indirizzo, per confrontarle. Quando Tia sceglie, l'altra si toglie dal codice.

## 14/12/2026 (sera, quinto giro) — Apertura: tutto si muove, 128 BPM
- Indicazioni di Tia: gli piacevano anche le onde sonore in basso; i cerchi esterni devono propagarsi dal contorno del
  logo come prima, non stare fermi; tutto deve muoversi a ritmo (127-128 BPM).
- Fatto: un solo tempo per tutto, **128 BPM** (variabile `--beat` nel css). Dal contorno bianco del logo parte un cerchio
  a ogni battuta e si allarga fino a sparire; il logo batte sul tempo; l'onda gira attorno alla corona di puntini (un giro
  ogni 8 battute); in basso e' tornata la forma d'onda che scorre, con quattro barre per battuta e la prima piu' alta
  (la cassa). Al play la corona diventa un'onda piena, i cerchi partono piu' fitti, quattro colpi di cassa, poi il sito.
- Tolta dal codice la versione "linea piatta" (`?intro=line`): la direzione scelta e' questa. Resta nella storia del repository.

## 14/12/2026 (sera, sesto giro) — Logo, tasto, niente pulsazione
- Indicazioni di Tia: il tasto PRESS PLAY vuoto (solo bordo), non pieno bianco; il logo **nero con il contorno bianco**,
  non bianco dentro un cerchio nero; il logo **non deve pulsare**; le onde partono dal contorno del logo.
- Fatto: nuovo file `assets/monogram-outline.png` (il monogramma nero con il bordo bianco, ricavato dal monogramma
  bianco). Tolto il cerchio nero col bordo attorno al logo. Il logo sta fermo. I cerchi partono dalla circonferenza del
  logo. Il tasto e' trasparente con bordo bianco e diventa pieno solo al passaggio del mouse.

## 14/12/2026 (sera, settimo giro) — Apertura piu' piccola e piu' delicata
- Indicazioni di Tia: logo piu' piccolo; cerchi molto piu' piccoli (arrivavano sulla scritta); via il cerchio piu' bianco
  che pulsa; onde e cerchi piu' delicati pur restando a 128 BPM; il contorno del logo "fatto dai cerchi che si propagano".
- Fatto: tutto il gruppo logo + onde e' piu' piccolo (da 480 a 380 px al massimo) e il logo dentro e' passato dal 30% al
  24%; i cerchi nascono sulla circonferenza del logo e si fermano molto prima della scritta; nascono gia' tenui e
  svaniscono, senza lampo bianco; il contorno del logo ha lo stesso spessore sottile dei cerchi, cosi' si legge come il
  primo cerchio; corona di puntini piu' fine e con onda piu' bassa; forma d'onda in basso piu' bassa e piu' trasparente.
- Dubbio sull'ultima richiesta, quindi due versioni: quella normale (cerchi) e `?logo=b`, dove a propagarsi non sono
  cerchi ma il contorno stesso del logo. Tia sceglie, l'altra si toglie.

## 14/12/2026 (sera, ottavo giro) — Scelta la versione con le onde a forma di logo
- Tia ha scelto la versione B ("non e' male"), con una correzione: i contorni che si propagano **non devono entrare
  dentro la forma del logo**, solo allargarsi verso l'esterno.
- Fatto: a propagarsi ora e' solo il **contorno esterno** del logo (il cerchio con la fascia orizzontale, senza i tre
  tagli della S), file `assets/monogram-line.png`. Nasce appena fuori dal logo e si allarga, quindi dentro non passa mai
  nessuna linea. Tolta dal codice la versione con i cerchi.

## 14/12/2026 (sera, nono giro) — Onde del logo piu' larghe
- Tia: le onde del logo devono propagarsi per piu' spazio, senza arrivare sulla scritta.
- Fatto: le onde arrivano a 4,3 volte il logo (prima 2,3), sei in viaggio insieme invece di quattro, una per battuta.
  Misurato su tre schermi (1200x800, 1440x700, telefono 390x780): l'onda piu' larga si ferma 31-36 px sopra la scritta.

## 14/12/2026 (sera) — Archivio dei post su Google Drive, articoli solo con immagini
- **Archivio:** i file di ogni post (definitivi e materiali) si salvano su Google Drive, account
  `info@technostateofmind.com`, cartella "NON ELIMINARE — TSM ARCHIVIO — documenti per il sito", una cartella per post
  (`post/ANNO/AAAA-MM-GG_titolo-breve/` con `definitivi/`, `materiali/`, `scheda.txt`). Motivo: 2 TB gia' pagati con
  Workspace. Lo fa la skill `tsm-archivio-drive` alla fine di ogni post; lo fara' il gestionale.
- **Gli articoli usano solo immagini, niente video** (Tia, 14/12). Diventano articolo solo i post con immagini; **i post
  fatti solo di video (reel, caroselli video, clip dei DJ set) non diventano articolo**. Se un carosello ha una slide
  video, nell'articolo quella slide non c'e'. Motivo pratico: il collegamento Drive di Claude non carica file oltre circa
  7 MB, e senza video non serve installare niente sui computer. I 21 articoli gia' online hanno ancora i loro video: da
  decidere se toglierli.
- Il sito non legge dal Drive: quando nasce un articolo le sue immagini vengono copiate, rimpicciolite, in `media/<slug>/`.
- 14/12 sera: tolti i 26 video dai 13 articoli che li avevano (ok di Tia); restano le immagini. Il repository scende da
  circa 86 MB a 7 MB di media.

## 14/12/2026 (sera) — Completato da Instagram cio' che e' pubblico
- **Interviews:** cercate nelle caption di tutti i post dal 1/12/2025 (460 post). Trovate venti interviste: diciannove
  Before the Drop e una After the Drop (Richey V, 5/3/2026). Aggiunte tutte con la cover del post.
- **Top Track:** aggiunti settembre, ottobre e novembre 2026 dai tre post "selection". Nomi degli artisti come sulle cover.
  Immagini: ritaglio 4:3 della fascia centrale della cover, senza scritte (come per i mesi precedenti). Mancano i link
  Spotify delle quindici tracce e due label (Cristina Lazic "Dance To The Beat", IDEMI "Feel The Power"): nelle caption
  c'e' solo l'handle Instagram della label, non il nome.
- **Interviews, secondo passaggio:** cercate anche le interviste senza "Before/After the Drop" nella caption (parole
  come "intervistato", "prima del set", "right after stepping out of the booth") su tutti i post dal 1/8/2025 (565 post).
  Trovate altre otto, tutte confermate dalla scritta sulla cover: GENNARO, Indira Paganotto (After), Josh Baker (After),
  Blackchild, Frank Storm, Patrick Topping, Sidney Charles, Dimmish b2b Twenty Six. Totale **28**: 25 Before the Drop e
  3 After the Drop. La prima e' del 24/11/2025: prima di quella data sul profilo non ce ne sono.
  GENNARO e Josh Baker sono a Fabrique Milano con VISION, non all'Amnesia: segnato "With VISION".
- **Come si scaricano le cover:** `dati/_da_scaricare.json` (lista di post e percorso) + avvio a mano della build con il
  link di un dataset Apify. Se una cover da' "Network is unreachable", rileggere quel post da solo con Apify e rilanciare.
- Le label delle Top Track di settembre-novembre vengono dagli handle Instagram delle caption (es. @savedrecords ->
  Saved Records): da ricontrollare quando si aggiungono i link Spotify.
- **Link Spotify di settembre-novembre (14/12 sera):** cercati uno per uno su open.spotify.com dal Chrome di A (ricerca
  "artista titolo", presa la versione corta con artisti e titolo uguali alla caption). Label mancanti prese dalla riga del
  copyright su Spotify: PVCLB (Cristina Lazic), Rendezvous (IDEMI; Spotify scrive "Isekai Records/ Rendezvous/ broke").

## 15/12/2026 — Gli articoli arrivano dal gestionale
Richiesta di Tia: il sito deve essere sempre aggiornato senza passare da una persona o da una chat. Il gestionale prepara
l'articolo quando il post esce; questo repository lo va a prendere ogni ora (`tools/dal_gestionale.py`, cron nel workflow).
Scelto il "tirare" invece dello "spingere": cosi' il gestionale non ha bisogno di una chiave per scrivere qui, e il feed
contiene solo contenuti gia' destinati al sito. Il giro di ogni ora pubblica solo se e' arrivato qualcosa.

