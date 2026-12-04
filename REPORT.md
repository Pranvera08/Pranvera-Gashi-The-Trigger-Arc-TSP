# Zgjidhja heuristike për Trigger Arc TSP

**Lënda:** Dizajni dhe Analiza e Algoritmeve  
**Studentja:** Pranvera Gashi  
**Data:** 5 dhjetor 2026  
**Kodi:** https://github.com/Pranvera08/Pranvera-Gashi-The-Trigger-Arc-TSP  
**Notebook-u në Kaggle:** https://www.kaggle.com/code/pranveragashi18/trigger-arc-tsp-sa-grasp-ils-1

## Përmbledhje

Ky projekt trajton Trigger Arc Travelling Salesman Problem (TA-TSP). Është një variant i problemit të shitësit udhëtues, ku kalimi nëpër një hark mund ta ndryshojë koston e një harku tjetër që kalohet më vonë. Problemi është paraqitur në konkursin MESS 2024 (Catania).

U implementuan në Python tre algoritme metaheuristike: **Simulated Annealing (SA)**, **GRASP** dhe **Iterated Local Search (ILS)**. Ato ndajnë të njëjtin funksion të kostos, të njëjtat lëvizje dhe të njëjtin kërkim lokal. Algoritmet u testuan në të dy grupet e instancave të konkursit: **21 instanca të grupit të parë** (grafe të dendura, 20–60 nyje) dhe **34 instanca të grupit të dytë** (grafe të rralla, 18–142 nyje), gjithsej 55 instanca. Çdo algoritëm u ekzekutua me 5 seed-e dhe 60 sekonda për provë, në Kaggle (4 bërthama CPU), gjithsej 825 prova.

Rezultati kryesor: **ILS ishte algoritmi më i mirë në përgjithësi**. Ai pati mesataren më të ulët në 34 nga 52 instancat unike (9 nga 18 në grupin e parë dhe 25 nga 34 në të dytin) dhe gap-in mesatar më të ulët (0.67%) ndaj zgjidhjes më të mirë të njohur. **GRASP-i ishte i dyti dhe më i qëndrueshmi**, me devijimin më të vogël nga seed-i në seed. SA-ja ishte e treta. Testet Friedman dhe Wilcoxon tregojnë që kjo renditje është statistikisht e rëndësishme.

Dy ide të zhvilluara gjatë projektit patën ndikimin më të madh. E para, për grafet e rralla të grupit të dytë, është ndërtimi i rrugës me rregullin e Warnsdorff-it dhe prerje, pa të cilin metoda e parë nuk gjente cikël në 31 nga 34 instancat. E dyta është **pikënisja greedy për SA dhe ILS**, që i llogarit trigger-at që në ndërtim. Me të, gap-i mesatar i ILS-it në grupin e dytë ra nga 0.75% në 0.20%, dhe te `grf111`, `grf113`, `grf133` nga 4–7% në nën 0.4%. Krahasuar me versionin e parë të projektit (vetëm SA), kostoja më e mirë u përmirësua në 12 nga 18 instancat e grupit të parë, deri në 5.28%. Me post-optimizim (ILS i nisur nga zgjidhja më e mirë e njohur), u gjetën rekorde të reja në 32 nga 52 instancat, deri në 2.36%.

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

Për këto arsye u zgjodhën metaheuristika, të cilat japin zgjidhje të mira brenda një kohe të kufizuar, pa garanci optimumi. Megjithatë, për instancat e vogla u implementua edhe një Branch and Bound, që të shihet sa larg optimumit janë metaheuristikat (seksioni 6.8).

## 3. Përfaqësimi dhe llogaritja e kostos

**Zgjidhja** paraqitet si permutacion i nyjeve: `[0, v1, …, v(n−1), 0]`.

**Tabela e trigger-ave.** Gjatë leximit ndërtohet një tabelë kompakte me m × m qeliza (`array` me numra dhjetorë): qeliza `t·m + a` mban koston e re të harkut a kur trigger-i është t, ose NaN kur nuk ka marrëdhënie. Kështu kërkimi i një marrëdhënieje bëhet në O(1), edhe për instancat me miliona marrëdhënie.

**Vlerësimi.** Për çdo hark në pozitën p, kërkohet prapa nëpër harqet 0 … p−1 dhe merret trigger-i i parë që gjendet, pra ai që është kaluar i fundit. Nëse nuk ka, merret kostoja bazë.

Dy optimizime e bëjnë vlerësimin më të shpejtë gjatë kërkimit:

1. **Vlerësim i pjesshëm.** Nëse rruga kandidate ndryshon vetëm nga harku s e tutje, harqet 0 … s−1 kanë të njëjtët paraardhës, pra edhe të njëjtën kosto. Ruhet shuma e tyre (prefiksi) dhe rillogariten vetëm harqet nga s e tutje.
2. **Ndërprerje e hershme.** Të gjitha kostot në instanca janë ≥ 0, prandaj shuma vetëm rritet. Sapo shuma e pjesshme e kalon kufirin (kostoja aktuale te kërkimi lokal, ose pragu i pranimit te SA), kandidati refuzohet pa e mbaruar llogaritjen.

Çdo zgjidhje përfundimtare kontrollohet me një vlerësim të plotë: cikël Hamiltonian, harqe që ekzistojnë, kosto e rillogaritur. Pas eksperimenteve, zgjidhjet u verifikuan edhe me një vlerësues të pavarur me qasje tjetër (fjalor i trigger-ave aktivë gjatë kalimit). Të 159 zgjidhjet e algoritmeve dhe 53 rekordet e post-optimizimit që mund të kontrollohen përputhen saktësisht. `grf15`/`grf16` nuk janë në repo, prandaj atyre iu kontrollua vetëm vlefshmëria e ciklit.

