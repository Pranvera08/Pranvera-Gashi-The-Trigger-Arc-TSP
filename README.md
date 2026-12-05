# Trigger Arc TSP

Projekt për lëndën Dizajni dhe Analiza e Algoritmeve.

## Qëllimi

Të gjejmë një cikël Hamiltonian me kosto sa më të vogël në një graf të drejtuar.
Kostoja e një harku mund të ndryshojë kur kalohet një hark tjetër që është
përcaktuar si trigger. Vlen vetëm trigger-i i fundit i kaluar para harkut.

## Algoritmet

| Algoritmi | Skedari | Ideja |
|---|---|---|
| Simulated Annealing (SA) | `src/sa.py` | Lëvizje të rastit (insertion + swap); pranon edhe zgjidhje më të këqija me probabilitet e^(-Δ/T) |
| GRASP | `src/grasp.py` | Ndërtim greedy i rastësishëm me RCL (me kosto të vërtetë me trigger-a) + kërkim lokal, i përsëritur |
| Iterated Local Search (ILS) | `src/ils.py` | Kërkim lokal → perturbim → kërkim lokal, duke ruajtur më të mirën |

Zgjidhja fillestare për SA dhe ILS është më e lira nga 50 ndërtime greedy që i llogarisin trigger-at (`nderto_pikenisjen` te `src/ndertimi.py`); backtracking-u me rregullin e Warnsdorff-it mbetet rezervë për grafe të rralla.

Ciklet më të rënda (vlerësimi i kostos, kërkimi lokal dhe cikli i SA-së) janë edhe në C (`src/shpejt.c`), me të njëjtën logjikë. Python-i e kompilon vetë me `gcc` herën e parë dhe e thërret me `ctypes`; kështu algoritmet bëjnë 20–50 herë më shumë iteracione. Nëse nuk ka `gcc` (p.sh. në Windows), përdoret automatikisht versioni në Python. `main.py` shkruan në fillim cili version po përdoret.

## Struktura

- `src/main.py`: pika hyrëse; ekzekuton algoritmet dhe ruan rezultatet
- `src/instanca.py`: leximi i instancës (tabela kompakte e trigger-ave) dhe përgatitja e indekseve
- `src/kosto.py`: llogaritja e kostos (vlerësim i pjesshëm + ndërprerje e hershme)
- `src/shpejt.c`, `src/shpejt.py`: pjesa e shpejtë në C dhe lidhja me Python (ctypes)
- `src/levizjet.py`: lëvizjet insertion/swap, perturbimi dhe kërkimi lokal
- `src/ndertimi.py`: pikënisja greedy, backtracking/Warnsdorff dhe ndërtimi i GRASP
- `src/sa.py`, `src/grasp.py`, `src/ils.py`: algoritmet
- `src/permireso.py`: post-optimizimi (ILS nga zgjidhja më e mirë e njohur)
- `src/ekzakt.py`: Branch and Bound për instanca të vogla (optimumi i provuar)
- `src/grafiket.py`: nxjerr grafikët e raportit te `docs/figurat/`
- `src/statistika.py`: testet statistikore (Friedman, Wilcoxon) → `results/statistika.csv`
- `src/kompleksiteti.py`: matja empirike e kohës së vlerësimit të kostos → `results/kompleksiteti.csv`
- `tests/test_projekti.py`: teste automatike
- `instances/`: instancat e konkursit MESS 2024: grupi i parë `grf1`–`grf21` (`grf15.txt` dhe `grf16.txt` janë shumë të mëdha dhe nuk ruhen në Git; `grf19`–`grf21` janë kopje të `grf2`, `grf8`, `grf14`) dhe grupi i dytë `grf101`–`grf134`
- `results/<algoritmi>/`: rezultatet për secilin algoritëm veç e veç (shih më poshtë)
- `results/krahasimi.csv`: krahasimi i tre algoritmeve për çdo instancë
- `results/me_te_mirat_e_njohura/`: rekordet e post-optimizimit
- `results/ekzakt/`: rezultatet e Branch and Bound
- `results/pa_pikenisje_greedy/`: provat para pikënisjes greedy (për krahasimin para/pas)
- `results/versioni_python/`: provat me Python të pastër, pa pjesën në C (për krahasimin Python/C)
- `results/sa_v1/`: rezultatet e versionit të parë (kodi i tij gjendet në historinë e Git-it)
- `notebooks/Trigger_Arc_TSP_Kaggle.ipynb`: e ekzekuton `main.py` në Kaggle dhe i analizon rezultatet (tabela dhe grafikë)
- `REPORT.md`: raporti i projektit

## Instalimi

