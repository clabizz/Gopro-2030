# GoPro 2030
Specifica della simulazione con agenti AI

Versione del 18 novembre 2026, aggiornata al 28 novembre con le scelte fatte durante la costruzione (registro in fondo). I risultati sono in [reports/ai-20261127-210401-main/report.md](../reports/ai-20261127-210401-main/report.md). Metodo: Tranchero et al. (2026), "Simulating strategic interactions with AI agents", Strategic Management Journal.

Tre agenti AI, che rappresentano GoPro, DJI e Insta360 senza nome, giocano il mercato delle action camera dentro un programma che calcola le regole del mercato. Confrontiamo 4 strategie di GoPro, ciascuna da sola e con Starman, in 8 scenari, con 30 ripetizioni ciascuna: 1.920 partite fino al 2030.

Le formule e tutti i numeri ipotizzati sono in [assumptions.md](assumptions.md). Questo documento dice cosa si fa e perché; quello dice come si calcola.

---

## 1. Domanda e risultato

**Domanda.** Quale strategia porta GoPro al 2030 in buona salute, e in quali condizioni del mondo smette di funzionare?

**Risultato principale.** Una tabella con le strategie sulle righe e gli scenari sulle colonne. In ogni casella: la percentuale di partite in cui GoPro sopravvive (con il margine di errore), la quota di mercato mediana e la cassa mediana nel 2030 tra le partite in cui sopravvive. Due versioni: GoPro da sola e GoPro con Starman.

**Risultati secondari.** L'andamento delle quote anno per anno, le motivazioni scritte dagli agenti e le loro note libere ("cos'altro faresti").

**Cosa non è.** Una previsione. La tabella mostra dove una strategia si rompe; ogni risultato è un'ipotesi da verificare con dati reali.

## 2. I giocatori

Tre agenti AI senza nome. Lo smartphone non è un agente: è un'alternativa sempre disponibile che diventa lentamente più attraente.

| Agente | In realtà | Come lo descriviamo all'AI | Obiettivo |
|---|---|---|---|
| Azienda A | GoPro | Leader storico, prezzi alti, vende soprattutto nei negozi, cassa limitata, abbonamento e archivio di contenuti | Cambia con la strategia |
| Azienda B | DJI | Molto grande e liquida, condivide la tecnologia con altre linee di prodotto, prezzi aggressivi | Profitto e quota |
| Azienda C | Insta360 | Specialista di una nicchia tecnica, in crescita e in utile | Profitto e quota |

**Stesso menu per tutti, vantaggi nei numeri.** Tutti e tre gli agenti hanno le stesse leve. Il vantaggio di ciascuno sta nella situazione di partenza, non in una leva riservata: A ha un grande archivio e molti abbonati, B un costo per camera più basso e il budget di un gruppo molto più grande, C un indice software più alto. Ogni dollaro di R&S compra la stessa qualità per tutti (deciso il 27 novembre). Una leva riservata ad A direbbe all'agente che è "speciale" e lo renderebbe riconoscibile. Ogni vantaggio è uno stock costruibile da una leva, quindi chiunque può provare a raggiungere un rivale: si vede se conviene.

**Le descrizioni contengono lo stato, non il comportamento.** Niente frasi come "lancia ogni anno": dicono all'agente cosa fare e rendono la validazione scontata.

## 3. Cosa riceve ogni agente

**Riceve:**
- la propria situazione completa in numeri (cassa, debito, ricavi, costi, abbonati, qualità, novità, marchio rispetto ai rivali);
- un riassunto di 2–3 righe dei propri anni precedenti (mosse e risultati), non tutta la storia: tiene corti i prompt (§13);
- come funziona il mercato, solo in direzione e ordine di grandezza (il prezzo abbassa l'attrattività; qualità, novità e marchio la alzano; i modelli invecchiano in circa due anni), non la formula;
- le condizioni esterne di quest'anno (dazi, prezzo della memoria, blocco, prezzo dei video per l'AI);
- la soglia di cassa sotto cui A esaurisce i fondi;
- il proprio obiettivo, e che verrà giudicato sulla posizione alla fine dell'anno 5, cassa e quota comprese.

**Delle finanze dei rivali vede solo ciò che è pubblico.** GoPro (quotata negli USA) e Insta360 (quotata in Cina) pubblicano i conti: tutti vedono ricavi, utile, cassa, R&S e marketing dell'anno prima. DJI è privata: i suoi conti li vede solo DJI. Prezzi, lanci e quote dell'anno prima sono visibili a tutti.

**Non riceve:**
- nomi di aziende o prodotti, anni reali, paesi reali: si usano "Anno 0–5" e "Zona 1 (circa un terzo della domanda) / Zona 2";
- la storia 84% → 18% di A: solo le quote degli ultimi 2–3 anni, come numeri;
- l'anno di fine partita: l'azienda continua dopo l'anno 5, così nessuno taglia gli investimenti all'ultimo turno;
- nulla di ciò che lo scenario farà accadere negli anni successivi;
- la narrativa Starman: nella versione con Starman A riceve solo i fatti (debito zero, cassa, linea di credito della capogruppo, accesso al segmento governativo).

