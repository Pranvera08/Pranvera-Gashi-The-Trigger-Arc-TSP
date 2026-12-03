"""
Metodë ekzakte (Branch and Bound) për instanca të vogla.

Qëllimi: për instancat ku është e mundur, të gjendet OPTIMUMI i provuar dhe të
krahasohet me rezultatet e metaheuristikave. Për instancat e mëdha metoda nuk
mbaron në kohë të arsyeshme, gjë që tregon pse duhen metaheuristikat.

Kërkimi:
  - rruga ndërtohet nga nyja 0 me kërkim në thellësi (DFS); kostoja e çdo harku
    llogaritet me trigger-at e prefiksit (prefiksi është i fiksuar, pra kostoja
    është e saktë);
  - fëmijët provohen sipas kostos (më i liri i pari), që zgjidhjet e mira të
    gjenden herët dhe kufiri i sipërm të ulet shpejt;
  - kufiri i sipërm fillestar është zgjidhja më e mirë e njohur (nëse ekziston);
  - PRERJA: një degë braktiset nëse kufiri i poshtëm >= kufiri i sipërm.

Kufiri i poshtëm (i vlefshëm sepse të gjitha kostot janë >= 0):
  kosto_deri_tash + max( Σ min_hyrje(v),  Σ min_dalje(w) )
  ku v janë nyjet e pavizituara dhe 0 (secila duhet të marrë një hark hyrës),
  w janë nyjet e pavizituara dhe nyja aktuale (secila duhet të ketë një hark dalës),
  dhe min_hyrje / min_dalje është kostoja më e vogël e mundshme e një harku
  (kostoja bazë ose çdo kosto e re nga trigger-at).

Shembull:
    python src/ekzakt.py grf101 grf103 --koha 300
Rezultatet: results/ekzakt/rezultatet.csv dhe results/ekzakt/zgjidhjet/<inst>.txt
"""
import argparse
import csv
import sys
import time
from datetime import datetime
from pathlib import Path

from instanca import ngarko
from kosto import llogarit_koston

DOSJA = Path(__file__).resolve().parent.parent
INSTANCAT = DOSJA / "instances"
REZULTATET = DOSJA / "results"


class KohaMbaroi(Exception):
    pass


def kostot_minimale(ktx):
    """min_hyrje[v], min_dalje[u]: kostoja më e vogël e mundshme e një harku hyrës/dalës."""
    n, m, tabela, baze = ktx.n, ktx.m, ktx.tabela, ktx.kostot_baze
    min_harku = list(baze)
    for t in range(m):
        rr = t * m
        for a in range(m):
            v = tabela[rr + a]
            if v == v and v < min_harku[a]:
                min_harku[a] = v
    min_hyrje = [float("inf")] * n
    min_dalje = [float("inf")] * n
    for (u, v), a in ktx.hs.items():
        min_hyrje[v] = min(min_hyrje[v], min_harku[a])
        min_dalje[u] = min(min_dalje[u], min_harku[a])
    return min_hyrje, min_dalje


def branch_and_bound(ktx, kufiri_siperm=float("inf"), koha_max=300.0):
    """
    Kthen (rruga_me_e_mire, kosto, e_provuar, nyje_te_vizituara, sekonda).
    e_provuar = True nëse kërkimi mbaroi, pra kostoja është optimumi.
    Nëse asnjë rrugë nuk është më e mirë se kufiri fillestar, rruga është None.
    """
    n, hs, tabela, baze, m = ktx.n, ktx.hs, ktx.tabela, ktx.kostot_baze, ktx.m
    min_hyrje, min_dalje = kostot_minimale(ktx)
    sys.setrecursionlimit(max(1000, 10 * n))

    me_e_mira = [kufiri_siperm, None]
    vizituar = [False] * n
    vizituar[0] = True
    rruga = [0]
    rreshtat = []
    nyje = [0]
    fillimi = time.perf_counter()

    def kosto_harku(i):
        for rr in reversed(rreshtat):
            v = tabela[rr + i]
            if v == v:
                return v
        return baze[i]

    def kerko(u, kosto, sh_hyrje, sh_dalje):
        nyje[0] += 1
        if nyje[0] % 2000 == 0 and time.perf_counter() - fillimi > koha_max:
            raise KohaMbaroi
        if len(rruga) == n:
            if (u, 0) in hs:
                totali = kosto + kosto_harku(hs[(u, 0)])
                if totali < me_e_mira[0] - 1e-9:
                    me_e_mira[0] = totali
                    me_e_mira[1] = rruga + [0]
            return
        # kufiri i poshtëm
        if kosto + max(sh_hyrje + min_hyrje[0], sh_dalje + min_dalje[u]) >= me_e_mira[0] - 1e-9:
            return
        femijet = []
        for v in ktx.fqinjet[u]:
            if not vizituar[v]:
                i = hs[(u, v)]
                femijet.append((kosto_harku(i), v, i))
        femijet.sort()
        for c, v, i in femijet:
            if kosto + c >= me_e_mira[0] - 1e-9:
                break
            vizituar[v] = True
            rruga.append(v)
            rreshtat.append(i * m)
            kerko(v, kosto + c, sh_hyrje - min_hyrje[v], sh_dalje - min_dalje[v])
            rreshtat.pop()
            rruga.pop()
            vizituar[v] = False

    sh_hyrje = sum(min_hyrje[v] for v in range(1, n))
    sh_dalje = sum(min_dalje[v] for v in range(1, n))
    try:
        kerko(0, 0.0, sh_hyrje, sh_dalje)
        e_provuar = True
    except KohaMbaroi:
        e_provuar = False
    return me_e_mira[1], me_e_mira[0], e_provuar, nyje[0], time.perf_counter() - fillimi


