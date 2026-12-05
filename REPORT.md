# Zgjidhja heuristike për Trigger Arc TSP

**Lënda:** Dizajni dhe Analiza e Algoritmeve  
**Studentja:** Pranvera Gashi  
**Data:** 5 dhjetor 2026  
**Kodi:** https://github.com/Pranvera08/Pranvera-Gashi-The-Trigger-Arc-TSP  
**Notebook-u në Kaggle:** https://www.kaggle.com/code/pranveragashi18/trigger-arc-tsp-sa-grasp-ils-1

## Përmbledhje

Ky projekt trajton Trigger Arc Travelling Salesman Problem (TA-TSP). Është një variant i problemit të shitësit udhëtues, ku kalimi nëpër një hark mund ta ndryshojë koston e një harku tjetër që kalohet më vonë. Problemi është paraqitur në konkursin MESS 2024 (Catania).

U implementuan në Python tre algoritme metaheuristike: **Simulated Annealing (SA)**, **GRASP** dhe **Iterated Local Search (ILS)**. Ato ndajnë të njëjtin funksion të kostos, të njëjtat lëvizje dhe të njëjtin kërkim lokal. Ciklet më të rënda (vlerësimi i kostos, kërkimi lokal dhe cikli i SA-së) u shkruan edhe në **C**, me të njëjtën logjikë, dhe thirren nga Python-i. Algoritmet u testuan në të dy grupet e instancave të konkursit: **21 instanca të grupit të parë** (grafe të dendura, 20–60 nyje) dhe **34 instanca të grupit të dytë** (grafe të rralla, 18–142 nyje), gjithsej 55 instanca. Çdo algoritëm u ekzekutua me 5 seed-e dhe 60 sekonda për provë, në Kaggle (4 bërthama CPU), gjithsej 825 prova.

Rezultati kryesor: **ILS ishte algoritmi më i mirë**. Ai pati mesataren më të ulët në 31 nga 52 instancat unike (10 nga 18 në grupin e parë dhe 21 nga 34 në të dytin), gap-in mesatar 0.23% dhe median 0.08% ndaj zgjidhjes më të mirë të njohur. SA dhe GRASP dolën afër njëri-tjetrit (gap mesatar 0.62% dhe 0.59%): SA ishte më e mirë në grafet e rralla, GRASP-i më i qëndrueshëm dhe pak më i mirë në grafet e dendura. Testet Friedman dhe Wilcoxon tregojnë që epërsia e ILS-it është statistikisht e rëndësishme, ndërsa dallimi mes SA-së dhe GRASP-it në total nuk është.

Tri ide të zhvilluara gjatë projektit patën ndikimin më të madh:
1. **Ndërtimi me rregullin e Warnsdorff-it dhe prerje** për grafet e rralla, pa të cilin metoda e parë nuk gjente cikël në 31 nga 34 instancat e grupit të dytë.
2. **Pikënisja greedy për SA dhe ILS**, që i llogarit trigger-at që në ndërtim. Te `grf111`, `grf113`, `grf133` gap-i i ILS-it ra nga 4–7% në nën 0.4%.
3. **Pjesa në C.** Me të njëjtën logjikë, vlerësimi i kostos u bë 52–189 herë më i shpejtë. ILS-i bën rreth 20 herë më shumë iteracione në 60 s, dhe gap-i i tij ra nga 0.90% në 0.23% (te grupi i parë nga 2.10% në 0.42%).

Krahasuar me versionin e parë të projektit (vetëm SA), kostoja më e mirë u përmirësua në 12 nga 18 instancat e grupit të parë, deri në 9.72%. Me post-optimizim (ILS i nisur nga zgjidhja më e mirë e njohur), u gjetën rekorde edhe më të mira se provat me 60 s në 15 instanca.

Për të vlerësuar cilësinë e zgjidhjeve u implementua edhe një **metodë ekzakte (Branch and Bound)**. Ajo e gjeti dhe e provoi **optimumin në 7 instanca të vogla**, dhe në të 7 rastet zgjidhja më e mirë e njohur është pikërisht optimumi. Korrektësia e kodit kontrollohet me **teste automatike**, dhe kompleksiteti i funksionit të kostos u mat edhe empirikisht.

## 1. Përshkrimi i problemit

Jepet një graf i drejtuar G = (V, A), me nyjën 0 si depo. Kërkohet një **cikël Hamiltonian** që nis te nyja 0, viziton çdo nyje saktësisht një herë dhe kthehet në 0.