**Testet automatike** (`tests/test_projekti.py`, ekzekutohen me `python -m unittest discover -s tests -v`) kontrollojnë:
- funksionin e kostos kundrejt një vlerësuesi të dytë, të shkruar ndryshe, në rrugë të rastit në 5 instanca;
- që vlerësimi i pjesshëm jep të njëjtën kosto si vlerësimi i plotë;
- që backtracking-u, ndërtimi me Warnsdorff dhe ndërtimi i GRASP-it japin cikle të vlefshme, edhe në grafet e rralla;
- që pikënisja greedy e SA-së dhe ILS-it është e vlefshme dhe jo më e shtrenjtë se rruga e backtracking-ut;
- që të tre algoritmet kthejnë rrugë të vlefshme me kosto të saktë dhe jo më të keqe se pikënisja;
- që Branch and Bound jep të njëjtin optimum si provimi i të gjitha permutacioneve (`demo`) dhe optimumin e njohur te `grf101`.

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
| Branch and Bound (seksioni 6.8) | O(Δⁿ) në rastin më të keq; kufiri i poshtëm O(1) për nyje | O(n + m²) |

Vlerësimi është O(n²) sepse për çdo hark kërkohet prapa nëpër prefiks. Në praktikë është shumë më i shpejtë: kërkimi ndalet te trigger-i i parë që gjendet, vlerësimi i pjesshëm i kapërcen harqet e pandryshuara, dhe ndërprerja e hershme i hedh kandidatët e këqij. Tabela O(m²) është e përballueshme për instancat e konkursit (m ≤ 2 700 në grupin e parë dhe m ≤ 1 562 në të dytin, rreth 58 MB në rastin më të madh) dhe jep qasje O(1) në marrëdhënie.

Kostoja e lartë e një kalimi të kërkimit lokal shpjegon pse GRASP-i dhe ILS-i bëjnë shumë më pak iteracione se SA-ja (seksioni 6.5), por secili iteracion i tyre është shumë më "i zgjuar".

**Matja empirike.** Për ta kontrolluar analizën në praktikë, u mat koha mesatare e një vlerësimi të plotë të kostos në 50 instanca (`src/kompleksiteti.py`, 300 vlerësime për instancë, në rrugë të rastit). Koha shkon nga 0.006 ms (n = 20) deri në 0.17 ms (n = 142). Në shkallë log-log pikat bien afër një drejtëze me pjerrësi **1.39**, pra koha rritet përafërsisht si n^1.39.

![Kompleksiteti empirik](docs/figurat/kompleksiteti.png)

Kjo është nën eksponentin 2 të rastit më të keq, siç pritej: kërkimi prapa ndalet sapo gjendet trigger-i i parë, dhe për shumë harqe ai gjendet shpejt. Rasti më i keq O(n²) ndodh vetëm kur një hark nuk ka asnjë trigger në prefiks dhe kërkimi shkon deri në fillim. Shpërndarja e pikave rreth drejtëzës vjen nga dendësia e ndryshme e trigger-ave në instanca: p.sh. `grf9` dhe `grf10` (909 054 dhe 881 876 marrëdhënie) vlerësohen rreth 3 herë më shpejt se `grf7` dhe `grf8` (rreth 47 000), edhe pse kanë të njëjtin n = 40, sepse trigger-i gjendet më afër. `grf15` dhe `grf16` nuk u matën, sepse nuk janë në repo.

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

- **Kompjuteri:** Kaggle Notebook, CPU me 4 bërthama. Të gjitha 825 provat përfundimtare u bënë në një ekzekutim të vetëm të notebook-ut.
- **Koha:** **60 sekonda** për çdo provë, e njëjtë për të tria algoritmet. Kufiri është kohor, jo me numër iteracionesh.
- **Seed-et:** 1, 2, 3, 4, 5 për çdo algoritëm dhe instancë.
- **Gjithsej:** (21 + 34) instanca × 3 algoritme × 5 seed-e = **825 prova**, 4 paralelisht.
- **Ekzekutimi:** `python src/main.py te_gjitha --koha 60 --procese 4`, nga notebook-u në Kaggle.
- **Gap-i** i një prove është sa përqind është kostoja e saj mbi **zgjidhjen më të mirë të njohur** për atë instancë, pra rekordin pas post-optimizimit (seksioni 7). Për 7 instanca rekordi është optimumi i provuar (seksioni 6.8).

### 6.3 Rezultatet: grupi i parë

Kostoja më e mirë dhe mesatarja nga 5 seed-et. Me të trasha është vlera më e mirë e rreshtit, veç për kolonat "më e mira" dhe veç për "mesatarja".

| Instanca | SA më e mira | SA mesatarja | GRASP më e mira | GRASP mesatarja | ILS më e mira | ILS mesatarja |
|---|---:|---:|---:|---:|---:|---:|
| `grf1` | **101.13** | 101.59 | **101.13** | **101.13** | **101.13** | **101.13** |
| `grf2` | **44.53** | 44.55 | **44.53** | **44.53** | **44.53** | **44.53** |
| `grf3` | **98.35** | 99.48 | **98.35** | **98.35** | **98.35** | **98.35** |
| `grf4` | **38.59** | **38.59** | **38.59** | **38.59** | **38.59** | **38.59** |
| `grf5` | **113.17** | 113.19 | **113.17** | **113.17** | **113.17** | **113.17** |
| `grf6` | **49.93** | **49.93** | **49.93** | **49.93** | **49.93** | **49.93** |
| `grf7` | 197.20 | 200.07 | 196.34 | 198.40 | **193.48** | **198.23** |
| `grf8` | 53.13 | 54.75 | **52.88** | 54.42 | **52.88** | **52.95** |
| `grf9` | 186.67 | 189.80 | 187.29 | 189.15 | **186.42** | **187.73** |
| `grf10` | 56.30 | 57.33 | 56.30 | 56.49 | **55.88** | **55.96** |
| `grf11` | 208.86 | 211.15 | 209.35 | 210.63 | **205.46** | **208.08** |
| `grf12` | **62.51** | 63.77 | 63.04 | 63.56 | 62.72 | **63.29** |
| `grf13` | **290.92** | **292.63** | 295.75 | 298.04 | 293.16 | 294.72 |
| `grf14` | 63.32 | 65.63 | 64.25 | 66.43 | **62.62** | **63.88** |
| `grf15` | 279.01 | 280.46 | **277.03** | **278.69** | 277.77 | 279.91 |
| `grf16` | 70.27 | 71.78 | 70.02 | 71.39 | **69.91** | **71.36** |
| `grf17` | 304.47 | 306.12 | 303.14 | 303.97 | **299.12** | **302.39** |
| `grf18` | **82.53** | 85.46 | 83.60 | **84.85** | 82.66 | 84.91 |
| `grf19` | **44.53** | 44.68 | **44.53** | **44.53** | **44.53** | **44.53** |
| `grf20` | 52.98 | 54.16 | **52.88** | 54.42 | **52.88** | **52.96** |
| `grf21` | 63.96 | 65.60 | 64.25 | 66.43 | **63.09** | **63.99** |

