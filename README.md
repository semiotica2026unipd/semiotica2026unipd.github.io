# Semiotica e teoria della comunicazione — 2026/27

Sito Quarto con Home (calendario), Overview, Lezioni, Dispensa, Lavoro di gruppo, Esame e Supporto. Il vecchio indirizzo `calendario.html` rimanda alla Home.

## Pubblicazione su GitHub

1. In **Settings → Pages → Build and deployment → Source**, seleziona **GitHub Actions**. La pubblicazione da un branch con Jekyll non genera le pagine dai sorgenti Quarto.
2. Assicurati che su `main` sia presente `.github/workflows/publish.yml`, insieme ai sorgenti e alle risorse del sito.
3. Ogni push su `main` avvia **Actions → Pubblica il sito**. Per avviare la prima pubblicazione dopo il cambio di Source, oppure ripeterla senza nuovi commit, usa **Run workflow** sul branch `main`.
4. Il workflow usa Quarto **1.10.18**, esegue `quarto render` (compreso il ricalcolo del calendario), verifica la presenza dei otto HTML (sette pagine e il reindirizzamento) e pubblica il contenuto di `_site/` su https://semiotica2026unipd.github.io/.

`_quarto.yml` elenca già tutte le pagine. Non occorre generare o caricare manualmente gli HTML nella radice: quelli già presenti non sono la fonte della pubblicazione con questo workflow. Modifica i sorgenti indicati sotto; `_site/` viene generata durante ogni esecuzione e non deve essere aggiunta alla repository.

Questo pacchetto sostituisce la precedente versione con menu orizzontale. Se l'avevi caricata, sovrascrivi i file con lo stesso nome; `programma.qmd`, `materiali.qmd` e `presentazioni.qmd` non fanno più parte del sito e possono essere eliminati.

## Modificare i contenuti

Apri il file su GitHub, premi la matita, modifica il testo e premi **Commit changes**. Con GitHub Pages configurato come sopra, ogni modifica su `main` rigenera e pubblica automaticamente tutte le pagine.

| Contenuto | File da modificare |
|---|---|
| Home, contatti, ricevimento | `index.qmd` |
| Date, argomenti e letture delle lezioni | `_data/calendario.csv` |
| Testo sopra la tabella del calendario | `index.qmd` |
| Materiali delle lezioni e date associate | `_data/slides.json` |
| Esercizi visti in classe e date associate | `_data/esercizi.json` |
| News datate, dalla più recente | `_data/news.json` |
| Elenco dei capitoli della dispensa | `dispensa.qmd` |
| PDF pubblicati | `dispensa/introduzione.pdf` |
| Informazioni sugli appelli | `esame.qmd` |
| Immagine in alto a sinistra | `assets/semiotica.png` |
| Voci del menu | `_quarto.yml` |

## Aggiornare il calendario

In `_data/calendario.csv` ogni riga è un appuntamento. La colonna `data` contiene la data ISO; se è vuota, l’incontro compare in fondo al calendario come “Data da destinarsi”, senza numero di settimana, ed è escluso dal calcolo delle scadenze. La colonna facoltativa `collegamento` associa un URL all’argomento, come per l’iniziativa del 26 ottobre. `lezione` distingue gli incontri (`si`) dai giorni senza lezione (`no`); `provvisoria` vale `si` per le date da confermare e rimane vuota per le date confermate. Le coppie `gruppo_1`/`letture_1` e `gruppo_2`/`letture_2` contengono le assegnazioni dei gruppi, utilizzate sia nella Home sia nella pagina Lavoro di gruppo.

Lo script `scripts/calendario.py` calcola le scadenze sette giorni prima di ogni presentazione, anticipandole all'ultima lezione precedente se necessario. I giorni senza lezione sono esclusi dal calcolo. Le presentazioni dei gruppi 1 e 2 sono state posticipate al 3 novembre: la scadenza delle domande è calcolata automaticamente per martedì 27 ottobre. La colonna Settimana è numerata dalla settimana della prima data del corso, con una cella unita per ciascuna settimana e un separatore marcato al suo inizio. Le celle dei materiali condivisi restano unite anche quando attraversano due settimane. Non modificare direttamente i file generati in `_includes`.

`assets/calendar-header.js` mantiene visibili i nomi delle colonne durante lo scorrimento della pagina, sincronizzandoli con lo scorrimento orizzontale del calendario. Su telefono l’intestazione si posiziona sotto il menu. La copia visiva è esclusa dalla lettura degli screen reader e dalla stampa; l’intestazione originale resta nella tabella.

## Inserire le slide