**Importi mascherati.** Ogni importo nel prompt è moltiplicato per una costante nascosta k = 1,37 e indicato in "crediti". Stessa costante per tutti e per tutto, così i rapporti restano veri; il programma lavora in dollari veri. Il valore 1,37 è stato scelto dal test di riconoscimento, contro 0,62.

**Un solo modello di prompt** per i tre agenti, stessa struttura, con numeri e obiettivo diversi. Prima la parte fissa (regole, leve, formato, descrizione dell'agente, mandato: circa 1.000–1.500 token), poi la parte variabile (lo stato dell'anno). In tutto sotto i 4.000 token (§13).

**Test di riconoscimento a gradini.** Prima di ogni fase si chiede al modello, in una conversazione separata, a quali aziende reali somiglino A, B e C. Gradini: (1) categoria reale, niente nomi; (2) anche senza anni e paesi; (3) categoria più vaga. Si tiene il primo gradino che passa. Se nessuno passa, si prosegue e lo si dichiara come limite. Il test si ripete per ogni modello usato.

**Esito con Haiku 5.5 (24 novembre 2026, `python3 -m sim.recognition`).** Primo giro: dalla vista di C il modello riconosceva tutte e tre le aziende, per colpa delle cifre di crescita e margine di Insta360 nelle note riservate; le note sono state rese generiche e il moltiplicatore scelto è 1,37 (riconosciuto meno di 0,62). Secondo giro, gradino 2: DJI e Insta360 mai riconosciute; GoPro nominata nel 33% delle risposte, tutte dalla vista di C e con fiducia bassa; dalle viste di A e B sempre "unknown". Il gradino 3 passa del tutto. **Deciso il 25 novembre: si tiene il gradino 2** e si dichiara il limite (§15).

## 4. Le decisioni degli agenti

Ogni anno ogni agente sceglie un valore per ogni leva e risponde solo in JSON. In 1 partita su 10, scelte a caso con seme registrato, aggiunge anche una motivazione di una o due frasi e una nota libera "cos'altro faresti", registrata ma non eseguita. Bastano per le citazioni in aula e tengono basso il costo (§13).

