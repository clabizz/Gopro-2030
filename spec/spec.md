# GoPro 2030
Specifica della simulazione con agenti AI

Versione del 18 novembre 2026 (aggiorna quella del 16 novembre). Metodo: Tranchero et al. (2026), "Simulating strategic interactions with AI agents", Strategic Management Journal.

Tre agenti AI, che rappresentano GoPro, DJI e Insta360 senza nome, giocano il mercato delle action camera dentro un programma che calcola le regole del mercato. Confrontiamo 4 strategie di GoPro, ciascuna con e senza la ricapitalizzazione Starman, in 8 scenari, con 30 ripetizioni ciascuna: 1.920 partite fino al 2030.

Le formule e tutti i numeri ipotizzati sono in [assumptions.md](assumptions.md). Questo documento dice cosa si fa e perché; quello dice come si calcola.

---

## 1. Domanda e risultato

**Domanda.** Quale strategia porta GoPro al 2030 in buona salute, e in quali condizioni del mondo smette di funzionare?

**Risultato principale.** Una tabella con le strategie sulle righe e gli scenari sulle colonne. In ogni casella: la percentuale di partite in cui GoPro sopravvive (con il margine di errore), la quota di mercato mediana e la cassa mediana nel 2030 tra le partite in cui sopravvive. Due versioni: GoPro da sola e GoPro ricapitalizzata.

**Risultati secondari.** L'andamento delle quote anno per anno, le motivazioni scritte dagli agenti e le loro note libere ("cos'altro faresti").

**Cosa non è.** Una previsione. La tabella mostra dove una strategia si rompe; ogni risultato è un'ipotesi da verificare con dati reali.

## 2. I giocatori

Tre agenti AI senza nome. Lo smartphone non è un agente: è un'alternativa sempre disponibile che diventa lentamente più attraente.

| Agente | In realtà | Come lo descriviamo all'AI | Obiettivo |
|---|---|---|---|
| Azienda A | GoPro | Leader storico, prezzi alti, vende soprattutto nei negozi, cassa limitata, abbonamento e archivio di contenuti | Cambia con la strategia |
| Azienda B | DJI | Molto grande e liquida, condivide la tecnologia con altre linee di prodotto, prezzi aggressivi | Profitto e quota |
| Azienda C | Insta360 | Specialista di una nicchia tecnica, in crescita e in utile | Profitto e quota |

**Stesso menu per tutti, vantaggi nei numeri.** Tutti e tre gli agenti hanno le stesse leve. Il vantaggio di ciascuno sta nella situazione di partenza, non in una leva riservata: A ha un grande archivio e molti abbonati, B un costo per camera più basso e una R&S più efficiente, C un indice software più alto. Una leva riservata ad A direbbe all'agente che è "speciale" e lo renderebbe riconoscibile. Ogni vantaggio è uno stock costruibile da una leva, quindi chiunque può provare a raggiungere un rivale: si vede se conviene.

**Le descrizioni contengono lo stato, non il comportamento.** Niente frasi come "lancia ogni anno": dicono all'agente cosa fare e rendono la validazione scontata.

## 3. Cosa riceve ogni agente

**Riceve:**
- la propria situazione completa in numeri (cassa, debito, ricavi, costi, abbonati, qualità, novità, marchio rispetto ai rivali);
- tutta la propria storia nella partita: mosse, risultati e motivazioni degli anni precedenti;
- come funziona il mercato, solo in direzione e ordine di grandezza (il prezzo abbassa l'attrattività; qualità, novità e marchio la alzano; i modelli invecchiano in circa due anni), non la formula;
- le condizioni esterne di quest'anno (dazi, prezzo della memoria, blocco, prezzo dei video per l'AI);
- la soglia di cassa sotto cui A fallisce;
- il proprio obiettivo, e che verrà giudicato sulla posizione alla fine dell'anno 5, cassa e quota comprese.

**Delle finanze dei rivali vede solo ciò che è pubblico.** GoPro (quotata negli USA) e Insta360 (quotata in Cina) pubblicano i conti: tutti vedono ricavi, utile, cassa, R&S e marketing dell'anno prima. DJI è privata: i suoi conti li vede solo DJI. Prezzi, lanci e quote dell'anno prima sono visibili a tutti.