Çdo hark a ka koston bazë c(a). Përveç kësaj, jepen marrëdhënie trigger r = (t, a, c'): nëse harku **t** (trigger-i) kalohet para harkut **a** (objektivi), kostoja e a bëhet c'. Rregullat janë:

1. Vlen vetëm **trigger-i i fundit** i kaluar para harkut a. Ai e fshin efektin e trigger-ave të mëparshëm.
2. Një trigger që kalohet **pas** harkut a nuk ka efekt.
3. Nëse asnjë trigger i a nuk është kaluar, merret kostoja bazë c(a).

Qëllimi është të minimizohet shuma e kostove të harqeve në cikël. Kostoja nuk varet vetëm nga cilat harqe zgjidhen, por edhe nga **rendi** i tyre. Për më tepër, grafi nuk është i plotë, prandaj jo çdo renditje e nyjeve jep cikël të vlefshëm.

## 2. Pse nuk përdoren metodat ekzakte

- **Brute force:** ka (n − 1)! rrugë. Për n = 20 kjo është rreth 1.2·10¹⁷, dhe për n = 60 numri është i paimagjinueshëm. Metoda vlen vetëm për instanca shumë të vogla.
- **Programimi dinamik (Held–Karp):** te TSP-ja klasike gjendja (bashkësia e nyjeve të vizituara, nyja e fundit) mjafton dhe jep O(n²·2ⁿ). Te TA-TSP kjo **nuk mjafton**, sepse kostoja e harqeve të ardhshëm varet nga cilat harqe janë kaluar dhe me çfarë rendi, pra nga trigger-i i fundit për çdo objektiv. Dy rrugë me të njëjtat nyje dhe të njëjtën nyje të fundit mund të kenë kosto të ndryshme për pjesën që mbetet. Gjendja duhet ta përmbajë edhe historinë e trigger-ave, dhe numri i gjendjeve rritet shumë.
- **Branch and Bound dhe ILP:** autorët e problemit kanë dhënë një model ILP (Cerrone et al.). Me miliona marrëdhënie (p.sh. `grf15` ka 4.5 milionë), modeli bëhet shumë i madh. Përveç kësaj, kufijtë e poshtëm janë të dobët, sepse trigger-at mund ta ulin koston më vonë.

Për këto arsye u zgjodhën metaheuristika, të cilat japin zgjidhje të mira brenda një kohe të kufizuar, pa garanci optimumi. Megjithatë, për instancat e vogla u implementua edhe një Branch and Bound, që të shihet sa larg optimumit janë metaheuristikat (seksioni 6.9).

## 3. Përfaqësimi dhe llogaritja e kostos

**Zgjidhja** paraqitet si permutacion i nyjeve: `[0, v1, …, v(n−1), 0]`.

**Tabela e trigger-ave.** Gjatë leximit ndërtohet një tabelë kompakte me m × m qeliza (`array` me numra dhjetorë): qeliza `t·m + a` mban koston e re të harkut a kur trigger-i është t, ose NaN kur nuk ka marrëdhënie. Kështu kërkimi i një marrëdhënieje bëhet në O(1), edhe për instancat me miliona marrëdhënie.

**Vlerësimi.** Për çdo hark në pozitën p, kërkohet prapa nëpër harqet 0 … p−1 dhe merret trigger-i i parë që gjendet, pra ai që është kaluar i fundit. Nëse nuk ka, merret kostoja bazë.

Dy optimizime e bëjnë vlerësimin më të shpejtë gjatë kërkimit:

1. **Vlerësim i pjesshëm.** Nëse rruga kandidate ndryshon vetëm nga harku s e tutje, harqet 0 … s−1 kanë të njëjtët paraardhës, pra edhe të njëjtën kosto. Ruhet shuma e tyre (prefiksi) dhe rillogariten vetëm harqet nga s e tutje.
2. **Ndërprerje e hershme.** Të gjitha kostot në instanca janë ≥ 0, prandaj shuma vetëm rritet. Sapo shuma e pjesshme e kalon kufirin (kostoja aktuale te kërkimi lokal, ose pragu i pranimit te SA), kandidati refuzohet pa e mbaruar llogaritjen.

Çdo zgjidhje përfundimtare kontrollohet me një vlerësim të plotë: cikël Hamiltonian, harqe që ekzistojnë, kosto e rillogaritur. Pas eksperimenteve, zgjidhjet u verifikuan edhe me një vlerësues të pavarur me qasje tjetër (fjalor i trigger-ave aktivë gjatë kalimit). Të 159 zgjidhjet e algoritmeve dhe 53 rekordet e post-optimizimit që mund të kontrollohen përputhen saktësisht. `grf15`/`grf16` nuk janë në repo, prandaj atyre iu kontrollua vetëm vlefshmëria e ciklit.

**Pjesa në C.** Profilimi tregoi se pothuajse e gjithë koha shkon te vlerësimi i kostos brenda kërkimit lokal dhe te cikli i SA-së. Prandaj këto tri pjesë u shkruan edhe në C (`src/shpejt.c`), me të njëjtën logjikë, të njëjtat lëvizje dhe të njëjtat rregulla pranimi si në Python. Python-i e kompilon skedarin vetë herën e parë (`gcc -O3`) dhe e thërret me `ctypes` (`src/shpejt.py`), duke ia dhënë direkt tabelën e trigger-ave pa e kopjuar. Algoritmet (ndërtimi, GRASP-i, perturbimi i ILS-it, post-optimizimi) mbeten në Python. Nëse nuk ka kompajler (p.sh. në Windows pa gcc), programi përdor automatikisht versionin në Python dhe jep rezultate të njëjta në cilësi, por më ngadalë. `main.py` shkruan në fillim cili version po përdoret. Rezultatet e seksionit 6 janë me pjesën në C; ato të versionit në Python ruhen te `results/versioni_python/` për krahasim (seksioni 6.7).

**Testet automatike** (`tests/test_projekti.py`, ekzekutohen me `python -m unittest discover -s tests -v`) kontrollojnë:
- funksionin e kostos kundrejt një vlerësuesi të dytë, të shkruar ndryshe, në rrugë të rastit në 5 instanca;
- që vlerësimi i pjesshëm jep të njëjtën kosto si vlerësimi i plotë;
- që backtracking-u, ndërtimi me Warnsdorff dhe ndërtimi i GRASP-it japin cikle të vlefshme, edhe në grafet e rralla;
- që pikënisja greedy e SA-së dhe ILS-it është e vlefshme dhe jo më e shtrenjtë se rruga e backtracking-ut;
- që të tre algoritmet kthejnë rrugë të vlefshme me kosto të saktë dhe jo më të keqe se pikënisja;
- që Branch and Bound jep të njëjtin optimum si provimi i të gjitha permutacioneve (`demo`) dhe optimumin e njohur te `grf101`;
- që pjesa në C jep saktësisht të njëjtën kosto si Python-i dhe që kërkimi lokal në C kthen rrugë të vlefshme (këto dy teste kapërcehen kur nuk ka gcc).

## 4. Algoritmet

### 4.1 Ndërtimi fillestar me kthim pas (backtracking)

Ndërtimi nis te nyja 0 dhe në çdo hap provon fillimisht harqet me kosto bazë më të ulët. Nëse rruga ngec (nuk ka vazhdim ose kthim te 0), algoritmi kthehet prapa dhe provon harkun tjetër. Implementimi është me stivë (pa rekursion) dhe ka kufi prej 1 000 000 hapash. Në versionin përfundimtar kjo rrugë përdoret vetëm si rezervë (shih 4.2).

**Grafet e rralla (grupi i dytë).** Në grafet ku çdo nyje ka vetëm 5–11 harqe dalëse, ky kërkim nuk gjeti cikël në 31 nga 34 instancat. Prandaj, kur metoda e parë dështon, përdoret një kërkim i dytë me dy përmirësime:

1. **Rregulli i Warnsdorff-it:** fillimisht provohet fqinji me më pak vazhdime të lira, me koston bazë si kriter të dytë. Nyjet "e vështira" vizitohen sa kanë ende rrugë.
2. **Prerja:** një degë braktiset menjëherë nëse ndonjë nyje e pavizituar nuk ka më asnjë hyrje ose dalje të mundshme, ose nëse nuk ka mbetur asnjë nyje e pavizituar me hark kthimi te 0.

Me këtë kërkim u gjet cikël në të 55 instancat, për më pak se 0.5 s. Për grupin e parë rruga mbetet e njëjtë, sepse kërkimi i dytë përdoret vetëm kur i pari dështon.

### 4.2 Pikënisja greedy për SA dhe ILS

Backtracking-u i zgjedh harqet vetëm sipas kostos bazë dhe nuk i sheh trigger-at. Në versionin e parë të eksperimenteve kjo rrugë ishte pikënisja e SA-së dhe e ILS-it, dhe te tri instanca të grupit të dytë (`grf111`, `grf113`, `grf133`) të dy algoritmet mbetën 4–9% larg më të mirës, sepse nuk arrinin të dilnin nga zona e asaj rruge (seksioni 6.6).

Prandaj pikënisja u ndryshua (`nderto_pikenisjen` te `src/ndertimi.py`). Bëhen 50 ndërtime greedy me kosto të vërtetë, njësoj si faza e parë e GRASP-it (4.5): i pari me α = 0 (greedy i pastër), të tjerët me α ∈ [0, 0.1]. Merret rruga më e lirë. Nëse në graf të rrallë asnjë ndërtim nuk ka sukses, provohet me prerjen e mësipërme, dhe vetëm në fund me backtracking. Seed-i i ndërtimit është fiks, kështu që të 5 provat e një algoritmi nisin nga e njëjta rrugë dhe dallojnë vetëm në kërkim. Ndërtimi zgjat më së shumti rreth 1.5 s (`grf134`) dhe bëhet para fillimit të kohës prej 60 s.

### 4.3 Lëvizjet dhe kërkimi lokal

- **Insertion i segmentit:** hiqet një segment me 1 … L nyje dhe futet në një pozitë tjetër. Kjo është lëvizje **3-opt që e ruan drejtimin**. Në graf të orientuar kjo ka rëndësi, sepse 2-opt klasik e kthen mbrapsht një segment dhe i ndryshon harqet.
- **Swap:** ndërrohen vendet e dy nyjeve.
- Para vlerësimit kontrollohet që harqet e reja ekzistojnë, dhe lëvizjet e pavlefshme hidhen menjëherë.

**Kërkimi lokal** (first-improvement) provon të gjitha insertion-et dhe swap-et në rend të rastit, e pranon përmirësimin e parë dhe përsërit derisa asnjë lëvizje të mos e përmirësojë rrugën (optimum lokal).

Gjatë zhvillimit vërejtëm se zgjidhjet e versionit të parë të SA-së (segmente 1–3) ishin optimume lokale për lagjen me segmente të shkurtra. Me segmente të çfarëdo gjatësie, disa prej tyre u përmirësuan menjëherë (p.sh. `grf8` nga 55.83 në 53.94). Prandaj algoritmet e reja përdorin segmente më të gjata.

### 4.4 Simulated Annealing (SA)

SA nis nga pikënisja greedy (4.2). Në çdo iteracion bëhet një lëvizje e rastit (70% insertion me segment deri në n/2 nyje, 30% swap). Një kandidat më i keq me ndryshim Δ pranohet me probabilitet e^(−Δ/T). Temperatura ulet në mënyrë eksponenciale me kohën, nga 0.5 deri në 0.001 herë kostoja mesatare e një harku. Nëse nuk ka përmirësim pas 20 000 iteracioneve, kërkimi rinis nga zgjidhja më e mirë.

Pranimi implementohet në mënyrë ekuivalente: numri u ~ U(0,1) zgjidhet para vlerësimit, dhe kandidati pranohet nëse Δ ≤ −T·ln(u). Kështu kufiri dihet që më parë dhe vlerësimi mund të ndërpritet herët.

### 4.5 GRASP

GRASP (Greedy Randomized Adaptive Search Procedure) përsërit dy faza sa ka kohë:

1. **Ndërtimi greedy i rastësishëm.** Nga nyja aktuale llogaritet kostoja e çdo harku kandidat **me trigger-at e prefiksit**. Meqë prefiksi është tashmë i fiksuar, kjo kosto është e saktë, ndryshe nga backtracking-u që i sheh vetëm kostot bazë. Ndërtohet lista e kandidatëve të kufizuar (RCL): kandidatët me kosto ≤ c_min + α·(c_max − c_min). Prej saj zgjidhet rastësisht një kandidat. Parametri α zgjidhet rastësisht në [0, 0.3] në çdo iteracion. Nëse ndërtimi ngec, rruga hidhet dhe fillohet një e re.
2. **Kërkimi lokal** me segmente deri në n/4 nyje, që të ketë më shumë iteracione.

Iteracionet janë të pavarura nga njëra-tjetra, dhe ruhet zgjidhja më e mirë.

**Në grafe të rralla** ndërtimi greedy i rastësishëm ngec pothuajse gjithmonë: te instancat me 58+ nyje të grupit të dytë nuk u ndërtua asnjë rrugë e vlefshme. Prandaj, nëse ndërtimi dështon 200 herë rresht pa asnjë sukses, GRASP-i kalon në një ndërtim me kthim pas të kufizuar dhe me prerjen e mësipërme. RCL-ja sipas kostos ndërtohet brenda fqinjëve me shkallë minimale të Warnsdorff-it (ose +1), kështu që zgjedhja mbetet greedy e rastësishme, por shmang rrugët pa dalje. Me këtë ndërtim, mbi 90% e ndërtimeve kanë sukses edhe te `grf134` (142 nyje).

### 4.6 Iterated Local Search (ILS)

1. Nga pikënisja greedy (4.2) bëhet kërkim lokal me lagjen e plotë (segmente të çfarëdo gjatësie).
2. Sa ka kohë: zgjidhja më e mirë perturbohet me 3 lëvizje insertion të rastit, bëhet prapë kërkim lokal, dhe rezultati ruhet nëse është më i mirë.

Perturbimi duhet të jetë mjaft i fortë për ta nxjerrë rrugën nga optimumi lokal, por jo aq sa të humbë gjithë strukturën e mirë.

## 5. Analiza e kompleksitetit

Shënimet: n = numri i nyjeve, m = numri i harqeve, r = numri i marrëdhënieve trigger, L = gjatësia maksimale e segmentit, Δ = shkalla maksimale dalëse e një nyjeje.

| Pjesa | Koha | Memoria |
|---|---|---|
| Leximi dhe tabela e trigger-ave | O(m² + r) | O(m²) |
| Vlerësimi i një rruge (rasti më i keq) | O(n²) | O(n) |
| Një iteracion i SA-së | O(n²) | O(n) |
| Ndërtimi i GRASP-it | O(n² · Δ) | O(n) |
| Pikënisja greedy (P = 50 ndërtime) | O(P · n² · Δ) | O(n) |
| Një kalim i kërkimit lokal | O(n² · L) lëvizje × O(n²) = O(n⁴ · L) | O(n) |
| Backtracking | eksponenciale në rastin më të keq (e kufizuar në 10⁶ hapa) | O(n) |
| Kontrolli i prerjes (Warnsdorff) për një hap | O(n · Δ) | O(n) |
| Ndërtimi me Warnsdorff dhe prerje | O(K · n · Δ) për K hapa kërkimi | O(n) |
| Branch and Bound (seksioni 6.9) | O(Δⁿ) në rastin më të keq; kufiri i poshtëm O(1) për nyje | O(n + m²) |

Vlerësimi është O(n²) sepse për çdo hark kërkohet prapa nëpër prefiks. Në praktikë është shumë më i shpejtë: kërkimi ndalet te trigger-i i parë që gjendet, vlerësimi i pjesshëm i kapërcen harqet e pandryshuara, dhe ndërprerja e hershme i hedh kandidatët e këqij. Tabela O(m²) është e përballueshme për instancat e konkursit (m ≤ 2 700 në grupin e parë dhe m ≤ 1 562 në të dytin, rreth 58 MB në rastin më të madh) dhe jep qasje O(1) në marrëdhënie.

Kostoja e lartë e një kalimi të kërkimit lokal shpjegon pse GRASP-i dhe ILS-i bëjnë shumë më pak iteracione se SA-ja (seksioni 6.5), por secili iteracion i tyre është shumë më "i zgjuar".

**Matja empirike.** Për ta kontrolluar analizën në praktikë, u mat koha mesatare e një vlerësimi të plotë të kostos në 50 instanca (`src/kompleksiteti.py`, në rrugë të rastit), një herë në Python dhe një herë në C. Në Python koha shkon nga 0.005 ms deri në 0.12 ms (n = 142), në C nga 0.00004 ms deri në 0.002 ms. Në shkallë log-log pikat bien afër një drejtëze: koha rritet përafërsisht si **n^1.40** në Python dhe **n^1.68** në C.

![Kompleksiteti empirik](docs/figurat/kompleksiteti.png)

Të dy eksponentët janë nën 2 të rastit më të keq, siç pritej: kërkimi prapa ndalet sapo gjendet trigger-i i parë, dhe për shumë harqe ai gjendet shpejt. Rasti më i keq O(n²) ndodh vetëm kur një hark nuk ka asnjë trigger në prefiks dhe kërkimi shkon deri në fillim. Në Python eksponenti del më i ulët, sepse çdo hark ka edhe një kosto fikse të interpretuesit që nuk varet nga n; në C kjo kosto mungon, prandaj duket më qartë pjesa O(n²). Pjesa në C është **52–189 herë më e shpejtë** (mediana 80 herë). Shpërndarja rreth drejtëzës vjen nga dendësia e ndryshme e trigger-ave: p.sh. `grf9` dhe `grf10` (rreth 900 000 marrëdhënie) vlerësohen 2–3 herë më shpejt se `grf7` dhe `grf8` (rreth 47 000) në Python dhe rreth 6 herë në C, edhe pse kanë të njëjtin n = 40, sepse trigger-i gjendet më afër. `grf15` dhe `grf16` nuk u matën, sepse nuk janë në repo.

## 6. Eksperimentet dhe rezultatet

### 6.1 Instancat

Instancat janë marrë nga faqja e konkursit MESS 2024 (faqja *Info*), ku publikohen në dy grupe.

**Grupi i parë (21 instanca, grafe të dendura):**

| Instanca | Nyje | Harqe | Marrëdhënie trigger | Kopje e |
|---|---:|---:|---:|---|
| `grf1` | 20 | 300 | 5 651 | — |
| `grf2` | 20 | 300 | 5 708 | — |
| `grf3` | 20 | 300 | 55 306 | — |
| `grf4` | 20 | 300 | 58 208 | — |
| `grf5` | 20 | 200 | 1 880 | — |
| `grf6` | 20 | 200 | 1 732 | — |
| `grf7` | 40 | 1 200 | 47 777 | — |
| `grf8` | 40 | 1 200 | 47 281 | — |
| `grf9` | 40 | 1 200 | 909 054 | — |
| `grf10` | 40 | 1 200 | 881 876 | — |
| `grf11` | 40 | 800 | 15 490 | — |
| `grf12` | 40 | 800 | 15 650 | — |
| `grf13` | 60 | 2 700 | 162 514 | — |
| `grf14` | 60 | 2 700 | 160 095 | — |
| `grf15` | 60 | 2 700 | 4 527 944 | — |
| `grf16` | 60 | 2 700 | 4 478 927 | — |
| `grf17` | 60 | 1 800 | 53 313 | — |
| `grf18` | 60 | 1 800 | 53 472 | — |
| `grf19` | 20 | 300 | 5 708 | `grf2` |
| `grf20` | 40 | 1 200 | 47 281 | `grf8` |
| `grf21` | 60 | 2 700 | 160 095 | `grf14` |

`grf19`, `grf20` dhe `grf21` janë kopje identike (bajt për bajt) të `grf2`, `grf8` dhe `grf14`. U ekzekutuan për plotësi, por në statistikat përmbledhëse (fitore, gap) numërohen vetëm **18 instancat unike** `grf1`–`grf18`.

**Grupi i dytë (34 instanca, grafe të rralla):** `grf101`–`grf134`, me 18–142 nyje, 90–1 562 harqe dhe deri në 208 020 marrëdhënie trigger. Çdo nyje ka vetëm 5–11 harqe dalëse, ndërsa në grupin e parë ka 10–45. Asnjë instancë e grupit të dytë nuk është kopje. Madhësitë e secilës janë në tabelën e seksionit 6.4.

### 6.2 Kushtet e eksperimentit

- **Kompjuteri:** Kaggle Notebook, CPU me 4 bërthama. Të gjitha 825 provat përfundimtare u bënë në një ekzekutim të vetëm të notebook-ut, me pjesën në C aktive.
- **Koha:** **60 sekonda** për çdo provë, e njëjtë për të tria algoritmet. Kufiri është kohor, jo me numër iteracionesh.
- **Seed-et:** 1, 2, 3, 4, 5 për çdo algoritëm dhe instancë.
- **Gjithsej:** (21 + 34) instanca × 3 algoritme × 5 seed-e = **825 prova**, 4 paralelisht.
- **Ekzekutimi:** `python src/main.py te_gjitha --koha 60 --procese 4`, nga notebook-u në Kaggle.
- **Gap-i** i një prove është sa përqind është kostoja e saj mbi **zgjidhjen më të mirë të njohur** për atë instancë, pra rekordin pas post-optimizimit (seksioni 7). Për 7 instanca rekordi është optimumi i provuar (seksioni 6.9).

### 6.3 Rezultatet: grupi i parë

Kostoja më e mirë dhe mesatarja nga 5 seed-et. Me të trasha është vlera më e mirë e rreshtit, veç për kolonat "më e mira" dhe veç për "mesatarja".

| Instanca | SA më e mira | SA mesatarja | GRASP më e mira | GRASP mesatarja | ILS më e mira | ILS mesatarja |
|---|---:|---:|---:|---:|---:|---:|
| `grf1` | **101.13** | **101.13** | **101.13** | **101.13** | **101.13** | **101.13** |
| `grf2` | **44.53** | **44.53** | **44.53** | **44.53** | **44.53** | **44.53** |
| `grf3` | **98.35** | **98.35** | **98.35** | **98.35** | **98.35** | **98.35** |
| `grf4` | **38.59** | **38.59** | **38.59** | **38.59** | **38.59** | **38.59** |
| `grf5` | **113.17** | **113.17** | **113.17** | **113.17** | **113.17** | **113.17** |
| `grf6` | **49.93** | **49.93** | **49.93** | **49.93** | **49.93** | **49.93** |
| `grf7` | 193.26 | 195.66 | 194.65 | 194.95 | **190.37** | **191.63** |
| `grf8` | **52.88** | 53.20 | **52.88** | **52.88** | **52.88** | **52.88** |
| `grf9` | 186.15 | 186.89 | 185.34 | 186.13 | **183.05** | **184.00** |
| `grf10` | **55.88** | 56.67 | **55.88** | **55.88** | **55.88** | **55.88** |
| `grf11` | **203.92** | 205.49 | 206.03 | 206.54 | 204.01 | **204.78** |
| `grf12` | **62.36** | 62.49 | **62.36** | 62.53 | **62.36** | **62.36** |
| `grf13` | 291.04 | 291.66 | 290.22 | 291.13 | **287.17** | **288.42** |
| `grf14` | 63.69 | 64.06 | 61.53 | 62.80 | **61.39** | **62.24** |
| `grf15` | 276.33 | 277.77 | 273.94 | 275.11 | **270.60** | **271.30** |
| `grf16` | 69.12 | 69.94 | 69.94 | 70.23 | **69.10** | **69.12** |
| `grf17` | 295.63 | 297.55 | 297.78 | 299.69 | **291.90** | **294.05** |
| `grf18` | 79.39 | 81.71 | 80.55 | 81.44 | **78.65** | **79.34** |
| `grf19` | **44.53** | **44.53** | **44.53** | **44.53** | **44.53** | **44.53** |
| `grf20` | **52.88** | 53.21 | **52.88** | **52.88** | **52.88** | 52.90 |
| `grf21` | 63.70 | 64.01 | 61.53 | 62.83 | **61.39** | **62.29** |

![Gap-i mesatar, grupi i parë](docs/figurat/gap_grupi1.png)

**Përmbledhje për 18 instancat unike:**

| | SA | GRASP | ILS |
|---|---:|---:|---:|
| Fitore sipas mesatares | 0 | 0 | **10** |
| Fitore sipas më të mirës | 1 | 0 | **8** |
| Gap-i mesatar ndaj zgjidhjes më të mirë të njohur | 1.43% | 1.17% | **0.42%** |
| Gap-i median | 1.01% | 0.69% | **0.00%** |
| Gap-i maksimal | 6.76% | 5.06% | **2.41%** |
| Provat që arritën zgjidhjen më të mirë të njohur | 38.9% | 47.8% | **54.4%** |
| Devijimi standard mesatar nga seed-et | 0.702 | **0.351** | 0.474 |

Në 8 instanca ka barazim sipas mesatares (`grf1`–`grf6`, `grf8`, `grf10`) dhe në 9 sipas më të mirës. Te instancat e vogla (n = 20) të tria e gjejnë të njëjtën kosto në çdo provë. ILS-i ka mesataren më të mirë në të 10 instancat e tjera, dhe gap-i i tij median është 0.00%: në më shumë se gjysmën e provave e arrin rekordin.

### 6.4 Rezultatet: grupi i dytë

Kostoja më e mirë dhe mesatarja nga 5 seed-et, me 60 s për provë. Me të trasha është vlera më e mirë e rreshtit, veç për "më e mira" dhe veç për "mesatarja".

| Instanca | n | Harqe | Marrëdhënie | SA më e mira | SA mesatarja | GRASP më e mira | GRASP mesatarja | ILS më e mira | ILS mesatarja |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `grf101` | 18 | 90 | 1 144 | **16.96** | **16.96** | 16.97 | 16.97 | 16.97 | 16.97 |
| `grf102` | 22 | 132 | 2 135 | **20.49** | 20.51 | **20.49** | **20.49** | 20.51 | 20.51 |
| `grf103` | 22 | 110 | 1 824 | 20.67 | 20.67 | **20.54** | **20.54** | 20.67 | 20.67 |
| `grf104` | 27 | 162 | 3 410 | **25.12** | **25.12** | **25.12** | 25.13 | 25.14 | 25.14 |
| `grf105` | 26 | 130 | 2 664 | **24.26** | **24.26** | **24.26** | **24.26** | **24.26** | **24.26** |
| `grf106` | 32 | 192 | 4 985 | **29.57** | **29.57** | **29.57** | 29.60 | **29.57** | 29.58 |
| `grf107` | 37 | 222 | 6 860 | **34.21** | **34.22** | **34.21** | **34.22** | 34.22 | 34.23 |
| `grf108` | 37 | 222 | 6 860 | **34.20** | **34.20** | **34.20** | 34.25 | **34.20** | **34.20** |
| `grf109` | 37 | 222 | 6 860 | 34.28 | 34.29 | **34.24** | **34.27** | **34.24** | 34.28 |
| `grf110` | 37 | 222 | 6 860 | **34.27** | **34.28** | 34.32 | 34.32 | **34.27** | **34.28** |
| `grf111` | 42 | 252 | 9 035 | **38.74** | **38.77** | 38.75 | 38.79 | 38.76 | 38.82 |
| `grf112` | 50 | 350 | 15 168 | **46.05** | 46.09 | 46.11 | 46.14 | 46.06 | **46.08** |
| `grf113` | 58 | 464 | 23 583 | **53.21** | 53.33 | 53.36 | 53.41 | **53.21** | **53.26** |
| `grf114` | 66 | 594 | 34 640 | 60.52 | 60.66 | 60.67 | 60.70 | **60.50** | **60.54** |
| `grf115` | 74 | 740 | 48 699 | 67.76 | 67.83 | 67.86 | 67.89 | **67.70** | **67.78** |
| `grf116` | 82 | 902 | 66 120 | 75.06 | 75.12 | 75.17 | 75.22 | **74.93** | **74.97** |
| `grf117` | 52 | 312 | 14 285 | 47.99 | 48.04 | 48.04 | 48.09 | **47.96** | **48.01** |
| `grf118` | 62 | 434 | 23 988 | **56.86** | **56.96** | 56.99 | 57.03 | **56.86** | 56.97 |
| `grf119` | 72 | 576 | 37 303 | 66.09 | 66.14 | **66.04** | 66.13 | 66.05 | **66.10** |
| `grf120` | 82 | 738 | 54 800 | 75.33 | 75.38 | 75.23 | 75.35 | **75.16** | **75.24** |
| `grf121` | 92 | 920 | 77 049 | 84.16 | 84.28 | 84.33 | 84.39 | **84.06** | **84.13** |
| `grf122` | 102 | 1 122 | 104 620 | 93.22 | 93.35 | 93.47 | 93.50 | **93.05** | **93.16** |
| `grf123` | 62 | 372 | 20 735 | **57.02** | **57.10** | 57.12 | 57.20 | 57.09 | 57.13 |
| `grf124` | 74 | 518 | 34 824 | 67.98 | 68.02 | 68.07 | 68.12 | **67.88** | **67.96** |
| `grf125` | 86 | 688 | 54 159 | 78.81 | 78.84 | 78.96 | 79.02 | **78.75** | **78.79** |
| `grf126` | 98 | 882 | 79 568 | 89.57 | 89.80 | 89.93 | 89.94 | **89.51** | **89.70** |
| `grf127` | 110 | 1 100 | 111 879 | 100.49 | 100.69 | 100.71 | 100.73 | **100.41** | **100.47** |
| `grf128` | 122 | 1 342 | 151 920 | 111.34 | 111.42 | 111.68 | 111.70 | **111.21** | **111.28** |
| `grf129` | 72 | 432 | 28 385 | **66.17** | 66.27 | 66.38 | 66.45 | 66.21 | **66.22** |
| `grf130` | 86 | 602 | 47 676 | 78.92 | 79.04 | 79.05 | 79.14 | **78.84** | **78.87** |
| `grf131` | 100 | 800 | 74 151 | 91.63 | 91.75 | 91.65 | 91.80 | **91.56** | **91.60** |
| `grf132` | 114 | 1 026 | 108 944 | 104.23 | 104.39 | 104.50 | 104.55 | **104.16** | **104.25** |
| `grf133` | 128 | 1 280 | 153 189 | 116.91 | 117.03 | 117.14 | 117.23 | **116.71** | **116.78** |
| `grf134` | 142 | 1 562 | 208 020 | 129.60 | 129.78 | 129.85 | 129.93 | **129.37** | **129.50** |

![Gap-i mesatar, grupi i dytë](docs/figurat/gap_grupi2.png)

Në grupin e dytë të tria algoritmet janë shumë afër: asnjë prove nuk i kalon gap-i 0.63%. ILS-i ka shtyllën më të ulët në shumicën e instancave. SA-ja këtu del para GRASP-it (6 kundrejt 3 fitore, dhe 28 nga 34 instanca me mesatare më të mirë se GRASP-i), sepse me pjesën në C bën qindra milionë iteracione. GRASP-i mbetet më i miri te instancat e vogla (`grf102`, `grf103`), ku e gjen optimumin në çdo provë.

**Përmbledhje për 34 instancat e grupit të dytë:**

| | SA | GRASP | ILS |
|---|---:|---:|---:|
| Fitore sipas mesatares | 6 | 3 | **21** |
| Fitore sipas më të mirës | 5 | 2 | **17** |
| Gap-i mesatar ndaj zgjidhjes më të mirë të njohur | 0.20% | 0.27% | **0.12%** |
| Gap-i median | 0.17% | 0.32% | **0.09%** |
| Gap-i maksimal | 0.63% | **0.61%** | 0.63% |
| Provat që arritën zgjidhjen më të mirë të njohur | **21.2%** | 15.9% | 18.2% |
| Devijimi standard mesatar nga seed-et | 0.060 | **0.036** | 0.040 |

Në 4 instanca ka barazim sipas mesatares dhe në 10 sipas më të mirës.

**Përmbledhje për të gjitha 52 instancat unike (18 + 34):**

| | SA | GRASP | ILS |
|---|---:|---:|---:|
| Fitore sipas mesatares | 6 | 3 | **31** |
| Fitore sipas më të mirës | 6 | 2 | **25** |
| Gap-i mesatar ndaj zgjidhjes më të mirë të njohur | 0.62% | 0.59% | **0.23%** |
| Gap-i median | 0.21% | 0.32% | **0.08%** |
| Gap-i maksimal | 6.76% | 5.06% | **2.41%** |
| Provat që arritën zgjidhjen më të mirë të njohur | 27.3% | 26.9% | **30.8%** |
| Devijimi standard mesatar nga seed-et | 0.282 | **0.145** | 0.191 |

Barazim ka në 12 instanca sipas mesatares dhe në 19 sipas më të mirës.

### 6.5 Qëndrueshmëria dhe numri i iteracioneve

![Shpërndarja e gap-it](docs/figurat/boxplot_gap.png)

Në grupin e parë kutitë janë më të gjera, pra rezultatet varen më shumë nga seed-i dhe nga instanca. Në grupin e dytë kutitë janë të ngushta dhe të ulëta te të tria. GRASP-i ka devijimin standard më të vogël në të dy grupet, ndërsa ILS-i ka medianën më të ulët.

Devijimi standard i kostos nga 5 seed-et në grupin e parë (për `grf1`–`grf6` është 0 te të tria):

| Instanca | SA | GRASP | ILS |
|---|---:|---:|---:|
| `grf7` | 2.70 | 0.37 | 1.51 |
| `grf8` | 0.29 | 0.00 | 0.00 |
| `grf9` | 0.87 | 0.52 | 0.66 |
| `grf10` | 0.56 | 0.00 | 0.00 |
| `grf11` | 1.30 | 0.36 | 1.13 |
| `grf12` | 0.15 | 0.26 | 0.00 |
| `grf13` | 0.43 | 0.77 | 0.97 |
| `grf14` | 0.82 | 0.78 | 0.59 |
| `grf15` | 1.05 | 0.91 | 0.89 |
| `grf16` | 0.95 | 0.27 | 0.02 |
| `grf17` | 2.02 | 1.15 | 2.33 |
| `grf18` | 1.49 | 0.93 | 0.44 |

Numri mesatar i iteracioneve në 60 s:

| Instanca | n | SA | GRASP | ILS |
|---|---:|---:|---:|---:|
| `grf1` | 20 | 175 062 840 | 35 846 | 40 444 |
| `grf5` | 20 | 334 919 220 | 25 084 | 83 439 |
| `grf7` | 40 | 58 712 040 | 1 511 | 1 461 |
| `grf9` | 40 | 140 274 800 | 4 796 | 4 775 |
| `grf11` | 40 | 174 286 520 | 3 363 | 5 001 |
| `grf13` | 60 | 26 781 600 | 175 | 164 |
| `grf15` | 60 | 110 391 120 | 1 005 | 1 015 |
| `grf17` | 60 | 78 720 860 | 415 | 561 |
| `grf101` | 18 | 518 238 760 | 22 475 | 37 262 |
| `grf110` | 37 | 452 730 240 | 3 063 | 11 930 |
| `grf116` | 82 | 264 102 120 | 992 | 3 403 |
| `grf122` | 102 | 246 948 500 | 622 | 2 136 |
| `grf128` | 122 | 235 573 300 | 441 | 1 506 |
| `grf134` | 142 | 219 396 540 | 261 | 1 065 |

SA bën qindra milionë iteracione të lira. GRASP-i dhe ILS-i bëjnë qindra deri në dhjetëra mijëra, sepse secili përmban një kërkim lokal të plotë. Edhe te instancat më të vështira (`grf13`, n = 60) ILS-i bën rreth 160 iteracione në minutë; në versionin në Python ishin vetëm 4–5 (seksioni 6.7). Në grafet e rralla SA "bën" shumë iteracione, por shumica e lëvizjeve hidhen menjëherë, sepse krijojnë harqe që nuk ekzistojnë.

![Konvergjenca te grf13](docs/figurat/konvergjenca_grf13.png)

![Konvergjenca te grf134](docs/figurat/konvergjenca_grf134.png)

Grafikët e konvergjencës tregojnë si ulet kostoja më e mirë me kohën (mesatarja e 5 seed-eve). ILS-i nis nga pikënisja greedy, pas kërkimit të parë lokal është poshtë të tjerëve dhe mbetet aty deri në fund. SA-ja ka zgjidhje që nga sekonda 0 dhe ulet gradualisht me temperaturën. GRASP-i ulet shpejt në sekondat e para dhe pastaj me hapa, sa herë që një ndërtim i ri jep një optimum lokal më të mirë. SA-ja te `grf134` e kalon GRASP-in rreth sekondës 30, kur temperatura bie mjaftueshëm.

### 6.6 Efekti i pikënisjes greedy

Para versionit përfundimtar eksperimentet u bënë dy herë në Python: një herë kur SA dhe ILS niseshin nga rruga e backtracking-ut, dhe një herë me pikënisjen greedy (seksioni 4.2), me të njëjtat kushte. GRASP-i nuk e përdor pikënisjen. Provat ruhen te `results/pa_pikenisje_greedy/` dhe `results/versioni_python/`.

![Para dhe pas pikënisjes greedy](docs/figurat/para_pas_pikenisjes.png)

Kostoja mesatare te tri instancat ku problemi ishte më i madh (Python):

| Instanca | SA para | SA pas | ILS para | ILS pas | GRASP | Rekordi |
|---|---:|---:|---:|---:|---:|---:|
| `grf111` | 42.10 | 38.91 | 41.45 | 38.87 | 38.85 | 38.74 |
| `grf113` | 56.27 | 53.51 | 55.60 | 53.35 | 53.49 | 53.21 |
| `grf133` | 127.05 | 117.41 | 124.61 | 117.13 | 117.32 | 116.71 |

- **Në grupin e dytë** përmirësimi është i madh: gap-i mesatar i SA-së ra nga 1.12% në 0.50% dhe i ILS-it nga 0.82% në 0.26%. Te tri instancat e tabelës SA dhe ILS kaluan nga 4–9% larg në nivelin e GRASP-it.
- **Në grupin e parë** efekti është i përzier. SA-ja u përmirësua (3.51% → 3.03%, më mirë në 10 instanca dhe më keq në 5), ndërsa ILS-i mbeti afërsisht i njëjtë (2.00% → 2.10%, më mirë në 5 dhe më keq në 6). Në grafe të dendura backtracking-u gjen zakonisht rrugë të mira, dhe kërkimi lokal e zhduk shpejt dallimin e pikënisjes.
- Pikënisja greedy ka edhe një anë negative: të 5 provat nisin nga e njëjta rrugë, prandaj diversiteti është më i vogël. Te instancat e vogla me optimum të provuar kjo u duk te ILS-i (seksioni 6.9).

Pra **në grafe të rralla cilësia e pikënisjes vendos shumë**, sepse lëvizjet e lejuara janë pak dhe kërkimi nuk largohet lehtë nga zona ku nis.

### 6.7 Efekti i pjesës në C

Eksperimenti përfundimtar u përsërit me të njëjtin kod, të njëjtat seed-e dhe të njëjtat 60 s, një herë në Python të pastër dhe një herë me pjesën në C (seksioni 3). Logjika është e njëjtë; ndryshon vetëm sa iteracione bëhen brenda kohës.

![Python kundrejt C](docs/figurat/python_c.png)

| | SA Python | SA C | GRASP Python | GRASP C | ILS Python | ILS C |
|---|---:|---:|---:|---:|---:|---:|
| Gap mesatar, grupi i parë | 3.03% | **1.43%** | 2.75% | **1.17%** | 2.10% | **0.42%** |
| Gap mesatar, grupi i dytë | 0.50% | **0.20%** | 0.38% | **0.27%** | 0.26% | **0.12%** |
| Gap mesatar, të gjitha | 1.38% | **0.62%** | 1.20% | **0.59%** | 0.90% | **0.23%** |
| Iteracione (mediana) | 6.2 milionë | **307 milionë** | 164 | **1 772** | 224 | **4 628** |
| Instanca më mirë / më keq | | 46 / 0 | | 41 / 0 | | 38 / 0 |

Me C, asnjë algoritëm nuk u përkeqësua në asnjë instancë. Përmirësimi më i madh është te ILS-i në grupin e parë, ku gap-i ra pesë herë: atje kërkimi lokal me segmente të gjata është shumë i shtrenjtë, dhe në Python ILS-i bënte vetëm 4–5 iteracione në minutë te instancat me n = 60. Vetëm provat me 60 s në C gjetën zgjidhje më të mira se të gjitha rekordet e mëparshme (të gjetura me orë post-optimizimi në Python) në 29 instanca, p.sh. `grf18` 2.40%, `grf15` 1.91%, `grf17` 1.47% më mirë. Kjo tregon se te ky problem kufiri kryesor ishte shpejtësia, jo ideja e algoritmeve.

Para pjesës në C u provuan edhe ndryshime në vetë ILS-in në Python (lista kandidatësh, pikënisje e ndryshme për çdo seed, perturbim adaptiv, segmente më të shkurtra), por asnjë nuk e përmirësoi rezultatin te grupi i parë.

### 6.8 Krahasimi me versionin e parë

Versioni i parë kishte vetëm SA dhe vetëm grupin e parë të instancave, me segmente 1–3 dhe vlerësim të plotë, 500 000 iteracione ose 60 s, dhe u ekzekutua në kompjuter tjetër. Rezultatet e tij ruhen te `results/sa_v1/`.

| Instanca | SA v1 | Më e mira e re (60 s) | Algoritmi | Përmirësimi ndaj SA v1 |
|---|---:|---:|---|---:|
| `grf1` | 101.13 | 101.13 | SA/GRASP/ILS | +0.00% |
| `grf2` | 44.53 | 44.53 | SA/GRASP/ILS | +0.00% |
| `grf3` | 98.35 | 98.35 | SA/GRASP/ILS | +0.00% |
| `grf4` | 38.59 | 38.59 | SA/GRASP/ILS | +0.00% |
| `grf5` | 113.17 | 113.17 | SA/GRASP/ILS | +0.00% |
| `grf6` | 49.93 | 49.93 | SA/GRASP/ILS | +0.00% |
| `grf7` | 193.95 | 190.37 | ILS | +1.85% |
| `grf8` | 55.83 | 52.88 | SA/GRASP/ILS | +5.28% |
| `grf9` | 189.24 | 183.05 | ILS | +3.27% |
| `grf10` | 56.75 | 55.88 | SA/GRASP/ILS | +1.53% |
| `grf11` | 212.64 | 203.92 | SA | +4.10% |
| `grf12` | 63.92 | 62.36 | SA/GRASP/ILS | +2.44% |
| `grf13` | 295.75 | 287.17 | ILS | +2.90% |
| `grf14` | 63.81 | 61.39 | ILS | +3.79% |
| `grf15` | 283.88 | 270.60 | ILS | +4.68% |
| `grf16` | 70.03 | 69.10 | ILS | +1.33% |
| `grf17` | 303.24 | 291.90 | ILS | +3.74% |
| `grf18` | 87.12 | 78.65 | ILS | +9.72% |

Përmirësimi është në 12 nga 18 instancat, deri në 9.72% (`grf18`). Në 6 instancat e vogla (n = 20) të gjitha versionet gjejnë të njëjtën kosto, që për `grf4` dhe `grf6` është optimumi i provuar.

### 6.9 Krahasimi me optimumin e provuar (Branch and Bound)

Për instancat e vogla u përdor një metodë ekzakte (`src/ekzakt.py`). Rruga ndërtohet me kërkim në thellësi nga nyja 0 dhe kostoja e çdo harku llogaritet me trigger-at e prefiksit. Fëmijët provohen nga më i liri, dhe një degë pritet kur kufiri i poshtëm arrin kufirin e sipërm (zgjidhjen më të mirë të njohur). Kufiri i poshtëm është:

kosto_deri_tash + max( Σ min_hyrje(v), Σ min_dalje(w) )

ku shumat janë mbi nyjet që kanë ende nevojë për një hark hyrës (nyjet e pavizituara dhe 0), përkatësisht dalës (nyjet e pavizituara dhe nyja aktuale). min_hyrje dhe min_dalje janë kostot më të vogla të mundshme, duke përfshirë edhe kostot nga trigger-at. Kufiri është i vlefshëm sepse të gjitha kostot janë ≥ 0. Kur kërkimi mbaron pa u ndërprerë, kostoja e gjetur është **optimumi i provuar**. Branch and Bound është i shkruar vetëm në Python.

Me kufi 120 s për instancë:

| Instanca | n | Harqe | **Optimumi** | Koha e B&B | Nyje të vizituara | SA (nga 5) | GRASP | ILS |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `grf4` | 20 | 300 | **38.59** | 31.5 s | 42 087 613 | 5/5 | 5/5 | 5/5 |
| `grf6` | 20 | 200 | **49.93** | 11.0 s | 9 830 104 | 5/5 | 5/5 | 5/5 |
| `grf101` | 18 | 90 | **16.96** | 0.1 s | 104 709 | 5/5 | 0/5 | 0/5 |
| `grf102` | 22 | 132 | **20.49** | 2.4 s | 2 227 198 | 1/5 | 5/5 | 0/5 |
| `grf103` | 22 | 110 | **20.54** | 0.4 s | 401 448 | 0/5 | 5/5 | 0/5 |
| `grf104` | 27 | 162 | **25.12** | 25.0 s | 23 035 382 | 5/5 | 2/5 | 0/5 |
| `grf105` | 26 | 130 | **24.26** | 4.1 s | 3 772 338 | 5/5 | 5/5 | 5/5 |
| **Gjithsej** | | | | | | **26/35** | **27/35** | **15/35** |

Kolonat e fundit tregojnë në sa nga 5 provat (60 s) secili algoritëm e arriti optimumin. **Në të 7 instancat të paktën një algoritëm e gjeti optimumin**, dhe zgjidhja më e mirë e njohur përputhet me optimumin e provuar. Këtu GRASP-i dhe SA-ja janë më të besueshmit: GRASP-i ndërton mijëra rrugë të ndryshme, ndërsa SA-ja me qindra milionë iteracione i eksploron mirë instancat e vogla. ILS-i ngec te `grf101`–`grf104`: të 5 provat nisin nga e njëjta rrugë greedy (seksioni 6.6) dhe perturbimi me 3 lëvizje nuk mjafton për ta lënë atë optimum lokal. Gap-i i tij këtu mbetet nën 0.7%.

Te 7 instanca të tjera Branch and Bound u ndërpre pas 120 s, pa e provuar optimumin:

| Instanca | n | Harqe | Më e mira që gjeti B&B | Nyje të vizituara |
|---|---:|---:|---:|---:|
| `grf1` | 20 | 300 | 101.13 | 116 344 000 |
| `grf2` | 20 | 300 | 44.53 | 108 618 000 |
| `grf3` | 20 | 300 | 98.35 | 158 728 000 |
| `grf5` | 20 | 200 | 113.17 | 110 074 000 |
| `grf106` | 32 | 192 | 29.57 | 104 852 000 |
| `grf107` | 37 | 222 | 34.21 | 115 224 000 |
| `grf108` | 37 | 222 | 34.20 | 103 532 000 |

Në këto raste B&B nuk gjeti asnjë zgjidhje më të mirë se rekordi i metaheuristikave (kufiri i sipërm), edhe pas mbi 100 milionë nyjeve. Vështirësia nuk varet vetëm nga n: `grf4` dhe `grf6` mbaruan, ndërsa `grf1`, `grf2`, `grf3` dhe `grf5`, me po 20 nyje, jo. Sa degë priten varet nga sa afër është kufiri i poshtëm me koston e vërtetë, dhe kjo ndryshon nga instanca në instancë.

Kjo e konfirmon në praktikë atë që thamë në seksionin 2: metodat ekzakte bëhen të papërdorshme shumë shpejt kur rritet madhësia, prandaj nevojiten metaheuristikat. Rezultatet janë te `results/ekzakt/rezultatet.csv`.

### 6.10 A janë dallimet statistikisht të rëndësishme?

Me vetëm 5 seed-e, një dallim i vogël mes algoritmeve mund të jetë rastësi. Prandaj u përdorën dy teste joparametrike (`src/statistika.py`), sepse kostot nuk kanë shpërndarje normale. Për çdo instancë u mor kostoja mesatare e 5 provave.

- **Testi i Friedman-it** kontrollon nëse të tre algoritmet kanë të njëjtën performancë. Algoritmet renditen 1–3 në çdo instancë dhe krahasohen rangjet mesatare.
- **Testi Wilcoxon (signed-rank)** krahason dy algoritme çift për çift. P-vlerat korrigjohen me metodën **Holm**, sepse bëhen 3 krahasime.

| Grupi | Instanca | Rangu mesatar SA / GRASP / ILS | p (Friedman) |
|---|---:|---|---:|
| I parë | 18 | 2.44 / 2.17 / **1.39** | 2.2·10⁻⁴ |
| I dytë | 34 | 1.87 / 2.63 / **1.50** | 5.8·10⁻⁶ |
| Të dy | 52 | 2.07 / 2.47 / **1.46** | 1.1·10⁻⁷ |

| Krahasimi (të dy grupet) | I pari më i mirë | I dyti më i mirë | Barazim | p (Holm) | I rëndësishëm? |
|---|---:|---:|---:|---:|---|
| SA – GRASP | 32 | 13 | 7 | 0.088 | jo |
| SA – ILS | 8 | 34 | 10 | 1.3·10⁻⁶ | po |
| GRASP – ILS | 6 | 36 | 10 | 5.2·10⁻⁷ | po |

**ILS-i është statistikisht më i mirë se të dy të tjerët**, në të dy grupet (p.sh. GRASP–ILS: p = 0.010 te grupi i parë dhe p = 4.9·10⁻⁵ te i dyti). Dallimi mes SA-së dhe GRASP-it varet nga grupi: te grupi i dytë SA-ja është më e mirë (28 kundrejt 5 instanca, p = 6.8·10⁻⁵), te i pari dallimi nuk është i rëndësishëm (p = 0.24), dhe në total as ai (p = 0.088). Pra renditja është **ILS i pari, SA dhe GRASP pas tij**, me SA-në më të fortë në grafet e rralla. Me versionin në Python renditja ishte ILS > GRASP > SA; pjesa në C e ndihmoi më shumë SA-në, sepse ajo varet më shumë nga numri i iteracioneve. Rezultatet e plota janë te `results/statistika.csv`.

## 7. Post-optimizimi: zgjidhjet më të mira të njohura

Pas eksperimenteve u bë edhe një hap i veçantë post-optimizimi (`python src/main.py te_gjitha --permireso`). Për çdo instancë merret zgjidhja më e mirë e njohur (nga SA, GRASP, ILS, SA v1 ose rekordet e mëparshme) dhe ILS-i niset prej saj me 4 seed-e paralelisht. Nëse raundi e përmirëson rekordin, raundi tjetër nis nga rekordi i ri. Post-optimizimi u bë tri herë gjatë projektit, gjithmonë duke vazhduar nga rekordet e mëparshme: dy herë me versionin në Python (60 s × deri në 3 raunde, pastaj 120 s × deri në 5) dhe një herë pas eksperimentit përfundimtar me C (60 s × deri në 3). Historia e çdo raundi ruhet te `results/me_te_mirat_e_njohura/historia.csv`, kurse rekordet te `results/me_te_mirat_e_njohura/`.

**Këto rezultate nuk krahasohen me tabelat e seksionit 6.** Post-optimizimi merr shumë më shumë kohë gjithsej dhe nis nga rezultatet e algoritmeve, prandaj nuk është krahasim i drejtë mes algoritmeve. Rezultatet e `results/sa`, `grasp` dhe `ils` nuk preken.

Instancat ku rekordi është më i mirë se më e mira e provave me 60 s:

| Instanca | Më e mira e algoritmeve (60 s) | Burimi | **Rekordi** | Përmirësimi |
|---|---:|---|---:|---:|
| `grf9` | 183.05 | ILS | **182.74** | 0.17% |
| `grf11` | 203.92 | SA | **203.36** | 0.27% |
| `grf14` | 61.39 | ILS | **61.37** | 0.03% |
| `grf15` | 270.60 | ILS | **268.46** | 0.79% |
| `grf16` | 69.10 | ILS | **68.43** | 0.97% |
| `grf118` | 56.86 | SA/ILS | **56.82** | 0.07% |
| `grf119` | 66.04 | GRASP | **65.99** | 0.08% |
| `grf120` | 75.16 | ILS | **75.12** | 0.05% |
| `grf124` | 67.88 | ILS | **67.85** | 0.04% |
| `grf126` | 89.51 | ILS | **89.50** | 0.01% |
| `grf127` | 100.41 | ILS | **100.35** | 0.06% |
| `grf128` | 111.21 | ILS | **111.17** | 0.04% |
| `grf129` | 66.17 | SA | **66.12** | 0.08% |
| `grf131` | 91.56 | ILS | **91.37** | 0.21% |
| `grf132` | 104.16 | ILS | **104.15** | 0.01% |

Rekordi është më i mirë se provat me 60 s në **15 nga 52** instancat unike: 5 në grupin e parë (deri në 0.97%, te `grf16`) dhe 10 në të dytin (deri në 0.21%, te `grf131`). Në 37 instancat e tjera provat me 60 s e arrijnë vetë rekordin. Me versionin në Python ky numër ishte 32, me përmirësime deri në 2.36%: me pjesën në C, algoritmet gjejnë brenda 60 s pothuajse aq sa post-optimizimi gjente më parë në orë të tëra.

## 8. Diskutim

- **ILS** del më i miri: mesatarja më e mirë në 31 nga 52 instanca, gap-i mesatar dhe median më i ulët, dhe rangu më i mirë në testet statistikore. Kombinimi i lagjes së plotë (segmente të çfarëdo gjatësie) me perturbim të vogël e lejon të dalë nga optimumet lokale pa e humbur strukturën e mirë të zgjidhjes. Dobësia e tij është diversiteti: te disa instanca të vogla të 5 provat mbesin në të njëjtin optimum lokal.
- **GRASP-i** është më i qëndrueshmi (devijimi standard më i vogël) dhe më i besueshmi te instancat e vogla, ku e gjeti optimumin në 27 nga 35 prova. Ndërtimi që i llogarit trigger-at i jep pika nisjeje të mira dhe të ndryshme. Dobësia e tij është që iteracionet nuk mësojnë nga njëra-tjetra.
- **SA** fitoi më shumë nga shpejtësia: me qindra milionë iteracione u bë e dyta në grafet e rralla dhe e gjeti optimumin në 26 nga 35 prova te instancat e vogla. Te grafet e dendura mbetet më e luhatshmja.
- **Shpejtësia.** Ndryshimi me efektin më të madh në rezultate ishte pjesa në C: me të njëjtën logjikë, gap-i i të treve u përgjysmua ose më shumë. Kjo tregon se në këtë problem, me vlerësim O(n²) dhe lagje të mëdha, numri i iteracioneve brenda kohës vendos shumë.
- **Pikënisja.** Pikënisja greedy i hoqi dështimet e mëdha të SA-së dhe ILS-it në grafe të rralla, ndërsa në grafe të dendura efekti ishte i vogël. Ana negative është diversiteti më i vogël.
- **Dallimi mes grupeve.** Në grafet e dendura (grupi i parë) dallimet mes algoritmeve janë më të mëdha dhe rezultatet varen më shumë nga seed-i. Në grafet e rralla (grupi i dytë) të tria janë brenda 0.63% nga rekordi në çdo provë.
- Rezultatet për `grf19`–`grf21` dalin pothuajse të njëjta me ato të kopjeve të tyre, gjë që konfirmon që algoritmet janë të qëndrueshme. Dallimet e vogla vijnë nga koha: me kufi kohor, numri i iteracioneve ndryshon pak nga një ekzekutim në tjetrin.

### Kufizimet

- Algoritmet janë heuristika dhe nuk garantojnë optimumin global. Optimumi u provua vetëm për 7 instanca të vogla.
- Validuesi zyrtar i konkursit (*Test a Solution*) nuk mund të përdorej, sepse pas përfundimit të garës portali nuk ofron më instanca për testim. Zgjidhjet u verifikuan me vlerësuesin e programit dhe me një vlerësues të dytë të pavarur, që i zbatojnë rregullat e konkursit.
- Kufiri kohor e bën rezultatin të varur nga shpejtësia e kompjuterit, prandaj të gjitha provat përfundimtare u bënë në të njëjtin ekzekutim në Kaggle.
- Pjesa në C kërkon një kompajler. Pa të, programi përdor versionin në Python, dhe me 60 s rezultatet janë si te `results/versioni_python/`, jo si në tabelat e seksionit 6.
- `grf15` dhe `grf16` janë shumë të mëdha për GitHub. Për riprodhim duhet të shtohen veçmas (në Kaggle si Dataset).

## 9. Përfundim

U implementuan dhe u krahasuan tre metaheuristika për Trigger Arc TSP mbi të njëjtën bazë kodi: leximi me tabelë kompakte të trigger-ave, vlerësimi i pjesshëm me ndërprerje të hershme, lëvizjet 3-opt që e ruajnë drejtimin, ndërtimi me rregullin e Warnsdorff-it dhe prerje për grafe të rralla, pikënisja greedy për SA dhe ILS, dhe ciklet më të rënda në C. Në të 55 instancat e konkursit, me kohë të barabartë, **ILS dha rezultatet më të mira** (mesatarja më e mirë në 31 nga 52 instanca unike, gap mesatar 0.23% dhe median 0.08%). SA dhe GRASP dolën afër njëri-tjetrit: SA më e mirë në grafet e rralla, GRASP-i më i qëndrueshëm. Testet Friedman dhe Wilcoxon (seksioni 6.10) tregojnë që epërsia e ILS-it është statistikisht e rëndësishme (p < 0.05). Pjesa në C, me të njëjtën logjikë, e uli gap-in e ILS-it nga 0.90% në 0.23%, dhe pikënisja greedy i hoqi dështimet e tij në grafet e rralla. Krahasuar me versionin e parë, kostot më të mira u përmirësuan deri në 9.72%. Në 7 instancat e vogla ku optimumi u provua me Branch and Bound, zgjidhja më e mirë e njohur është pikërisht optimumi. Matja empirike tregoi që vlerësimi i kostos rritet përafërsisht si n^1.40 në Python dhe n^1.68 në C, nën kufirin teorik O(n²).

Hapa të mundshëm më tej: disa pikënisje të ndryshme për ILS-in te instancat e vogla, që të ruhet diversiteti; *path relinking* te GRASP-i; dhe Branch and Bound me kufij më të fortë (p.sh. relaksim linear) për instanca më të mëdha.

## Si riprodhohen rezultatet

```bash
python src/main.py te_gjitha --koha 60 --procese 4                 # të tria algoritmet (me C nëse ka gcc)
TATSP_PA_C=1 python src/main.py te_gjitha --koha 60 --procese 4    # versioni në Python të pastër (6.7)
python src/main.py te_gjitha --permireso --koha 60 --raunde 3      # post-optimizimi, ekzekutimi i parë
python src/main.py te_gjitha --permireso --koha 120 --raunde 5     # post-optimizimi, ekzekutimi i dytë
# (pas eksperimentit përfundimtar me C: edhe një herë --koha 60 --raunde 3)
python src/ekzakt.py grf4 grf6 grf101 grf102 grf103 grf104 grf105 --koha 120   # Branch and Bound
python src/grafiket.py                                              # grafikët te docs/figurat
python src/statistika.py                                            # testet Friedman dhe Wilcoxon
python src/kompleksiteti.py                                         # matja empirike e kompleksitetit
python -m unittest discover -s tests -v                             # testet
```

Ose në Kaggle me notebook-un `notebooks/Trigger_Arc_TSP_Kaggle.ipynb`, i cili e ekzekuton programin dhe i nxjerr tabelat dhe grafikët. Rezultatet ruhen veç për secilin algoritëm te `results/sa/`, `results/grasp/` dhe `results/ils/`, ndërsa krahasimi te `results/krahasimi.csv`.

## Referenca

1. C. Cerrone, M. Truvolo, R. Dragone, *The Trigger Arc TSP: Optimise the Picking Process in Warehouses with Compactable Storage Systems*, Springer. https://link.springer.com/chapter/10.1007/978-3-031-78238-1_26
2. MESS 2024 – Metaheuristics Summer School, konkursi Trigger Arc TSP, Catania, 2024.
3. Kirkpatrick, S., Gelatt, C. D., Vecchi, M. P., *Optimization by Simulated Annealing*, Science, 1983.
4. Feo, T. A., Resende, M. G. C., *Greedy Randomized Adaptive Search Procedures*, Journal of Global Optimization, 1995.
5. Lourenço, H. R., Martin, O. C., Stützle, T., *Iterated Local Search*, Handbook of Metaheuristics, 2003.