| Leva | Valori ammessi |
|---|---|
| Variazione del prezzo, per segmento (×3) | da −20% a +20% |
| Nuovi modelli, assegnati ai segmenti | da 0 a 3 in totale |
| Ricerca e sviluppo | dal 5% al 35% dei ricavi |
| …di cui quota software | dallo 0% al 100% della R&S |
| Marketing | dal 2% al 25% dei ricavi |
| …di cui quota negli USA | dallo 0% al 100% del marketing |
| Programma di scala (abbassa il costo per camera) | dallo 0% al 15% dei ricavi |
| Programma dati (licenze dei video per l'AI) | dallo 0% al 15% dei ricavi |
| Quota di vendite dirette (resto nei negozi) | massimo ±10 punti all'anno |

Le percentuali sono sui ricavi dell'anno prima, così il budget è noto quando l'agente decide.

**Regole sulle risposte.** Formato fisso. Un valore fuori intervallo viene riportato al limite e la correzione registrata. Una risposta illeggibile si richiede una volta; se fallisce ancora vale la mossa dell'anno prima. Se la spesa supera cassa più ricavi attesi, tutte le voci si riducono in proporzione.

## 5. Le regole del mercato

Le regole le calcola il programma, non l'AI. A parità di mosse e di seme casuale, il risultato è sempre lo stesso.

**Un anno:** eventi dello scenario → decisioni simultanee → aggiornamento di prezzo, qualità, indice software, novità, marchio, costo → quote per segmento e zona → unità, ricavi, costi, profitto → cassa e sopravvivenza → registrazione.

**I clienti: tre segmenti**, ripresi dal progetto GoPro precedente, ognuno con la sua funzione di domanda (logit annidato: le camere in un nido, lo smartphone fuori):

| Segmento | Prezzi | Quota delle unità | Cosa conta |
|---|---|---|---|
| Uso quotidiano | 199–269 $ | 50% | Prezzo, marchio, presenza nei negozi; lo smartphone è un'alternativa forte |
| Appassionati di azione | 399–499 $ | 40% | Novità e qualità; lo smartphone conta poco |
| Creatori professionisti e 360° | 500 $ e oltre | 10% | Qualità; prezzo e smartphone quasi irrilevanti |

Analisi di sensibilità della ripartizione: 50 / 35 / 15.

**Quote di partenza per segmento (approvate il 26 novembre).** Il segmento pro comprende le camere professionali e quelle a 360° di tutte e tre le aziende (X5, Osmo 360, MAX2; la Mission 1 di GoPro vi entra nel 2026). Ogni azienda ha una costante per segmento, fissata su queste quote di pezzi del 2025; GoPro ha anche una costante per la Zona 1, fissata sul 47,6% dei suoi ricavi negli Stati Uniti. Pesate per la dimensione dei segmenti danno 18/66/13. La riga di GoPro viene dal 10-K (75% dei ricavi da camere sopra i 400 $); quelle di DJI e Insta360 sono ricostruite da quote parziali IDC, Jiqian e Frost & Sullivan (stime). Limite: il 66/18/13 di Jiqian è una quota di ricavi, letta come quota di pezzi.

| Segmento | GoPro | DJI | Insta360 | altri |
|---|---|---|---|---|
| Uso quotidiano | 14% | 71% | 12% | 3% |
| Appassionati di azione | 26% | 68% | 3% | 3% |
| Pro e 360° | 5% | 35% | 57% | 3% |

**Lo smartphone cresce lentamente:** circa +1 punto di quota all'anno nell'uso quotidiano, +0,5 negli appassionati, zero tra i professionisti. Nel 2025 il mercato delle action camera è cresciuto del 61%: la sostituzione è lenta.

**Abbonamenti e archivio, per tutti.** Ogni azienda può avere abbonati (45 $ l'anno, rinnovo 68%, dal 10-K); A parte con molti, B nessuno (DJI non ha un servizio in abbonamento), C pochi. Gli abbonati riempiono l'archivio, che il programma dati vende alle aziende AI (il 50% del prezzo all'azienda).

**Segmento governativo (solo versione con Starman): una gara sola.** All'inizio del 2027 GoPro partecipa a una gara. La probabilità di vincere parte dal 50% e sale o scende con la qualità tecnologica. Se vince, incassa un ricavo fisso ogni anno fino al 2030; se perde, niente.

**Sopravvivenza (decisa il 19 novembre; nome deciso il 26 novembre).** GoPro **esaurisce i fondi**, e la partita finisce, in due casi:

1. **due anni di fila con la cassa sotto la soglia di 25 M$** (circa un mese di costi operativi; un anno solo sotto è un avvertimento, che l'agente vede);
2. **un debito in scadenza che non riesce a pagare**: fondi esauriti subito, senza rifinanziamento;
3. **cassa e credito finiti** (cassa sotto zero anche dopo aver usato tutta la linea di credito): fondi esauriti subito, perché non può pagare i conti (deciso il 26 novembre; prima poteva restare in gioco con centinaia di milioni di cassa negativa).

Nella versione con Starman la capogruppo copre ogni perdita (§9), quindi GoPro non esaurisce mai i fondi e lo studio misura quanto denaro serve. L'accordo si chiude a fine 2026 prima che scadano i debiti di quell'anno: li rimborsa l'acquirente, quindi con Starman GoPro non può esaurire i fondi nel 2026 (corretto il 26 novembre: prima 8 partite su 30 del pilota finivano per una rata di 9,55 M$). DJI e Insta360 non possono esaurire i fondi.

"Esaurisce i fondi" non è una previsione di bancarotta: vuol dire che GoPro ha bisogno di più soldi di quelli che ha o che la capogruppo si è impegnata a dare. Cosa succederebbe dopo (altri soldi da Starman, tagli, chiusura o vendita della divisione) il modello non lo sa e non lo simula.

## 6. Quanto è casuale il mercato

Tre livelli di incertezza, tenuti separati nei risultati:

| Livello | Fonte | Riproducibile? |
|---|---|---|
| Mondi | gli 8 scenari | sì, per costruzione |
| Agenti | il campionamento del modello AI | no |
| Shock di mercato | rumore con seme nel programma | sì, per seme |

Shock: crescita del mercato (±5 punti), esito dei lanci (circa 1 su 5 fallisce), esito della R&S (±12,5%, dimezzato il 27 nov 2026), prezzi di memoria e video AI (±10% attorno allo scenario), gara governativa.

**Stesso seme per la partita k in ogni casella:** tutte le strategie affrontano la stessa fortuna, quindi le differenze tra righe sono di strategia. Prima degli agenti AI si tara il rumore con una politica fissa: se il solo rumore sposta molto la sopravvivenza, è troppo forte. Una casella si rigioca senza shock per misurare quanta variabilità viene dagli agenti.

## 7. Dove entrano Five Forces e VRIO

- **Rivalità:** prezzi e lanci che DJI e Insta360 scelgono ogni turno.
- **Nuovi entranti:** quote di partenza e vantaggio di scala di DJI.
- **Fornitori:** prezzo della memoria.
- **Acquirenti:** margine dei rivenditori, legato alla leva vendite dirette.
- **Sostituti:** lo smartphone, che migliora lentamente.
- **PESTEL politico:** blocco USA su DJI e dazi.
- **VRIO, l'archivio:** prezioso, raro e difficile da imitare perché si accumula lentamente; i rivali possono provarci, e si vede se ci riescono.
- **VRIO, scala e software dei rivali:** chiunque può investirci, ma il ritorno della scala cresce con i volumi, quindi per A è più caro.
- **VRIO, brevetti e marchio:** non passano il test; il marchio è un vantaggio iniziale che si consuma.

## 8. Gli scenari

| Incertezza | Esito favorevole a GoPro | Esito sfavorevole |
|---|---|---|
| Blocco USA su DJI | Resta fino al 2030 | Tolto nel 2027 |
| Prezzo della memoria | Torna normale dal 2027 | Resta alto fino al 2030 |
| Domanda di video per l'AI | Cresce fino a 3 $ al minuto | Crolla fino a 0,20 $ al minuto |

Il 2026 è uguale in tutti gli scenari; i mondi si separano dal 2027. Il 2026 si gioca con le mosse reali di tutte e tre le aziende (`data/real_moves.toml`), perché i primi nove mesi sono già pubblicati; gli agenti decidono dal 2027. Prezzo dei video AI nel 2026: 1,50 $ al minuto.

## 9. Le strategie di GoPro

Tra una strategia e l'altra cambia solo l'obiettivo dato ad A.

- **Status quo:** restare un'azienda di camere per tutti.
- **Guerra di prezzo:** riprendere quote contro DJI.
- **Salire di fascia:** professionisti e cinema, meno camere, più care.
- **Prima i dati:** l'archivio è il business, le camere servono a riempirlo.

Ognuna si gioca in due versioni, identiche nel 2026 e separate dal 2027 (la fusione chiude a fine 2026):

- **Da sola** (il controfattuale): cassa e debito reali. Fine 2025: 49,7 M$ di cassa, 92,2 M$ di debito tutto a breve; a settembre 2026 la cassa è 33,5 M$ e la società dichiara un dubbio sostanziale sulla continuità aziendale. GoPro parte quasi senza cassa. Nel 2026 entrano anche i prestiti reali con cui GoPro è arrivata alla fusione: 20 M$ di note del fondatore (luglio, scadenza 2028) e 20 M$ di obbligazioni convertibili (settembre, scadenza 2027); senza, il motore le fa esaurire i fondi già nel 2026 in ogni partita, prima che l'accordo possa chiudersi.
- **Con Starman** (lo scenario di riferimento se la fusione si chiude): debito zero, perché Starman lo rimborsa alla chiusura; **cassa vicina a zero**, perché i 395 M$ dell'acquirente pagano azionisti e creditori e "non sono disponibili per finanziare l'operatività" (10-Q, Q3 2026); accesso al segmento governativo; una **capogruppo che copre ogni perdita**. Il contratto non impegna alcun finanziamento dopo la chiusura ([il contratto](../reports/Contratto%20GoPro%20Starman.md)), quindi invece di inventare un tetto lo studio misura quanto la capogruppo deve mettere (`parent_funding`). Un tetto resta possibile come sensibilità (`--set STARMAN_CREDIT_LINE=...`).

Starman non è una quinta strategia: cambia la cassa e il mercato accessibile, non solo l'obiettivo. Fonti: [data-check.md](data-check.md).

## 10. Fasi

| # | Fase | Cosa si fa | Modello |
|---|---|---|---|
| 0 | Dati | bilanci, quote, prezzi; costruzione della vista filtrata di ogni agente | — |
| 1 | Prova del programma | `--dry-run`: agenti finti a regole fisse, zero chiamate; tutto il motore, i batch simulati, `--resume` | nessuno (Qwen in locale facoltativo) |
| 2 | Riconoscimento | scala a gradini × k (0,62 / 1,37) | Haiku 5.5 |
| 3 | Sonde e `run.py test` | una chiamata per sonda; poi una partita con API normale: token e costo reali, stima del run completo | Haiku 5.5 |
| 4 | Taratura | pesi tarati sui ricavi dichiarati da GoPro e Insta360 2023–2025 e sulle quote Jiqian 2022 e 2025 (piano B: non esistono quote 2023–2024 dalla stessa fonte) | — |
| 5 | Validazione | il programma deve prevedere il 2025; poi gli agenti rigiocano 2023–2025 | Haiku 5.5, batch |
| 6 | Casella pilota | 30 partite: token, cache e costi reali | Haiku 5.5, batch |
| 7 | Esperimenti | 1.920 partite, 2026–2030 | Haiku 5.5, batch |
| 8 | Sensibilità e stabilità | vedi §11 | Haiku 5.5 + secondo modello (`--model`) |
| 9 | Grafici | Dashboard, Motion, vista di gioco | — |

Ogni fase si chiude prima della successiva. Se un test fallisce si rivede il programma o il prompt, si ripete e si annota ogni tentativo.

**Test del programma:** con i pesi fissati e le mosse vere del 2026, il programma deve riprodurre i primi nove mesi del 2026 già pubblicati da GoPro (ricavi −33%, hardware −41%), un periodo mai usato per tarare. Le quote di fine 2025 (18% GoPro, 66% DJI, 13% Insta360) entrano nella taratura come punto d'arrivo.
**Esito della taratura (`python3 -m sim.calibrate`, ultimo giro 27 novembre).** Si rigioca il 2023–2025 dalla fine del 2022 con le mosse reali e si cercano i pesi di qualità e marchio (più la forza di partenza di DJI e Insta360) che riproducono unità e ricavi di GoPro, la crescita di Insta360 e le quote 2025. Pesi: qualità 0,1066, marchio 0,0166. La sensibilità al prezzo resta fissata a 2,0 e l'effetto di un lancio è fissato da fuori (un lancio medio raddoppia le probabilità tra gli appassionati): tre anni di storia non bastano a stimarli. Il replay dà quote 2025 di 16,5/67,9/12,6 contro 18/66/13, unità GoPro 2023–2025 di 3,54/3,12/1,68 M contro 2,98/2,43/1,83, crescita di Insta360 ×1,31 e ×1,95 contro ×1,53 e ×1,75. Il gioco parte dallo stato in cui finisce il replay (`data/calibrated.json`); le quote per segmento del 2025 le fissano le costanti per azienda. Test 2026 (pesi congelati, mosse reali, crescita +10% fissata prima di guardare): ricavi hardware di GoPro −39,7% contro −41,4%, ricavi −36,8% contro −33,3%: superato. Vale per la domanda; per i costi no, perché il sovrapprezzo della memoria è tarato proprio sul margine 2026.

**Test degli agenti (previsto, non ancora fatto):** liberi da fine 2022, 30 volte: GoPro perde la leadership entro il 2025 in più di metà delle partite, e DJI e Insta360 lanciano almeno un modello l'anno a prezzi più bassi di GoPro.

## 11. Ripetizioni, sensibilità e stabilità

**30 partite per casella:** a 50% di sopravvivenza il margine è circa ±18 punti; differenze sotto i 20 punti non si commentano.

**Analisi di sensibilità** (una ipotesi alla volta, su "status quo" e "prima i dati", scenario migliore e peggiore):
- soglia di cassa ×0,5 e ×1,5;
- costo base di una camera −20% e +20%;
- quota USA della domanda 25% e 40%;
- crescita del mercato 0% e 20%;
- ripartizione dei segmenti 50/35/15;
- sensibilità al prezzo dei professionisti;
- gara governativa sempre vinta / sempre persa;
- un tetto alla copertura di Starman (0, 50 e 150 M$);
- **GoPro da sola con rifinanziamento permesso**: un debito che non riesce a pagare viene rinnovato per un anno al 15% di interesse invece di farle esaurire i fondi. Tutte e 4 le strategie, scenario migliore e peggiore, 30 partite: 240 partite, circa 3.600 chiamate (meno di 1 $). Se GoPro da sola esaurisce i fondi lo stesso nella maggior parte delle partite, il risultato non dipende dalla regola "niente rifinanziamento";
- leve forzate per A: programma di scala al massimo, quota software al massimo, entrambe a zero. Misura se conviene a GoPro entrare nei punti di forza dei rivali; i rivali restano liberi di reagire.

**Stabilità del modello:** "status quo" negli scenari estremi rigiocato con un secondo modello, scelto più avanti, con il flag `--model`. Il programma ha un solo punto di chiamata all'AI, quindi cambiare modello non tocca il motore.

## 12. Costi

Il main study (1.920 partite, 11.520 decisioni degli agenti, 4 batch) è costato **1,14 $**: 12,7 M token in entrata, 1,5 M in uscita, 22,9 M letti dalla cache. Le partite "da sola" finiscono nel 2026, prima di qualsiasi decisione, e non chiamano il modello. Una sensibilità su due strategie e due mondi costa circa 0,10 $. Prezzi di Haiku 5.5: 0,10 $ / 0,50 $ per milione di token in entrata / uscita (listino del 3 novembre 2026), dimezzati in batch. Si paga con l'API, non con l'abbonamento.

## 13. Regole per le chiamate API (obiettivo: spendere il meno possibile)

1. **Modello:** `claude-haiku-5-5` per tutte le chiamate. Nessun altro modello salvo flag esplicito `--model`.
2. **Batch API (Message Batches)** per tutte le chiamate tranne il comando di test.
   - Una partita è sequenziale (l'anno t dipende dall'anno t−1): mai una partita intera in un batch.
   - Tutte le partite avanzano in parallelo: per ogni anno simulato, un solo batch con le richieste di tutti gli agenti di tutte le partite; poi i risultati si calcolano in locale e si passa all'anno successivo.
   - Ogni richiesta ha un `custom_id` che codifica partita, anno e agente. I risultati arrivano in ordine qualsiasi: si abbinano per `custom_id`, mai per posizione.
   - Polling dello stato del batch (ogni 60 s); risultati scaricati solo a batch concluso.
   - I risultati di ogni batch si salvano su disco appena arrivano: con `--resume` il programma riparte dall'ultimo anno completato, senza rimandare richieste già pagate.
   - Richieste fallite, scadute o rifiutate (`stop_reason: "refusal"`; Haiku 5.5 non ha un modello di riserva): rimandate una volta in un piccolo batch di recupero, poi decisione di fallback (la mossa dell'anno prima), registrata.
3. **Prompt caching.**
   - Prima la parte identica per tutti (regole, leve, formato di risposta, descrizione dell'agente, mandato), marcata con `cache_control`; dopo la parte variabile (stato dell'anno).
   - La parte fissa è identica byte per byte tra le richieste: niente date, id o numeri variabili.
   - Lunghezza minima memorizzabile per Haiku 5.5: **512 token** (documentazione, da riconfermare). La parte fissa (circa 1.000–1.500 token) la supera, quindi il caching si attiva; se scendesse sotto, il programma lo segnala.
   - Nei batch il caching non è garantito: si misura da `cache_read_input_tokens` e si stampa.
4. **Prompt corti.**
   - Ogni richiesta sotto i 4.000 token in entrata; mai sopra i 100.000 (oltre, Haiku 5.5 costa 5 volte tanto). Il tokenizer di Haiku 5.5 conta circa il 30% di token in più dei modelli vecchi: si misura con il conteggio token, non a occhio.
   - Agli agenti solo lo stato attuale e un riassunto di 2–3 righe degli anni precedenti.
5. **Risposte corte.**
   - Solo JSON, senza testo prima o dopo, imposto con gli structured outputs (`output_config.format` con lo schema delle leve).
   - `max_tokens` = 150 senza motivazione, 300 con motivazione.
   - **Thinking spento** (`thinking: {type: "disabled"}`, ammesso su Haiku 5.5 con effort `high` o inferiore): altrimenti il ragionamento consuma i 150 token e il JSON resta tagliato.
   - Motivazione (e nota libera) solo in 1 partita su 10, scelte a caso, seme registrato.
   - Nessun parametro `temperature` / `top_p` / `top_k`: l'API li rifiuta.
6. **Limite di spesa.**
   - `BUDGET_USD` dall'ambiente (predefinito 10).
   - Prima di ogni batch si stima il costo con i prezzi in `config.py` (prezzi batch di Haiku 5.5) e ci si ferma se si supera il budget.
   - Dopo ogni batch si stampano token reali in entrata, in uscita, letti dalla cache, e il costo cumulato; tutto salvato in `metadata.json`.
7. **Prima di spendere.**
   - `--dry-run`: agenti finti a regole fisse, zero chiamate API, per testare tutto il motore.
   - `run.py test`: una sola partita con API normale (non batch), che stampa token e costo reali e stima il costo del run completo.
8. **Chiave API** solo da `ANTHROPIC_API_KEY` (variabile d'ambiente). Mai nel codice, nei log o nel repository; `.env` in `.gitignore`.

## 14. Struttura del progetto

```
spec/             spec.md (questo), assumptions.md (formule), data-check.md
data/companies/   gopro.toml, dji.toml, insta360.toml: i numeri e le note riservate di ogni azienda
data/             real_moves.toml (mosse reali 2023–2026), sources.md (fonti), quote di mercato
config.py         tutti gli altri numeri: mercato, segmenti, scenari, regole di sopravvivenza, pesi tarati, modello, prezzi, budget
sim/              engine.py e demand.py (regole), agents.py (vista, prompt, agenti a regole), llm.py (unico punto di chiamata
                  all'AI), run.py (dry run, test, batch, --resume, opzioni di sensibilità), calibrate.py, recognition.py, report.py
tests/            quote che sommano a 1, determinismo, limiti, sopravvivenza, chi vede cosa, percorso AI con API finta
visuals/          dashboard, spiegazione animata, vista di gioco; i dati finti in visuals/mock_data/
reports/          un rapporto per ogni corsa da tenere: tabelle, report.md, games.csv e paths.csv per i grafici (in git)
results/          le corse grezze: decisioni, risposte dei batch, anni, metadata.json (fuori da git)
```

I risultati di ogni batch si salvano su disco appena arrivano: un crash, `--resume` o una nuova analisi non pagano due volte. `metadata.json` registra modello, impostazioni, commit, impronta dei prompt, semi, token (entrata, uscita, cache) e costo cumulato. La chiave API arriva solo da `ANTHROPIC_API_KEY`.

## 15. Cosa registrare e come presentarlo

**Registrare:** ogni decisione (partita, anno, agente, leve, motivazione, nota libera, correzioni); ogni anno di ogni partita (stato, quote per segmento e zona, unità, ricavi, costi, profitto, cassa); ogni partita (strategia, versione, scenario, esito, anno in cui esaurisce i fondi, esito della gara); l'intero studio (modello, impostazioni, prompt completi, risposte al test di riconoscimento). I CSV finali hanno le stesse colonne di `visuals/mock_data/mock_games.csv` e `visuals/mock_data/mock_paths.csv`, così i grafici funzionano senza modifiche.

**Grafici** (prototipi su dati finti, privati):
- Dashboard dei risultati: https://claude.ai/artifact/98RKyD7UQ5sEkaj53srFGG
- Spiegazione animata (Motion): https://claude.ai/artifact/CVDcMa6wJCjtn3w6QZcrQE
- Vista di gioco "Survive 2030": https://claude.ai/artifact/AYs6h8dMVvXRRzK6AxVeF7

**Cosa si potrà dire:**
1. quale strategia è robusta, cioè sopravvive nella maggior parte dei mondi;
2. quale è fragile, e a quale incertezza;
3. **quanto conta l'accordo con Starman:** in quante partite GoPro da sola esaurisce i fondi, e in che anno, contro la versione con Starman. Con cassa e debiti reali è probabile che da sola esaurisca i fondi quasi sempre: è il risultato da mettere in primo piano. Va presentato onestamente: deriva soprattutto dal bilancio di partenza e dalla regola "niente rifinanziamento", non dalle scelte degli agenti; per questo nella versione da sola le strategie si confrontano per anno in cui esauriscono i fondi, e la classifica delle strategie si fa sulla versione con Starman;
4. quale segnale del mondo reale tenere d'occhio;
5. se GoPro può tenere ciascun segmento;
6. come reagiscono i rivali a ogni strategia;
7. a che prezzo dei video AI i dati ripagano;
8. quanto della sopravvivenza dipende dalla gara governativa;
9. dove il modello è troppo stretto, dalle note libere;
10. se l'agente A batte la GoPro vera.

**Limiti da dichiarare:** ipotesi, non prove; il test 2026 vale per la domanda (hardware −39,7% contro −41,4%) ma non per i costi, perché il sovrapprezzo della memoria è tarato sul margine 2026 e applicato a tutte le aziende; la curva della qualità ha due parametri segnaposto; DJI è privata e quasi tutti i suoi numeri sono stime; l'agente di C può sospettare, con fiducia bassa, che A sia GoPro (test di riconoscimento, §3), quindi C potrebbe giocare contro A sapendo qualcosa della sua storia reale; le motivazioni non spiegano davvero le decisioni; gli agenti sono più razionali dei manager reali; il programma semplifica (tre aziende, due zone, tre segmenti); i consumatori non sono agenti.

## 16. Decisioni prese e lavoro aperto

**Decise:**
- fondi esauriti: debito non pagato alla scadenza, cassa e credito finiti, o due anni di fila sotto 25 M$ (19 e 26 novembre; sensibilità 12,5 e 37,5 M$); si dice "esaurisce i fondi", non "fallisce";
- prezzo dei video AI nel 2026: 1,50 $ al minuto;
- dazi per azienda, secondo dove produce: GoPro 0% (Thailandia), DJI e Insta360 7,5% (Section 301);
- un solo margine dei rivenditori per tutti (30%): l'esposizione di A viene dalla sua alta quota di vendite nei negozi;
- licenze dei video esclusive: ogni ora si vende una volta;
- B e C possono andare in cassa negativa e non esauriscono mai i fondi;
- con Starman la capogruppo copre ogni perdita e lo studio misura quanto mette (§9);
- stessa efficienza della R&S per tutte le aziende, `MOMENTUM` = 0 (27 novembre).

**Aperte:**
1. Le sensibilità del §11, che non sono ancora state girate sul motore finale (i comandi sono nel README).
2. Il secondo modello per la stabilità (`--model`).
3. Il test degli agenti sul 2023–2025 (§10).
4. Una sensibilità sulla curva della qualità (`Q_GAIN`, `Q_SCALE`) e sul parametro del nido λ, da cui dipende il meccanismo principale.
5. La quota del 50% sulle licenze dei video, da leggere negli originali.

## Fonti

- Tranchero M., Brenninkmeijer C.-F., Murugan A., Nagaraj A. (2026), "Simulating strategic interactions with AI agents", Strategic Management Journal, 47, 2932–2958.
- 36Kr sul report Jiqian Consulting: eu.36kr.com/en/p/3636212201899268
- ChannelLife, dati IDC 2025: channellife.com.au/story/global-handheld-smart-camera-shipments-jump-83-in-2025
- DroneXL, accordo GoPro–Starman Optical: dronexl.co/2026/09/02/gopro-starman-optical-merger-defense-pivot

## Registro delle modifiche

Come il progetto è arrivato alla versione attuale, in ordine di data. Ogni voce descrive lo stato di quel giorno: i valori in vigore sono in `config.py` e nei file delle aziende. Le corse fatte con i motori precedenti sono in [reports/archive](../reports/archive/README.md).

**Esito della taratura (25 novembre 2026, `python3 -m sim.calibrate`).** Il primo tentativo non riproduceva la storia per tre motivi di struttura, corretti: (1) DJI e Insta360 finanziano R&S e marketing con un budget aziendale (`spending_budget`), non con i soli ricavi delle camere (l'effetto si calcola sul budget del gruppo; al conto delle camere si addebita solo la quota scelta × i ricavi delle camere, come dicono le regole agli agenti; il resto lo paga il gruppo. Corretto il 26 novembre: prima si addebitava tutto alle camere e Insta360 perdeva il 58% dei ricavi. La taratura non cambia); (2) nel 2022 l'unico modello di punta di GoPro e DJI conta in tutti e tre i segmenti; (3) nella taratura la dimensione del mercato viene dai dati. Pesi stimati: qualità 0,0745, novità 0,0414, marchio 0,0466; sensibilità al prezzo fissata a 2,0 (tre anni di storia non bastano a stimarla: il fit la portava a zero). Il replay 2023–2025 dà quote 2025 di 21/62/14 contro 18/66/13 e la crescita di Insta360 di ×1,47 e ×1,54 contro ×1,53 e ×1,75. Test 2026 con la crescita del mercato del +10% della specifica, fissata prima di guardare: ricavi GoPro −24% contro −33% (superato), hardware −22% contro −41% (non superato). Il risultato dipende molto dalla crescita 2026, che nessuno pubblica per questo perimetro (+57% IDC: ricavi +5%; 0%: −31%). Il motore è più benevolo con l'hardware di GoPro della realtà: è un limite (§15).

**Aggiornamento 26 novembre (taratura da rifare).** Con le quote per segmento la taratura di sopra non vale più. Decisioni: il gioco parte dallo stato in cui finisce il replay 2022–2025 (qualità, software, marchio, novità; `data/calibrated.json`), così replay e gioco sono lo stesso mondo; il replay non riproduce la tabella per segmento, che alla partenza fissano le costanti per segmento. Problemi aperti: (1) un lancio stimato dalla storia vale troppo (probabilità ×6–×36 nel segmento action); con un effetto fissato da fuori (×2) la storia torna, ma nel 2026 l'hardware di GoPro cala del 69% contro il 41% reale; (2) il test 2026 va misurato contro il 2025 del motore, non contro il 10-K; (3) nel motore GoPro incassa per camera il 16% in meno del reale (accessori e pacchetti non sono nei listini). Nessuna variante è convalidata: niente partite finché non se ne sceglie una.

**Costi rivisti (27 novembre 2026, ramo `fix/pilot5-analysis`).** Confronto riga per riga del 2026 del motore con i nove mesi reali (10-Q Q3 2026). La perdita del motore era giusta per caso: margine sulle camere troppo alto (29% contro −2,7% reale) e circa 60 M$ l'anno di costi segnaposto (lanci e segmenti) aggiunti sopra R&S e spese generali, che nei conti veri li contengono già. Correzioni: i lanci si pagano con la R&S hardware; i segmenti del 2025 sono già nelle spese generali; il premio della memoria "alto" è tarato sul margine reale 2026 (+410%; la memoria è salita di oltre il 600% dal Q4 2025); costo unitario di GoPro rifatto sul margine camere 2025 (26,3%). Con i lanci pagati dalla R&S il test 2026 peggiorava (ricavi −46%): MOMENTUM ritarato da 0,6 a 0,5 (hardware −43% contro −41%, ricavi −40% contro −33%). Perdita 2026 del motore con le mosse reali: −237 M$ sull'anno, contro −144 operativi in nove mesi: ora il motore è un po' più severo del reale. Il reale è arrivato a fine settembre col capitale circolante (+85 M$) e nuovi prestiti, con dubbio sulla continuità aziendale: la versione "da sola" che fallisce nel 2026 non è irrealistica.

**Archivio e obiettivo di GoPro (27 novembre 2026, ramo `fix/pilot5-analysis`).** Nel pilota 7 le partite "salve" erano quasi tutte gusci vuoti: GoPro sopravviveva vendendo l'archivio (258 M$ nel 2027) con quote sotto il 7%. Due correzioni: (1) gli acquirenti prendono al massimo un quinto dell'archivio all'anno (segnaposto 20%: chiudere contratti di licenza richiede tempo); (2) l'obiettivo di GoPro, per ogni strategia, dice che si giudica la quota di camere e un business delle camere che si regge da solo, e che sopravvivere mentre le camere scompaiono non è un successo. Dry-run con gli agenti a regole, con Starman: memoria normale 52% → 8% di sopravvivenza, memoria alta 27% → 0%; ricavi da video circa 20 M$ l'anno. Senza la vendita dell'archivio la linea di credito da 50 M$ non copre la perdita del 2027.

**Spese generali che seguono la dimensione (27 novembre 2026, ramo `fix/pilot5-analysis`).** Prima le spese generali del file (56,4 M$ per GoPro) erano fisse qualunque cosa accadesse. Ora metà sono fisse e metà seguono i ricavi dell'anno, come nel 10-Q: nei nove mesi 2026 le spese generali di GoPro calano del 16% mentre i ricavi calano del 33%. Perdita 2026 con le mosse reali: −226 M$ (era −237). Dry-run con gli agenti a regole, con Starman: memoria normale 8% → 44%, memoria alta 0% → 1%. Nel pilota 8 i video si vendevano in ogni partita (26–61 M$ nel 2027), vicino al tetto di un quinto dell'archivio l'anno.

**Con Starman: si misura il fabbisogno (27 novembre 2026, ramo `fix/pilot5-analysis`).** La ricerca sul contratto (`reports/Contratto GoPro Starman.md`) mostra che l'acquirente paga la chiusura e circa 92 M$ di debiti, ma non impegna soldi per GoPro dopo: la linea da 50 M$ non aveva base. Le proiezioni del management danno la cassa di GoPro da sola a −204 M$ a fine 2027. Decisione: nella versione con Starman la capogruppo copre ogni perdita (`STARMAN_CREDIT_LINE` infinita) e lo studio misura quanto mette (`parent_funding` in games.csv, mediana nella tabella principale). L'agente di GoPro sa che la capogruppo copre le perdite e che è giudicato anche su quanto poco gliene serve. Una linea con un tetto resta possibile come sensibilità (`--set STARMAN_CREDIT_LINE=...`). Dry-run con gli agenti a regole: soldi della capogruppo fino al 2030, mediana 109–354 M$ secondo strategia e mondo; quota 2030 quasi zero.