**Non riceve:**
- nomi di aziende o prodotti, anni reali, paesi reali: si usano "Anno 0–5" e "Zona 1 (circa un terzo della domanda) / Zona 2";
- la storia 84% → 18% di A: solo le quote degli ultimi 2–3 anni, come numeri;
- l'anno di fine partita: l'azienda continua dopo l'anno 5, così nessuno taglia gli investimenti all'ultimo turno;
- nulla di ciò che lo scenario farà accadere negli anni successivi;
- la narrativa Starman: nella versione ricapitalizzata A riceve solo i fatti (debito zero, cassa, accesso al segmento governativo).

**Importi mascherati.** Ogni importo nel prompt è moltiplicato per una costante nascosta k = 0,62 e indicato in "crediti". Stessa costante per tutti e per tutto, così i rapporti restano veri; il programma lavora in dollari veri. Il test di riconoscimento sceglie tra k = 0,62 e k = 1,37.

**Un solo modello di prompt** per i tre agenti, stessa struttura e lunghezza (circa 1.000–1.500 token), con numeri e obiettivo diversi.

**Test di riconoscimento a gradini.** Prima di ogni fase si chiede al modello, in una conversazione separata, a quali aziende reali somiglino A, B e C. Gradini: (1) categoria reale, niente nomi; (2) anche senza anni e paesi; (3) categoria più vaga. Si tiene il primo gradino che passa. Se nessuno passa, si prosegue e lo si dichiara come limite. Il test si ripete per ogni modello usato.

## 4. Le decisioni degli agenti

Ogni anno ogni agente sceglie un valore per ogni leva, scrive una motivazione di una o due frasi e una nota libera "cos'altro faresti", che viene registrata ma non eseguita.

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
| Creatori professionisti | 599–699 $ | 10% | Qualità; prezzo e smartphone quasi irrilevanti |

Analisi di sensibilità della ripartizione: 50 / 35 / 15.

**Lo smartphone cresce lentamente:** circa +1 punto di quota all'anno nell'uso quotidiano, +0,5 negli appassionati, zero tra i professionisti. Nel 2025 il mercato delle action camera è cresciuto del 61%: la sostituzione è lenta.