def rekordi_i_njohur(ktx, emri):
    """Zgjidhja më e mirë e njohur nga metaheuristikat (për kufirin e sipërm)."""
    me_e_mira = None
    kandidatet = [REZULTATET / "me_te_mirat_e_njohura" / f"{emri}.txt"]
    kandidatet += [REZULTATET / a / "zgjidhjet" / f"{emri}.txt" for a in ("sa", "grasp", "ils")]
    for f in kandidatet:
        if f.exists():
            try:
                r = [int(x) for x in f.read_text(encoding="utf-8").split()]
                k = llogarit_koston(ktx, r)
            except (ValueError, OSError):
                continue
            if me_e_mira is None or k < me_e_mira[1]:
                me_e_mira = (r, k)
    return me_e_mira


def main():
    p = argparse.ArgumentParser(description="Branch and Bound për instanca të vogla")
    p.add_argument("instancat", nargs="+")
    p.add_argument("--koha", type=float, default=300.0, help="sekonda maksimale për instancë")
    a = p.parse_args()

    dosja = REZULTATET / "ekzakt"
    (dosja / "zgjidhjet").mkdir(parents=True, exist_ok=True)
    skedari = dosja / "rezultatet.csv"

    for emri in a.instancat:
        ktx = ngarko(INSTANCAT / f"{emri}.txt")
        rekordi = rekordi_i_njohur(ktx, emri)
        # kufiri i sipërm: rekordi + një tepricë e vogël, që të gjendet edhe një
        # rrugë me të njëjtën kosto dhe të ruhet si zgjidhje e provuar
        ks = rekordi[1] + 1e-6 if rekordi else float("inf")
        rruga, kosto, e_provuar, nyje, sek = branch_and_bound(ktx, ks, a.koha)

        if rruga is not None:
            llogarit_koston(ktx, rruga)                     # kontroll i plotë
            (dosja / "zgjidhjet" / f"{emri}.txt").write_text(
                " ".join(map(str, rruga)) + "\n", encoding="utf-8")
        elif rekordi:
            kosto = rekordi[1]                              # asgjë më e mirë se rekordi

        statusi = "optimum i provuar" if e_provuar else "ndërprerë (koha)"
        rek = f"{rekordi[1]:.2f}" if rekordi else ""
        print(f"{emri}: n={ktx.n}, {statusi}, kosto {kosto:.2f}, rekordi i metaheuristikave {rek}, "
              f"{nyje} nyje, {sek:.1f} s", flush=True)

        rreshti = {
            "instanca": emri, "n": ktx.n, "harqe": ktx.m,
            "kosto": f"{kosto:.2f}", "statusi": statusi,
            "rekordi_metaheuristik": rek,
            "metaheuristika_e_gjeti_optimumin": (
                ("po" if rekordi and abs(rekordi[1] - kosto) < 1e-6 else "jo") if e_provuar else ""),
            "nyje_te_vizituara": nyje, "sekonda": f"{sek:.1f}", "koha_max": a.koha,
            "data": datetime.now().strftime("%Y-%m-%d %H:%M"),
        }
        ka_koke = skedari.exists() and skedari.stat().st_size > 0
        with open(skedari, "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rreshti.keys()))
            if not ka_koke:
                w.writeheader()
            w.writerow(rreshti)


if __name__ == "__main__":
    main()