Inserisci in `_data/slides.json` una voce per ciascun insieme di materiali, indicando `id` (univoco), `title`, `dates` (date ISO) e `files` (elenchi di `href` e `text`). Più date consecutive con lo stesso collegamento condividono una sola cella nel calendario, sia nella colonna Slides sia nella colonna Dispensa. Se ci sono più file, l’icona del calendario apre l’entrata nella pagina Lezioni con tutti i collegamenti; con un solo file apre direttamente quel file. Le slide fatte dai gruppi hanno in ogni file il campo `group` con il numero del gruppo: nel calendario compaiono come “Slide del gruppo N”, un collegamento per gruppo, per distinguerle da quelle del docente. I file sono conservati in `materiali/` e vanno elencati anche nelle risorse di `_quarto.yml` e nei controlli del workflow.

## Aggiornare le News

Aggiungi una voce con `date` (formato `AAAA-MM-GG`) e `text` in `_data/news.json`. Per un avviso articolato, usa invece `sections`, con `title` e una lista di `items` per ciascuna sezione. I titoli delle sezioni sono in grassetto; ogni avviso datato conta come una news, indipendentemente dal numero di sottopunti. Nei testi sono ammessi collegamenti Markdown HTTP, HTTPS e mailto. `scripts/news.py` ordina gli avvisi dalla data più recente e genera `_includes/news.md`. La Home mostra gli ultimi due avvisi, poi altri cinque a ogni clic su “Vedi più news”. “Vedi più news” scompare quando tutti gli avvisi sono visibili; “Vedi meno” riporta la lista agli ultimi due avvisi. Senza JavaScript sono visibili tutti gli avvisi. Non modificare il file generato.

## Esercizi e scadenze

In `_data/esercizi.json` ogni data ISO contiene una lista di file con `href` e `text`; `label` è facoltativo e aggiunge un’etichetta visibile all’icona, per distinguere per esempio esercizio e soluzione. Gli esercizi compaiono nel calendario, nella colonna immediatamente prima di “Compiti e scadenze”, e fra i materiali della relativa entrata in Lezioni, anche quando non sono ancora disponibili slide. Per i collegamenti esterni basta indicare l’URL; per distribuire direttamente un PDF, conservalo in `materiali/` e aggiorna le risorse di `_quarto.yml` e i controlli del workflow. La scadenza per scambi e nominativi del 14 ottobre è definita in `scripts/calendario.py`, insieme a quella delle iscrizioni; le scadenze delle domande restano calcolate dalle presentazioni.

## Indicizzazione

Tutte le pagine HTML includono `_includes/noindex.html`, che richiede ai motori di ricerca `noindex, nofollow`. `robots.txt` permette la scansione necessaria per leggere questa istruzione; non bloccare i crawler, altrimenti potrebbero non rilevarla. `scripts/noindex.py` elimina la sitemap automatica dopo la compilazione. L'effetto sui risultati già presenti richiede una nuova scansione e il sito rimane pubblico. I PDF non possono contenere questo meta tag HTML: per escluderli direttamente dai risultati servirebbe l'header HTTP `X-Robots-Tag: noindex`, non configurabile in questo progetto GitHub Pages. Non è quindi garantita la deindicizzazione dei PDF già scoperti attraverso collegamenti esterni.

## Dispensa

Il sito distribuisce direttamente soltanto il PDF dell’Introduzione. Le dispense sulle presupposizioni e su fonetica e fonologia sono disponibili tramite i collegamenti Google Drive forniti dal docente, presenti in `dispensa.qmd` e in `HANDOUTS` in `scripts/calendario.py`. Per aggiungere una dispensa esterna, aggiorna questi collegamenti; non occorre copiare il PDF nella repository. Gli altri PDF restano nella copia di lavoro esterna alla cartella del sito. Per distribuire un nuovo PDF direttamente dal sito, inseriscilo in `dispensa/` e aggiorna anche `resources` in `_quarto.yml` e il controllo dei PDF nel workflow.

I file `_includes/calendario.md`, `_includes/presentazioni.md` e `_includes/lezioni.md` sono generati: modifica il CSV e il JSON, non questi file.

## Anteprima

Apri `anteprima/index.html` nel pacchetto estratto. È la versione già generata con Quarto; i file da modificare e caricare sono quelli della cartella `sito`.

Per lavorare localmente con la stessa versione usata dal workflow, installa Quarto 1.10.18: `quarto preview` per l'anteprima e `quarto render` per rigenerare il sito. Python 3 serve a ricalcolare la tabella; su GitHub Actions è già disponibile.

I caratteri Open Sans e Noto Emoji sono distribuiti con le rispettive licenze nella cartella `assets`.

Il testo sulla valutazione è condiviso fra Esame e Lavoro di gruppo tramite `_includes/valutazione.md`.