**Abbonamenti e archivio, per tutti.** Ogni azienda può avere abbonati (circa 45 $ l'anno, rinnovo 67%, da verificare); A parte con molti, B quasi zero, C pochi. Gli abbonati riempiono l'archivio, che il programma dati vende alle aziende AI (il 50% del prezzo all'azienda).

**Segmento governativo (solo versione ricapitalizzata): una gara sola.** All'inizio del 2027 GoPro partecipa a una gara. La probabilità di vincere parte dal 50% e sale o scende con la qualità tecnologica. Se vince, incassa un ricavo fisso ogni anno fino al 2030; se perde, niente.

**Sopravvivenza.** Se la cassa di GoPro scende sotto una soglia, GoPro fallisce e la partita finisce. DJI e Insta360 non possono fallire.

## 6. Quanto è casuale il mercato

Tre livelli di incertezza, tenuti separati nei risultati:

| Livello | Fonte | Riproducibile? |
|---|---|---|
| Mondi | gli 8 scenari | sì, per costruzione |
| Agenti | il campionamento del modello AI | no |
| Shock di mercato | rumore con seme nel programma | sì, per seme |

Shock: crescita del mercato (±5 punti), esito dei lanci (circa 1 su 5 fallisce), esito della R&S (±25%), prezzi di memoria e video AI (±10% attorno allo scenario), gara governativa.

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

Il 2026 è uguale in tutti gli scenari; i mondi si separano dal 2027. Il prezzo dei video AI nel 2026 è ancora da decidere (proposta: 1,50 $).

## 9. Le strategie di GoPro

Tra una strategia e l'altra cambia solo l'obiettivo dato ad A.

- **Status quo:** restare un'azienda di camere per tutti.
- **Guerra di prezzo:** riprendere quote contro DJI.
- **Salire di fascia:** professionisti e cinema, meno camere, più care.
- **Prima i dati:** l'archivio è il business, le camere servono a riempirlo.

Ognuna si gioca **da sola** (cassa e debito di fine 2025: il controfattuale) e **ricapitalizzata** (debito zero, più cassa, accesso al segmento governativo: lo scenario di riferimento se la fusione Starman si chiude). Starman non è una quinta strategia: cambia la cassa e il mercato accessibile, non solo l'obiettivo.

## 10. Fasi

| # | Fase | Cosa si fa | Modello |
|---|---|---|---|
| 0 | Dati | bilanci, quote, prezzi; costruzione della vista filtrata di ogni agente | — |
| 1 | Prova del programma | il programma gira da capo a fondo, risposte lette e registrate | Qwen in locale (gratis, riproducibile) |
| 2 | Riconoscimento | scala a gradini × modelli candidati × k | candidati |
| 3 | Sonde di comportamento | una chiamata ciascuna: cassa vicina alla soglia, blocco tolto, formato | candidati |
| 4 | Taratura | pesi tarati sulle mosse vere 2023–2024 | — |
| 5 | Validazione | il programma deve prevedere il 2025; poi gli agenti rigiocano 2023–2025 | modello principale |
| 6 | Casella pilota | 30 partite: token e costi reali | modello principale |
| 7 | Esperimenti | 1.920 partite, 2026–2030 | modello principale |
| 8 | Sensibilità e stabilità | vedi §11 | principale + secondo |
| 9 | Grafici | Dashboard, Motion, vista di gioco | — |

Ogni fase si chiude prima della successiva. Se un test fallisce si rivede il programma o il prompt, si ripete e si annota ogni tentativo.

**Test del programma:** con i pesi tarati sul 2023–2024 e le mosse vere del 2025, le quote simulate di fine 2025 devono stare entro 5 punti da quelle reali (18% GoPro, 66% DJI, 13% Insta360).
**Test degli agenti:** liberi da fine 2022, 30 volte: GoPro perde la leadership entro il 2025 in più di metà delle partite, e DJI e Insta360 lanciano almeno un modello l'anno a prezzi più bassi di GoPro.

## 11. Ripetizioni, sensibilità e stabilità

**30 partite per casella:** a 50% di sopravvivenza il margine è circa ±18 punti; differenze sotto i 20 punti non si commentano.

**Analisi di sensibilità** (una ipotesi alla volta, su "status quo" e "prima i dati", scenario migliore e peggiore):
- soglia di fallimento ×0,5 e ×1,5;
- costo base di una camera −20% e +20%;
- quota USA della domanda 25% e 40%;
- crescita del mercato 0% e 20%;
- ripartizione dei segmenti 50/35/15;
- sensibilità al prezzo dei professionisti;
- gara governativa sempre vinta / sempre persa;
- leve forzate per A: programma di scala al massimo, quota software al massimo, entrambe a zero. Misura se conviene a GoPro entrare nei punti di forza dei rivali; i rivali restano liberi di reagire.

**Stabilità del modello:** "status quo" negli scenari estremi rigiocato con un secondo modello, scelto più avanti. Il programma ha un solo punto di chiamata all'AI, quindi cambiare modello è una riga di configurazione.

## 12. Costi

Circa 51.000 chiamate in tutto (28.800 esperimenti, circa 18.000 sensibilità, il resto test). Costo stimato con l'API Batch (−50%): circa 25 $ con Haiku 5.5, 530 $ con Sonnet 5.5, 1.070 $ con Opus 5.5 (listino del 3 novembre 2026). Il Batch funziona perché il programma gioca anno per anno su tutte le partite insieme: 5 lotti di circa 5.800 richieste. La casella pilota sostituisce queste stime con numeri misurati. Si paga con l'API (non con l'abbonamento).

## 13. Struttura del progetto

```
spec/        spec.md (questo), assumptions.md (formule e ipotesi)
config/      params, segmenti, scenari, strategie, modello in uso
prompts/     un solo modello di prompt; domanda del test di riconoscimento
data/        fonti grezze con nota; stato iniziale filtrato e mascherato
sim/         engine.py (regole), demand.py (3 segmenti), agents.py (unico punto di chiamata all'AI), run.py (fasi)
analysis/    tabelle, margini di errore, CSV per i grafici
tests/       quote che sommano a 1, determinismo, limiti, conti di cassa
results/     una cartella per corsa (fuori da git): decisioni, anni, partite, meta.json
mock/        dati finti e prototipi dei grafici
```

Ogni risposta del modello si salva su disco con l'impronta della richiesta esatta: un crash o una nuova analisi non pagano due volte. `meta.json` registra modello, livello di effort, commit, impronta dei prompt e semi. Le chiavi API stanno in un file `.env` fuori da git.

## 14. Cosa registrare e come presentarlo

**Registrare:** ogni decisione (partita, anno, agente, leve, motivazione, nota libera, correzioni); ogni anno di ogni partita (stato, quote per segmento e zona, unità, ricavi, costi, profitto, cassa); ogni partita (strategia, versione, scenario, esito, anno del fallimento, esito della gara); l'intero studio (modello, impostazioni, prompt completi, risposte al test di riconoscimento). I CSV finali hanno le stesse colonne di `mock/mock_games.csv` e `mock/mock_paths.csv`, così i grafici funzionano senza modifiche.

**Grafici** (prototipi su dati finti, privati):
- Dashboard dei risultati: https://claude.ai/artifact/98RKyD7UQ5sEkaj53srFGG
- Spiegazione animata (Motion): https://claude.ai/artifact/CVDcMa6wJCjtn3w6QZcrQE
- Vista di gioco "Survive 2030": https://claude.ai/artifact/AYs6h8dMVvXRRzK6AxVeF7

**Cosa si potrà dire:**
1. quale strategia è robusta, cioè sopravvive nella maggior parte dei mondi;
2. quale è fragile, e a quale incertezza;
3. quanto vale Starman per ciascuna strategia;
4. quale segnale del mondo reale tenere d'occhio;
5. se GoPro può tenere ciascun segmento;
6. come reagiscono i rivali a ogni strategia;
7. a che prezzo dei video AI i dati ripagano;
8. quanto della sopravvivenza dipende dalla gara governativa;
9. dove il modello è troppo stretto, dalle note libere;
10. se l'agente A batte la GoPro vera.

**Limiti da dichiarare:** ipotesi, non prove; le motivazioni non spiegano davvero le decisioni; gli agenti sono più razionali dei manager reali; il programma semplifica (tre aziende, due zone, tre segmenti); i consumatori non sono agenti.

## 15. Decisioni ancora aperte

1. Prezzo dei video AI nel 2026 (proposta 1,50 $).
2. Dazi: un'aliquota sola o una per azienda.
3. Margine dei rivenditori: uno solo o più alto per A.
4. Licenze dei video: esclusive (vendute una volta) o rivendibili.
5. Fallimento: un anno sotto la soglia o due di fila.
6. B e C possono andare in cassa negativa (proposta: sì).
7. Debito di A alla scadenza: fallimento o rifinanziamento a tasso più alto.
8. Modello principale e secondo modello, dopo le sonde.
9. Dati da trovare: quote 2023 e 2024 dalla stessa fonte; bilanci di GoPro e Insta360; abbonati, prezzo e rinnovo dell'abbonamento GoPro.

## Fonti

- Tranchero M., Brenninkmeijer C.-F., Murugan A., Nagaraj A. (2026), "Simulating strategic interactions with AI agents", Strategic Management Journal, 47, 2932–2958.
- 36Kr sul report Jiqian Consulting: eu.36kr.com/en/p/3636212201899268
- ChannelLife, dati IDC 2025: channellife.com.au/story/global-handheld-smart-camera-shipments-jump-83-in-2025
- DroneXL, accordo GoPro–Starman Optical: dronexl.co/2026/09/02/gopro-starman-optical-merger-defense-pivot