![Gap-i mesatar, grupi i parë](docs/figurat/gap_grupi1.png)

**Përmbledhje për 18 instancat unike:**

| | SA | GRASP | ILS |
|---|---:|---:|---:|
| Fitore sipas mesatares | 1 | 2 | **9** |
| Fitore sipas më të mirës | 3 | 1 | **7** |
| Gap-i mesatar ndaj zgjidhjes më të mirë të njohur | 2.49% | 2.20% | **1.56%** |
| Gap-i median | 2.08% | 2.24% | **1.03%** |
| Gap-i maksimal | 11.79% | 12.04% | **7.73%** |
| Provat që arritën zgjidhjen më të mirë të njohur | 24.4% | 34.4% | **41.1%** |
| Devijimi standard mesatar nga seed-et | 1.348 | **0.796** | 0.893 |

Në instancat e tjera ka barazim: 6 sipas mesatares (`grf1`–`grf6`) dhe 7 sipas më të mirës. Gap-i maksimal është i lartë te të tria, sepse post-optimizimi gjeti rekorde shumë më të mira në disa instanca të grupit të parë (p.sh. `grf18`: 80.58, ndërsa provat me 60 s mbeten rreth 82–85).

### 6.4 Rezultatet: grupi i dytë

Kostoja më e mirë dhe mesatarja nga 5 seed-et, me 60 s për provë. Me të trasha është vlera më e mirë e rreshtit, veç për "më e mira" dhe veç për "mesatarja".

| Instanca | n | Harqe | Marrëdhënie | SA më e mira | SA mesatarja | GRASP më e mira | GRASP mesatarja | ILS më e mira | ILS mesatarja |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `grf101` | 18 | 90 | 1 144 | **16.96** | **16.97** | 16.97 | **16.97** | 16.97 | **16.97** |
| `grf102` | 22 | 132 | 2 135 | 20.51 | 20.52 | **20.49** | **20.49** | 20.51 | 20.51 |
| `grf103` | 22 | 110 | 1 824 | 20.67 | 20.67 | **20.54** | **20.54** | 20.67 | 20.67 |
| `grf104` | 27 | 162 | 3 410 | **25.12** | 25.17 | 25.14 | **25.15** | **25.12** | 25.17 |
| `grf105` | 26 | 130 | 2 664 | **24.26** | 24.29 | **24.26** | **24.26** | **24.26** | **24.26** |
| `grf106` | 32 | 192 | 4 985 | **29.57** | 29.67 | **29.57** | 29.65 | **29.57** | **29.63** |
| `grf107` | 37 | 222 | 6 860 | **34.22** | 34.29 | **34.22** | 34.24 | **34.22** | **34.22** |
| `grf108` | 37 | 222 | 6 860 | 34.24 | 34.26 | 34.21 | 34.30 | **34.20** | **34.20** |
| `grf109` | 37 | 222 | 6 860 | 34.34 | 34.38 | **34.28** | **34.29** | **34.28** | 34.31 |
| `grf110` | 37 | 222 | 6 860 | **34.32** | 34.39 | **34.32** | **34.33** | **34.32** | **34.33** |
| `grf111` | 42 | 252 | 9 035 | **38.74** | 38.91 | 38.78 | **38.85** | 38.77 | 38.87 |
| `grf112` | 50 | 350 | 15 168 | 46.14 | 46.20 | 46.13 | 46.18 | **46.10** | **46.14** |
| `grf113` | 58 | 464 | 23 583 | 53.44 | 53.51 | 53.46 | 53.49 | **53.32** | **53.35** |
| `grf114` | 66 | 594 | 34 640 | 60.80 | 60.84 | 60.74 | 60.80 | **60.65** | **60.67** |
| `grf115` | 74 | 740 | 48 699 | 67.87 | 68.06 | 67.94 | 68.01 | **67.75** | **67.88** |
| `grf116` | 82 | 902 | 66 120 | 75.23 | 75.33 | 75.22 | 75.30 | **75.04** | **75.09** |
| `grf117` | 52 | 312 | 14 285 | 48.10 | 48.25 | 48.08 | **48.13** | **48.05** | 48.14 |
| `grf118` | 62 | 434 | 23 988 | 57.02 | 57.20 | 57.00 | 57.09 | **56.92** | **56.96** |
| `grf119` | 72 | 576 | 37 303 | 66.21 | 66.33 | 66.15 | 66.23 | **66.09** | **66.14** |
| `grf120` | 82 | 738 | 54 800 | 75.39 | 75.58 | 75.42 | 75.46 | **75.29** | **75.44** |
| `grf121` | 92 | 920 | 77 049 | 84.38 | 84.51 | 84.48 | 84.51 | **84.20** | **84.29** |
| `grf122` | 102 | 1 122 | 104 620 | 93.56 | 93.72 | 93.54 | 93.66 | **93.42** | **93.48** |
| `grf123` | 62 | 372 | 20 735 | 57.24 | 57.38 | **57.12** | 57.25 | 57.14 | **57.19** |
| `grf124` | 74 | 518 | 34 824 | 68.11 | 68.29 | 68.16 | 68.19 | **68.02** | **68.07** |
| `grf125` | 86 | 688 | 54 159 | 79.08 | 79.25 | 78.96 | 79.08 | **78.88** | **78.91** |
| `grf126` | 98 | 882 | 79 568 | 89.86 | 90.13 | 89.98 | 90.07 | **89.78** | **89.86** |
| `grf127` | 110 | 1 100 | 111 879 | 100.85 | 100.95 | 100.74 | 100.91 | **100.63** | **100.77** |
| `grf128` | 122 | 1 342 | 151 920 | 111.48 | 111.81 | 111.82 | 111.88 | **111.39** | **111.49** |
| `grf129` | 72 | 432 | 28 385 | 66.42 | 66.63 | 66.43 | 66.51 | **66.21** | **66.22** |
| `grf130` | 86 | 602 | 47 676 | 79.20 | 79.34 | 79.12 | 79.21 | **78.90** | **79.00** |
| `grf131` | 100 | 800 | 74 151 | 91.88 | 92.05 | 91.86 | 91.97 | **91.68** | **91.78** |
| `grf132` | 114 | 1 026 | 108 944 | 104.64 | 104.85 | 104.60 | 104.67 | **104.37** | **104.45** |
| `grf133` | 128 | 1 280 | 153 189 | 117.35 | 117.41 | 117.17 | 117.32 | **117.07** | **117.13** |
| `grf134` | 142 | 1 562 | 208 020 | 130.11 | 130.20 | 130.06 | 130.19 | **129.75** | **129.91** |

