"""
Matja empirike e kompleksitetit të llogaritjes së kostos (Python dhe C).

    python src/kompleksiteti.py
Për çdo instancë matet koha mesatare e një vlerësimi të plotë të kostos
(në rrugë të rastit) dhe vizatohet koha kundrejt n në shkallë log-log.
Pjerrësia e drejtëzës jep eksponentin e përafërt: pritet ~2 (O(n²)) në rastin
më të keq, por pak më pak në praktikë, sepse kërkimi mbrapa ndalet te trigger-i
i parë që gjen. Nëse pjesa në C është e kompiluar, matet edhe ajo.
Rezultati: results/kompleksiteti.csv dhe docs/figurat/kompleksiteti.png
"""
import csv
import random
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np               # noqa: E402

from instanca import ngarko                   # noqa: E402
from kosto import vlereso_nga                 # noqa: E402
from levizjet import levizje_e_rastit         # noqa: E402
from ndertimi import nderto_rruge_fillestare  # noqa: E402
import shpejt                                 # noqa: E402

DOSJA = Path(__file__).resolve().parent.parent
KOPJE = {"grf15", "grf16", "grf19", "grf20", "grf21"}   # grf15/16 janë shumë të mëdha për Git


def rrugat_e_rastit(ktx):
    g = random.Random(1)
    r = nderto_rruge_fillestare(ktx.n, ktx.harqet)
    rrugat = [r]
    while len(rrugat) < 20:
        x = levizje_e_rastit(rrugat[-1], ktx.hs, g, max(3, ktx.n // 2))
        if x:
            rrugat.append(x[0])
    return rrugat


def mat(ktx, rrugat, provat=300):
    fillimi = time.perf_counter()
    for i in range(provat):
        vlereso_nga(ktx, None, rrugat[i % len(rrugat)], 0, bosh=True)
    return (time.perf_counter() - fillimi) / provat * 1000   # ms


def main():
    rreshtat = []
    for p in sorted((DOSJA / "instances").glob("grf*.txt"), key=lambda p: int(p.stem[3:])):
        if p.stem in KOPJE:
            continue
        ktx = ngarko(p)
        rrugat = rrugat_e_rastit(ktx)
        rreshti = {"instanca": p.stem, "n": ktx.n, "m": ktx.m, "ms": mat(ktx, rrugat)}
        if shpejt.aktive():
            rreshti["ms_c"] = shpejt.mat_kohen_c(ktx, rrugat, 20000) * 1000
        rreshtat.append(rreshti)
        print(f"{p.stem:7s} n={ktx.n:4d}  Python {rreshti['ms']:.4f} ms"
              + (f"   C {rreshti['ms_c']:.5f} ms" if "ms_c" in rreshti else ""))
    with open(DOSJA / "results" / "kompleksiteti.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rreshtat[0].keys()))
        w.writeheader()
        w.writerows(rreshtat)

    n = np.array([r["n"] for r in rreshtat], float)
    xs = np.linspace(n.min(), n.max(), 100)
    fig, ax = plt.subplots(figsize=(8, 4.6))
    seriet = [("ms", "Python", "#2a78d6")]
    if "ms_c" in rreshtat[0]:
        seriet.append(("ms_c", "C", "#eb6834"))
    eksponentet = {}
    for celesi, emri, ngjyra in seriet:
        t = np.array([r[celesi] for r in rreshtat])
        b, a = np.polyfit(np.log(n), np.log(t), 1)
        eksponentet[emri] = b
        ax.scatter(n, t, s=36, color=ngjyra, edgecolor="white", linewidth=1, zorder=3)
        ax.plot(xs, np.exp(a) * xs ** b, color=ngjyra, linewidth=2,
                label=f"{emri}: koha ∝ n^{b:.2f}")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("Numri i nyjeve n (shkallë log)")
    ax.set_ylabel("Koha e një vlerësimi (ms, shkallë log)")
    ax.set_title("Kompleksiteti empirik i llogaritjes së kostos")
    ax.grid(alpha=0.3, which="both")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.legend(frameon=False)
    fig.tight_layout()
    (DOSJA / "docs" / "figurat").mkdir(parents=True, exist_ok=True)
    fig.savefig(DOSJA / "docs" / "figurat" / "kompleksiteti.png", dpi=150)
    for emri, b in eksponentet.items():
        print(f"Eksponenti i përafërt ({emri}): {b:.2f}")


if __name__ == "__main__":
    main()