Algoritmet kërkojnë vetëm Python 3.10 ose më të ri, pa librari shtesë; `gcc` është opsional (për pjesën në C). Për grafikët dhe testet statistikore:

```bash
py -m pip install -r requirements.txt
```

## Si ekzekutohet

Nevojitet Python 3.10+; nuk ka paketa shtesë.

```bash
python src/main.py grf7                          # të tria algoritmet, 5 seed-e, 60 s për provë
python src/main.py grf7 grf9 --alg sa grasp      # vetëm disa algoritme
python src/main.py te_gjitha --koha 30           # të gjitha instancat grf*
python src/main.py grf1 --seeds 1 2 3 --koha 10 --procese 4
```

- `--koha`: sekonda për çdo provë (seed); të gjitha algoritmet marrin kohë të barabartë
- `--seeds`: cilat seed-e (parazgjedhje 1 2 3 4 5)
- `--procese`: sa prova ekzekutohen paralelisht (parazgjedhje: numri i bërthamave)

## Branch and Bound, testet dhe grafikët

```bash
py src/ekzakt.py grf101 grf103 --koha 120     # optimumi i provuar për instanca të vogla
py -m unittest discover -s tests -v           # testet automatike
py src/grafiket.py                            # grafikët (kërkon pandas dhe matplotlib)
py src/statistika.py                          # testet statistikore (kërkon scipy)
py src/kompleksiteti.py                       # matja empirike e kompleksitetit
```

## Post-optimizimi ("përmirëso")

Pas eksperimenteve, zgjidhjet më të mira mund të përmirësohen edhe më shumë: ILS-i niset nga zgjidhja më e mirë e njohur për çdo instancë (nga SA, GRASP, ILS, SA v1 ose rekordi i mëparshëm), me disa seed-e paralelisht, në disa raunde.

```bash
python src/main.py te_gjitha --permireso --koha 60 --raunde 3      # ekzekutimi i parë
python src/main.py te_gjitha --permireso --koha 120 --raunde 5     # ekzekutimi i dytë
```

Rekordet ruhen te `results/me_te_mirat_e_njohura/` (`grf*.txt`, `historia.csv`, `permbledhja.csv`). Rezultatet e `results/sa`, `grasp` dhe `ils` nuk preken, prandaj krahasimi i algoritmeve mbetet i drejtë. Çdo ekzekutim i ri vazhdon nga rekordet e fundit.

## Ekzekutimi në Kaggle

Rezultatet përfundimtare janë marrë në Kaggle (CPU me 4 bërthama), me notebook-un `notebooks/Trigger_Arc_TSP_Kaggle.ipynb`:

1. *Create → New Notebook → File → Import Notebook* dhe zgjidh notebook-un.
2. *Settings → Internet: On*, që projekti të klonohet nga GitHub-i.
3. `grf15.txt` dhe `grf16.txt` shtohen si Dataset me *Add Input*.
4. *Save Version → Save & Run All*; rezultatet shkarkohen nga *Output* si `rezultatet.zip`.

Notebook-u në Kaggle: https://www.kaggle.com/code/pranveragashi18/trigger-arc-tsp-sa-grasp-ils-1

## Përmbledhja e rezultateve

55 instanca (21 të grupit të parë + 34 të grupit të dytë) × 3 algoritme × 5 seed-e, 60 s për provë (shih `REPORT.md` për detajet):

| | SA | GRASP | ILS |
|---|---:|---:|---:|
| Fitore sipas mesatares (52 instanca unike) | 6 | 3 | **31** |
| Gap-i mesatar ndaj zgjidhjes më të mirë të njohur | 0.62% | 0.59% | **0.23%** |
| Gap-i median | 0.21% | 0.32% | **0.08%** |

Rezultatet janë me pjesën në C (60 s, 5 seed-e, Kaggle). Me Python të pastër gap-i mesatar ishte 1.38% / 1.20% / 0.90%. Branch and Bound e provoi optimumin në 7 instanca të vogla, dhe zgjidhja më e mirë e njohur përputhet me të në të 7.

## Rezultatet

Për secilin algoritëm (`results/sa/`, `results/grasp/`, `results/ils/`):

- `provat.csv`: çdo provë: instanca, seed, koha, kostoja fillestare, kostoja, iteracionet
- `me_te_mirat.csv`: për çdo instancë: kostoja më e mirë, mesatarja, devijimi standard
- `konvergjenca.csv`: kostoja më e mirë me kalimin e kohës (për grafikë)
- `zgjidhjet/<instanca>.txt`: rruga më e mirë e gjetur ndonjëherë (zëvendësohet vetëm nëse gjendet më e mirë)

Çdo rrugë kontrollohet para ruajtjes: cikël Hamiltonian, harqe që ekzistojnë, kosto e rillogaritur.