![Gap-i mesatar, grupi i dytë](docs/figurat/gap_grupi2.png)

Në grupin e dytë të tria algoritmet janë shumë afër: asnjë instancë nuk ka gap mesatar mbi 0.71%. ILS-i ka shtyllën më të ulët në shumicën e instancave, sidomos te ato të mëdha (`grf112`–`grf134`). Te instancat e vogla (`grf102`, `grf103`) GRASP-i është më i miri, sepse ndërton shumë rrugë të ndryshme dhe e gjen optimumin në çdo provë.

**Përmbledhje për 34 instancat e grupit të dytë:**

| | SA | GRASP | ILS |
|---|---:|---:|---:|
| Fitore sipas mesatares | 0 | 6 | **25** |
| Fitore sipas më të mirës | 2 | 3 | **23** |
| Gap-i mesatar ndaj zgjidhjes më të mirë të njohur | 0.44% | 0.32% | **0.20%** |
| Gap-i median | 0.46% | 0.35% | **0.19%** |
| Gap-i maksimal | 0.96% | 0.78% | **0.63%** |
| Provat që arritën zgjidhjen më të mirë të njohur | 5.3% | 11.2% | **11.8%** |
| Devijimi standard mesatar nga seed-et | 0.089 | 0.049 | **0.042** |

Në 3 instanca ka barazim sipas mesatares dhe në 6 sipas më të mirës.

**Përmbledhje për të gjitha 52 instancat unike (18 + 34):**

| | SA | GRASP | ILS |
|---|---:|---:|---:|
| Fitore sipas mesatares | 1 | 8 | **34** |
| Fitore sipas më të mirës | 5 | 4 | **30** |
| Gap-i mesatar ndaj zgjidhjes më të mirë të njohur | 1.15% | 0.97% | **0.67%** |
| Gap-i median | 0.52% | 0.38% | **0.21%** |
| Gap-i maksimal | 11.79% | 12.04% | **7.73%** |
| Provat që arritën zgjidhjen më të mirë të njohur | 11.9% | 19.2% | **21.9%** |
| Devijimi standard mesatar nga seed-et | 0.525 | **0.308** | 0.337 |

Barazim ka në 9 instanca sipas mesatares dhe në 13 sipas më të mirës.

### 6.5 Qëndrueshmëria dhe numri i iteracioneve

![Shpërndarja e gap-it](docs/figurat/boxplot_gap.png)

Në grupin e parë kutitë janë më të gjera, pra rezultatet varen më shumë nga seed-i dhe nga instanca. Në grupin e dytë kutitë janë të ngushta dhe të ulëta te të tria, me ILS-in më poshtë.

Devijimi standard i kostos nga 5 seed-et në grupin e parë (për `grf1`–`grf6` është pothuajse 0 te të tria):

| Instanca | SA | GRASP | ILS |
|---|---:|---:|---:|
| `grf7` | 2.49 | 1.47 | 2.67 |
| `grf8` | 1.87 | 0.96 | 0.11 |
| `grf9` | 2.75 | 1.18 | 0.94 |
| `grf10` | 0.75 | 0.42 | 0.19 |
| `grf11` | 2.07 | 1.02 | 2.19 |
| `grf12` | 0.85 | 0.40 | 0.45 |
| `grf13` | 1.65 | 1.91 | 1.40 |
| `grf14` | 2.26 | 2.29 | 1.28 |
| `grf15` | 1.75 | 1.76 | 1.75 |
| `grf16` | 1.38 | 1.37 | 0.94 |
| `grf17` | 1.99 | 0.54 | 2.48 |
| `grf18` | 2.94 | 1.01 | 1.68 |

Numri mesatar i iteracioneve në 60 s:

| Instanca | n | SA | GRASP | ILS |
|---|---:|---:|---:|---:|
| `grf1` | 20 | 2 497 260 | 832 | 727 |
| `grf5` | 20 | 5 324 540 | 2 472 | 2 319 |
| `grf7` | 40 | 1 053 280 | 29 | 26 |
| `grf9` | 40 | 2 314 840 | 86 | 74 |
| `grf11` | 40 | 2 783 160 | 93 | 87 |
| `grf13` | 60 | 568 280 | 5 | 4 |
| `grf15` | 60 | 1 781 100 | 17 | 15 |
| `grf17` | 60 | 1 633 500 | 11 | 11 |
| `grf101` | 18 | 8 622 320 | 8 371 | 12 556 |
| `grf110` | 37 | 8 481 640 | 1 340 | 2 271 |
| `grf116` | 82 | 5 185 660 | 53 | 79 |
| `grf122` | 102 | 5 231 940 | 32 | 47 |
| `grf128` | 122 | 5 275 900 | 23 | 33 |
| `grf134` | 142 | 5 361 020 | 16 | 24 |

SA bën miliona iteracione të lira. GRASP-i dhe ILS-i bëjnë vetëm dhjetëra deri në mijëra, sepse secili përmban një kërkim lokal të plotë. Në instancat me n = 60 (`grf13`, `grf14`) janë vetëm 4–5 iteracione në minutë, dhe megjithatë ILS-i jep rezultate të mira. Kjo tregon se cilësia e lagjes (segmentet e gjata) ka më shumë rëndësi se numri i iteracioneve. Në grafet e rralla SA "bën" miliona iteracione, por shumica e lëvizjeve hidhen menjëherë, sepse krijojnë harqe që nuk ekzistojnë.

![Konvergjenca te grf13](docs/figurat/konvergjenca_grf13.png)

![Konvergjenca te grf134](docs/figurat/konvergjenca_grf134.png)

Grafikët e konvergjencës tregojnë si ulet kostoja më e mirë me kohën (mesatarja e 5 seed-eve). SA ka zgjidhje që nga sekonda 0 dhe ulet gradualisht. GRASP-i dhe ILS-i fillojnë pas disa sekondash, sepse kërkimi i parë lokal zgjat, por fillojnë nga kosto shumë më e ulët. Te `grf13` SA-ja ia del ta kalojë ILS-in në fund (mesatarja 292.63 kundrejt 294.72), që është një nga rastet e rralla kur numri i madh i iteracioneve fiton.

### 6.6 Efekti i pikënisjes greedy

Eksperimentet u bënë dy herë: një herë kur SA dhe ILS niseshin nga rruga e backtracking-ut, dhe një herë me pikënisjen greedy (seksioni 4.2), me të njëjtat kushte. GRASP-i nuk e përdor pikënisjen, prandaj rezultatet e tij mbetën praktikisht të njëjta. Provat e para ruhen te `results/pa_pikenisje_greedy/`.

![Para dhe pas pikënisjes greedy](docs/figurat/para_pas_pikenisjes.png)

Kostoja mesatare te tri instancat ku problemi ishte më i madh:

| Instanca | SA para | SA pas | ILS para | ILS pas | GRASP | Rekordi |
|---|---:|---:|---:|---:|---:|---:|
| `grf111` | 42.10 | 38.91 | 41.45 | 38.87 | 38.85 | 38.74 |
| `grf113` | 56.27 | 53.51 | 55.60 | 53.35 | 53.49 | 53.29 |
| `grf133` | 127.05 | 117.41 | 124.61 | 117.13 | 117.32 | 116.78 |

- **Në grupin e dytë** përmirësimi është i madh: gap-i mesatar i SA-së ra nga 1.06% në 0.44% dhe i ILS-it nga 0.75% në 0.20%. Te tri instancat e tabelës SA dhe ILS kaluan nga 4–9% larg në pothuajse të njëjtin nivel me GRASP-in, dhe ILS-i tani është më i miri edhe aty.
- **Në grupin e parë** efekti është i përzier. SA-ja u përmirësua (2.96% → 2.49%, më mirë në 10 instanca dhe më keq në 5), ndërsa ILS-i mbeti afërsisht i njëjtë (1.46% → 1.56%, më mirë në 5 dhe më keq në 6). Në grafe të dendura backtracking-u gjen zakonisht rrugë të mira, dhe kërkimi lokal i ILS-it e zhduk shpejt dallimin e pikënisjes.
- Pikënisja greedy ka edhe një anë negative: të 5 provat nisin nga e njëjta rrugë, prandaj diversiteti është më i vogël. Te instancat e vogla me optimum të provuar kjo u duk (seksioni 6.8).

Pra mësimi kryesor është se **në grafe të rralla cilësia e pikënisjes vendos shumë**, sepse lëvizjet e lejuara janë pak dhe kërkimi nuk largohet lehtë nga zona ku nis.

### 6.7 Krahasimi me versionin e parë

Versioni i parë kishte vetëm SA dhe vetëm grupin e parë të instancave, me segmente 1–3 dhe vlerësim të plotë, 500 000 iteracione ose 60 s, dhe u ekzekutua në kompjuter tjetër. Rezultatet e tij ruhen te `results/sa_v1/`.

| Instanca | SA v1 | Më e mira e re (60 s) | Algoritmi | Përmirësimi ndaj SA v1 |
|---|---:|---:|---|---:|
| `grf1` | 101.13 | 101.13 | SA/GRASP/ILS | +0.00% |
| `grf2` | 44.53 | 44.53 | SA/GRASP/ILS | +0.00% |
| `grf3` | 98.35 | 98.35 | SA/GRASP/ILS | +0.00% |
| `grf4` | 38.59 | 38.59 | SA/GRASP/ILS | +0.00% |
| `grf5` | 113.17 | 113.17 | SA/GRASP/ILS | +0.00% |
| `grf6` | 49.93 | 49.93 | SA/GRASP/ILS | +0.00% |
| `grf7` | 193.95 | 193.48 | ILS | +0.24% |
| `grf8` | 55.83 | 52.88 | GRASP/ILS | +5.28% |
| `grf9` | 189.24 | 186.42 | ILS | +1.49% |
| `grf10` | 56.75 | 55.88 | ILS | +1.53% |
| `grf11` | 212.64 | 205.46 | ILS | +3.38% |
| `grf12` | 63.92 | 62.51 | SA | +2.21% |
| `grf13` | 295.75 | 290.92 | SA | +1.63% |
| `grf14` | 63.81 | 62.62 | ILS | +1.86% |
| `grf15` | 283.88 | 277.03 | GRASP | +2.41% |
| `grf16` | 70.03 | 69.91 | ILS | +0.17% |
| `grf17` | 303.24 | 299.12 | ILS | +1.36% |
| `grf18` | 87.12 | 82.53 | SA | +5.27% |

Përmirësimi është në 12 nga 18 instancat, deri në 5.28% (`grf8`). Në 6 instancat e vogla (n = 20) të gjitha versionet gjejnë të njëjtën kosto, që për `grf4` dhe `grf6` është optimumi i provuar.

### 6.8 Krahasimi me optimumin e provuar (Branch and Bound)

Për instancat e vogla u përdor një metodë ekzakte (`src/ekzakt.py`). Rruga ndërtohet me kërkim në thellësi nga nyja 0 dhe kostoja e çdo harku llogaritet me trigger-at e prefiksit. Fëmijët provohen nga më i liri, dhe një degë pritet kur kufiri i poshtëm arrin kufirin e sipërm (zgjidhjen më të mirë të njohur). Kufiri i poshtëm është:

kosto_deri_tash + max( Σ min_hyrje(v), Σ min_dalje(w) )

ku shumat janë mbi nyjet që kanë ende nevojë për një hark hyrës (nyjet e pavizituara dhe 0), përkatësisht dalës (nyjet e pavizituara dhe nyja aktuale). min_hyrje dhe min_dalje janë kostot më të vogla të mundshme, duke përfshirë edhe kostot nga trigger-at. Kufiri është i vlefshëm sepse të gjitha kostot janë ≥ 0. Kur kërkimi mbaron pa u ndërprerë, kostoja e gjetur është **optimumi i provuar**.

Me kufi 120 s për instancë:

| Instanca | n | Harqe | **Optimumi** | Koha e B&B | Nyje të vizituara | SA (nga 5) | GRASP | ILS |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `grf4` | 20 | 300 | **38.59** | 31.5 s | 42 087 613 | 5/5 | 5/5 | 5/5 |
| `grf6` | 20 | 200 | **49.93** | 11.0 s | 9 830 104 | 5/5 | 5/5 | 5/5 |
| `grf101` | 18 | 90 | **16.96** | 0.1 s | 104 709 | 2/5 | 0/5 | 0/5 |
| `grf102` | 22 | 132 | **20.49** | 2.4 s | 2 227 198 | 0/5 | 5/5 | 0/5 |
| `grf103` | 22 | 110 | **20.54** | 0.4 s | 401 448 | 0/5 | 5/5 | 0/5 |
| `grf104` | 27 | 162 | **25.12** | 25.0 s | 23 035 382 | 2/5 | 0/5 | 1/5 |
| `grf105` | 26 | 130 | **24.26** | 4.1 s | 3 772 338 | 2/5 | 5/5 | 5/5 |
| **Gjithsej** | | | | | | **16/35** | **25/35** | **16/35** |

Kolonat e fundit tregojnë në sa nga 5 provat (60 s) secili algoritëm e arriti optimumin. **Në të 7 instancat të paktën një algoritëm e gjeti optimumin**, dhe zgjidhja më e mirë e njohur përputhet me optimumin e provuar. Në këto instanca të vogla GRASP-i ishte më i besueshmi (25 nga 35 prova): kur instanca është e vogël, ndërtimi i mijëra rrugëve të ndryshme e gjen optimumin. Te SA dhe ILS, me pikënisjen e re, numri ra nga 19 dhe 21 në 16, sepse të 5 provat nisin nga e njëjta rrugë greedy (seksioni 6.6). Gap-i i tyre këtu mbetet nën 0.7%.

Te 7 instanca të tjera Branch and Bound u ndërpre pas 120 s, pa e provuar optimumin:

| Instanca | n | Harqe | Më e mira që gjeti B&B | Nyje të vizituara |
|---|---:|---:|---:|---:|
| `grf1` | 20 | 300 | 101.13 | 116 344 000 |
| `grf2` | 20 | 300 | 44.53 | 108 618 000 |
| `grf3` | 20 | 300 | 98.35 | 158 728 000 |
| `grf5` | 20 | 200 | 113.17 | 110 074 000 |
| `grf106` | 32 | 192 | 29.57 | 104 852 000 |
| `grf107` | 37 | 222 | 34.22 | 97 846 000 |
| `grf108` | 37 | 222 | 34.20 | 103 532 000 |

Në këto raste B&B nuk gjeti asnjë zgjidhje më të mirë se rekordi i metaheuristikave (kufiri i sipërm), edhe pas mbi 100 milionë nyjeve. Vështirësia nuk varet vetëm nga n: `grf4` dhe `grf6` mbaruan, ndërsa `grf1`, `grf2`, `grf3` dhe `grf5`, me po 20 nyje, jo. Sa degë priten varet nga sa afër është kufiri i poshtëm me koston e vërtetë, dhe kjo ndryshon nga instanca në instancë.

Kjo e konfirmon në praktikë atë që thamë në seksionin 2: metodat ekzakte bëhen të papërdorshme shumë shpejt kur rritet madhësia, prandaj nevojiten metaheuristikat. Rezultatet janë te `results/ekzakt/rezultatet.csv`.

### 6.9 A janë dallimet statistikisht të rëndësishme?

Me vetëm 5 seed-e, një dallim i vogël mes algoritmeve mund të jetë rastësi. Prandaj u përdorën dy teste joparametrike (`src/statistika.py`), sepse kostot nuk kanë shpërndarje normale. Për çdo instancë u mor kostoja mesatare e 5 provave.

- **Testi i Friedman-it** kontrollon nëse të tre algoritmet kanë të njëjtën performancë. Algoritmet renditen 1–3 në çdo instancë dhe krahasohen rangjet mesatare.
- **Testi Wilcoxon (signed-rank)** krahason dy algoritme çift për çift. P-vlerat korrigjohen me metodën **Holm**, sepse bëhen 3 krahasime.

| Grupi | Instanca | Rangu mesatar SA / GRASP / ILS | p (Friedman) |
|---|---:|---|---:|
| I parë | 18 | 2.72 / 1.89 / **1.39** | 5.5·10⁻⁵ |
| I dytë | 34 | 2.84 / 1.88 / **1.28** | 4.7·10⁻¹⁰ |
| Të dy | 52 | 2.80 / 1.88 / **1.32** | 2.6·10⁻¹⁴ |

| Krahasimi (të dy grupet) | I pari më i mirë | I dyti më i mirë | Barazim | p (Holm) |
|---|---:|---:|---:|---:|
| SA – GRASP | 5 | 45 | 2 | 2.0·10⁻⁶ |
| SA – ILS | 3 | 46 | 3 | 6.6·10⁻⁸ |
| GRASP – ILS | 8 | 36 | 8 | 3.8·10⁻⁶ |

Të gjitha p-vlerat janë nën 0.05, edhe kur grupet shikohen veç e veç (p.sh. GRASP–ILS: p = 0.030 te grupi i parë dhe p = 4.9·10⁻⁵ te i dyti). Pra renditja **ILS > GRASP > SA** nuk është rastësi. Krahasuar me ekzekutimin e parë, dallimi mes ILS-it dhe GRASP-it u bë shumë më i qartë në grupin e dytë, sepse pikënisja greedy i hoqi tri instancat ku ILS-i dështonte. Rezultatet e plota janë te `results/statistika.csv`.

## 7. Post-optimizimi: zgjidhjet më të mira të njohura

Pas eksperimenteve u bë edhe një hap i veçantë post-optimizimi (`python src/main.py te_gjitha --permireso`). Për çdo instancë merret zgjidhja më e mirë e njohur (nga SA, GRASP, ILS, SA v1 ose rekordet e mëparshme) dhe ILS-i niset prej saj me 4 seed-e paralelisht. Nëse raundi e përmirëson rekordin, raundi tjetër nis nga rekordi i ri. U bënë dy ekzekutime njëri pas tjetrit: i pari me 60 s për raund dhe deri në 3 raunde, i dyti me **120 s për raund dhe deri në 5 raunde**, duke vazhduar nga rekordet e të parit. Historia e çdo raundi ruhet te `results/me_te_mirat_e_njohura/historia.csv`, kurse rekordet te `results/me_te_mirat_e_njohura/`.

**Këto rezultate nuk krahasohen me tabelat e seksionit 6.** Post-optimizimi merr shumë më shumë kohë gjithsej dhe nis nga rezultatet e algoritmeve, prandaj nuk është krahasim i drejtë mes algoritmeve. Rezultatet e `results/sa`, `grasp` dhe `ils` nuk preken.

Instancat ku rekordi është më i mirë se më e mira e provave me 60 s:

| Instanca | Më e mira e algoritmeve (60 s) | Burimi | **Rekordi** | Përmirësimi |
|---|---:|---|---:|---:|
| `grf7` | 193.48 | ILS | **191.29** | 1.13% |
| `grf9` | 186.42 | ILS | **183.35** | 1.65% |
| `grf11` | 205.46 | ILS | **204.01** | 0.71% |
| `grf12` | 62.51 | SA | **62.36** | 0.24% |
| `grf13` | 290.92 | SA | **288.73** | 0.75% |
| `grf14` | 62.62 | ILS | **62.04** | 0.93% |
| `grf15` | 277.03 | GRASP | **275.87** | 0.42% |
| `grf16` | 69.91 | ILS | **68.43** | 2.12% |
| `grf17` | 299.12 | ILS | **296.24** | 0.96% |
| `grf18` | 82.53 | SA | **80.58** | 2.36% |
| `grf109` | 34.28 | GRASP/ILS | **34.24** | 0.12% |
| `grf110` | 34.32 | SA/GRASP/ILS | **34.31** | 0.03% |
| `grf112` | 46.10 | ILS | **46.06** | 0.09% |
| `grf113` | 53.32 | ILS | **53.29** | 0.06% |
| `grf114` | 60.65 | ILS | **60.59** | 0.10% |
| `grf116` | 75.04 | ILS | **74.96** | 0.11% |
| `grf117` | 48.05 | ILS | **47.98** | 0.15% |
| `grf118` | 56.92 | ILS | **56.88** | 0.07% |
| `grf119` | 66.09 | ILS | **66.01** | 0.12% |
| `grf120` | 75.29 | ILS | **75.13** | 0.21% |
| `grf121` | 84.20 | ILS | **84.06** | 0.17% |
| `grf122` | 93.42 | ILS | **93.22** | 0.21% |
| `grf123` | 57.12 | GRASP | **57.03** | 0.16% |
| `grf124` | 68.02 | ILS | **67.95** | 0.10% |
| `grf126` | 89.78 | ILS | **89.68** | 0.11% |
| `grf127` | 100.63 | ILS | **100.45** | 0.18% |
| `grf129` | 66.21 | ILS | **66.18** | 0.05% |
| `grf130` | 78.90 | ILS | **78.89** | 0.01% |
| `grf131` | 91.68 | ILS | **91.41** | 0.29% |
| `grf132` | 104.37 | ILS | **104.22** | 0.14% |
| `grf133` | 117.07 | ILS | **116.78** | 0.25% |
| `grf134` | 129.75 | ILS | **129.49** | 0.20% |

Gjithsej u përmirësuan **32 nga 52** instancat unike: 10 në grupin e parë (deri në 2.36%, te `grf18`) dhe 22 në të dytin (deri në 0.29%, te `grf131`). Ekzekutimi i dytë, me raunde më të gjata, gjeti edhe 7 rekorde të reja mbi ato të të parit (më i madhi te `grf11`, 0.71%). Përmirësimet në grupin e dytë janë më të vogla, sepse aty algoritmet ishin tashmë shumë afër njëri-tjetrit. Kjo tregon se ILS-i nga një pikënisje e mirë mund ta përmirësojë zgjidhjen më tej: koha nuk harxhohet për të arritur te zona e mirë.

## 8. Diskutim

- **ILS** del më i miri në përgjithësi: mesatarja më e mirë në 34 nga 52 instanca, gap-i mesatar dhe median më i ulët, dhe renditja më e mirë në testet statistikore. Kombinimi i lagjes së plotë (segmente të çfarëdo gjatësie) me perturbim të vogël e lejon të dalë nga optimumet lokale pa e humbur strukturën e mirë të zgjidhjes.
- **GRASP-i** është i dyti dhe më i qëndrueshmi. Pati mesataren më të mirë te `grf15`, instanca me më shumë marrëdhënie trigger (4.5 milionë), dhe e gjeti optimumin në çdo provë te `grf102`, `grf103` dhe `grf105`. Ndërtimi që i llogarit trigger-at që në fillim i jep pika nisjeje të mira dhe të ndryshme. Dobësia e tij është që iteracionet nuk mësojnë nga njëra-tjetra.
- **SA** bën shumë më shumë iteracione, por me lëvizje të rastit. Ka mesataren më të keqe dhe luhatet më shumë nga seed-i në seed, por te disa instanca të dendura (`grf12`, `grf13`, `grf18`) gjeti koston më të mirë nga 60 s.
- **Pikënisja.** Ndryshimi më i dobishëm i projektit ishte pikënisja greedy (seksioni 6.6). Në grafe të rralla ajo i hoqi dështimet e mëdha të SA-së dhe ILS-it, ndërsa në grafe të dendura efekti ishte i vogël. Ana negative është diversiteti më i vogël: të 5 provat nisin nga e njëjta rrugë, dhe te instancat më të vogla kjo e uli numrin e provave që e gjetën optimumin.
- **Dallimi mes grupeve.** Në grafet e dendura (grupi i parë) dallimet mes algoritmeve janë më të mëdha dhe rezultatet varen më shumë nga seed-i. Në grafet e rralla (grupi i dytë) të tria janë brenda 1% nga rekordi në çdo instancë, dhe ILS-i fiton në 25 nga 34.
- Rezultatet për `grf19`–`grf21` dalin pothuajse të njëjta me ato të kopjeve të tyre, gjë që konfirmon që algoritmet janë të qëndrueshme. Dallimet e vogla vijnë nga koha: me kufi kohor, numri i iteracioneve ndryshon pak nga një ekzekutim në tjetrin.

### Kufizimet

- Algoritmet janë heuristika dhe nuk garantojnë optimumin global. Optimumi u provua vetëm për 7 instanca të vogla.
- Validuesi zyrtar i konkursit (*Test a Solution*) nuk mund të përdorej, sepse pas përfundimit të garës portali nuk ofron më instanca për testim. Zgjidhjet u verifikuan me vlerësuesin e programit dhe me një vlerësues të dytë të pavarur, që i zbatojnë rregullat e konkursit.
- Kufiri kohor e bën rezultatin të varur nga shpejtësia e kompjuterit, prandaj të gjitha provat përfundimtare u bënë në të njëjtin ekzekutim në Kaggle.
- `grf15` dhe `grf16` janë shumë të mëdha për GitHub. Për riprodhim duhet të shtohen veçmas (në Kaggle si Dataset).
- Python-i i pastër e kufizon shpejtësinë. Një version me numba ose në gjuhë të kompiluar do të bënte shumë më shumë iteracione.

## 9. Përfundim

U implementuan dhe u krahasuan tre metaheuristika për Trigger Arc TSP mbi të njëjtën bazë kodi: leximi me tabelë kompakte të trigger-ave, vlerësimi i pjesshëm me ndërprerje të hershme, lëvizjet 3-opt që e ruajnë drejtimin, ndërtimi me rregullin e Warnsdorff-it dhe prerje për grafe të rralla, dhe pikënisja greedy për SA dhe ILS. Në të 55 instancat e konkursit, me kohë të barabartë, **ILS dha rezultatet më të mira** (mesatarja më e mirë në 34 nga 52 instanca unike, gap mesatar 0.67%), **GRASP-i ishte i dyti dhe më i qëndrueshmi**, ndërsa SA-ja ishte e treta. Testet Friedman dhe Wilcoxon (seksioni 6.9) tregojnë që renditja ILS > GRASP > SA është statistikisht e rëndësishme (p < 0.05). Pikënisja greedy e uli gap-in e ILS-it në grafet e rralla nga 0.75% në 0.20%. Krahasuar me versionin e parë, kostot më të mira u përmirësuan deri në 5.28%, dhe me post-optimizim u gjetën rekorde të reja në 32 instanca. Në 7 instancat e vogla ku optimumi u provua me Branch and Bound, zgjidhja më e mirë e njohur është pikërisht optimumi. Matja empirike tregoi që vlerësimi i kostos rritet përafërsisht si n^1.39, nën kufirin teorik O(n²).

Hapa të mundshëm më tej: disa pikënisje të ndryshme për SA dhe ILS (një për çdo seed), që të ruhet diversiteti; *path relinking* te GRASP-i; dhe një version më i shpejtë i funksionit të kostos (numba).

## Si riprodhohen rezultatet

```bash
python src/main.py te_gjitha --koha 60 --procese 4                 # të tria algoritmet
python src/main.py te_gjitha --permireso --koha 60 --raunde 3      # post-optimizimi, ekzekutimi i parë
python src/main.py te_gjitha --permireso --koha 120 --raunde 5     # post-optimizimi, ekzekutimi i dytë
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
