"""
Nxjerr grafikët e raportit nga rezultatet (results/sa, grasp, ils).

    python src/grafiket.py
Grafikët ruhen te docs/figurat/ (PNG). Kërkon pandas dhe matplotlib.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np               # noqa: E402
import pandas as pd              # noqa: E402

DOSJA = Path(__file__).resolve().parent.parent
REZ = DOSJA / "results"
DALJA = DOSJA / "docs" / "figurat"
ALG = ["sa", "grasp", "ils"]
EMRAT = {"sa": "SA", "grasp": "GRASP", "ils": "ILS"}
# tre ngjyrat e para të një palete të kontrolluar për daltonizëm
NGJYRAT = {"sa": "#2a78d6", "grasp": "#eb6834", "ils": "#1baf7a"}
KOPJE = {"grf19", "grf20", "grf21"}           # kopje të grf2, grf8, grf14

plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})


def numri(emri):
    return int(emri[3:])


def rekordet():
    """Zgjidhja më e mirë e njohur për çdo instancë (pas post-optimizimit)."""
    p = pd.read_csv(REZ / "me_te_mirat_e_njohura" / "permbledhja.csv")
    return p.set_index("instanca")["rekordi"]


def lexo_provat(dosja=None):
    """Provat me 60 s; gap-i llogaritet ndaj zgjidhjes më të mirë të njohur."""
    if dosja is None:
        d = pd.concat([pd.read_csv(REZ / a / "provat.csv").assign(alg=a) for a in ALG])
    else:
        d = pd.concat([pd.read_csv(dosja / f"{a}_provat.csv").assign(alg=a) for a in ALG])
    d = d[(d["koha_max"] == 60.0) & ~d["instanca"].isin(KOPJE)].copy()
    d["grupi"] = np.where(d["instanca"].map(numri) > 100, 2, 1)
    d["me_e_mira"] = d["instanca"].map(rekordet())
    d["gap"] = (d["kosto"] - d["me_e_mira"]) / d["me_e_mira"] * 100
    return d


def gap_sipas_instancave(d, grupi, emri_skedarit):
    g = d[d["grupi"] == grupi].groupby(["instanca", "alg"])["gap"].mean().unstack()[ALG]
    g = g.loc[sorted(g.index, key=numri)]
    fig, ax = plt.subplots(figsize=(13 if grupi == 2 else 10, 4.2))
    w = 0.27
    x = np.arange(len(g))
    for k, a in enumerate(ALG):
        ax.bar(x + (k - 1) * w, g[a], width=w * 0.92, color=NGJYRAT[a], label=EMRAT[a])
    ax.set_xticks(x)
    ax.set_xticklabels(g.index, rotation=60 if grupi == 2 else 45, ha="right")
    ax.set_ylabel("Gap mesatar (%)")
    ax.set_title(f"Grupi {'i parë' if grupi == 1 else 'i dytë'}: gap-i mesatar ndaj zgjidhjes më të mirë "
                 f"të njohur (5 seed-e, 60 s)")
    ax.grid(axis="y", alpha=0.3)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(DALJA / emri_skedarit, dpi=150)
    plt.close(fig)


def boxplot(d):
    fig, ax = plt.subplots(figsize=(8, 4.2))
    pozicionet, te_dhenat, ngjyrat = [], [], []
    for gi, grupi in enumerate((1, 2)):
        for k, a in enumerate(ALG):
            pozicionet.append(gi * 4 + k + 1)
            te_dhenat.append(d[(d["grupi"] == grupi) & (d["alg"] == a)]["gap"])
            ngjyrat.append(NGJYRAT[a])
    bp = ax.boxplot(te_dhenat, positions=pozicionet, widths=0.7, patch_artist=True)
    for kuti, c in zip(bp["boxes"], ngjyrat):
        kuti.set_facecolor(c)
        kuti.set_alpha(0.8)
    for mediana in bp["medians"]:
        mediana.set_color("#222222")
    ax.set_xticks([2, 6])
    ax.set_xticklabels(["Grupi i parë (18 instanca)", "Grupi i dytë (34 instanca)"])
    ax.set_ylabel("Gap (%)")
    ax.set_title("Shpërndarja e gap-it për të gjitha provat")
    ax.grid(axis="y", alpha=0.3)
    ax.legend([plt.Rectangle((0, 0), 1, 1, color=NGJYRAT[a]) for a in ALG],
              [EMRAT[a] for a in ALG], frameon=False)
    fig.tight_layout()
    fig.savefig(DALJA / "boxplot_gap.png", dpi=150)
    plt.close(fig)


def konvergjenca(instanca, koha=60.0):
    fig, ax = plt.subplots(figsize=(8, 4.2))
    pikat = np.linspace(0, koha, 300)
    for a in ALG:
        k = pd.read_csv(REZ / a / "konvergjenca.csv")
        k = k[(k["instanca"] == instanca) & (k["koha_max"] == koha)]
        kurbat = []
        for _, g in k.groupby("seed"):
            g = g.sort_values("sekonda")
            idx = np.searchsorted(g["sekonda"].values, pikat, side="right") - 1
            kurbat.append(np.where(idx >= 0, g["kosto"].values[np.clip(idx, 0, None)], np.nan))
        m = np.vstack(kurbat)
        mesatarja = np.where(np.isnan(m).any(axis=0), np.nan, m.mean(axis=0))
        ax.plot(pikat, mesatarja, color=NGJYRAT[a], linewidth=2, label=EMRAT[a])
    ax.set_xlabel("Koha (s)")
    ax.set_ylabel("Kostoja më e mirë (mesatare e 5 seed-eve)")
    ax.set_title(f"Konvergjenca: {instanca}")
    ax.grid(alpha=0.3)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(DALJA / f"konvergjenca_{instanca}.png", dpi=150)
    plt.close(fig)


def _krahaso(para, pas, grupet, etiketa_para, etiketa_pas, titulli, skedari):
    etiketat = [f"{EMRAT[a]}\ngrupi {'i parë' if g == 1 else 'i dytë'}" for a, g in grupet]
    v_para = [para[(para["alg"] == a) & (para["grupi"] == g)]["gap"].mean() for a, g in grupet]
    v_pas = [pas[(pas["alg"] == a) & (pas["grupi"] == g)]["gap"].mean() for a, g in grupet]
    fig, ax = plt.subplots(figsize=(4.0 + 1.3 * len(grupet), 4.4))
    x = np.arange(len(grupet))
    w = 0.36
    b1 = ax.bar(x - w / 2, v_para, width=w * 0.94, color="#b8bcc6", label=etiketa_para)
    b2 = ax.bar(x + w / 2, v_pas, width=w * 0.94, color="#2a78d6", label=etiketa_pas)
    for b in list(b1) + list(b2):
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.04, f"{b.get_height():.2f}%",
                ha="center", va="bottom", fontsize=9, color="#333333")
    ax.set_xticks(x)
    ax.set_xticklabels(etiketat)
    ax.set_ylabel("Gap mesatar (%)")
    ax.set_title(titulli)
    ax.grid(axis="y", alpha=0.3)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(DALJA / skedari, dpi=150)
    plt.close(fig)


def para_pas():
    """SA dhe ILS para dhe pas pikënisjes greedy (të dyja në Python)."""
    _krahaso(lexo_provat(REZ / "pa_pikenisje_greedy"), lexo_provat(REZ / "versioni_python"),
             [("sa", 1), ("sa", 2), ("ils", 1), ("ils", 2)],
             "Para (pikënisje me backtracking)", "Pas (pikënisje greedy)",
             "Efekti i pikënisjes greedy te SA dhe ILS (Python, 5 seed-e, 60 s)",
             "para_pas_pikenisjes.png")


def python_c():
    """Të tre algoritmet: versioni në Python kundrejt atij me pjesën në C."""
    _krahaso(lexo_provat(REZ / "versioni_python"), lexo_provat(),
             [(a, g) for a in ALG for g in (1, 2)],
             "Python", "Python + C",
             "Efekti i pjesës në C (5 seed-e, 60 s, e njëjta logjikë)",
             "python_c.png")


def main():
    DALJA.mkdir(parents=True, exist_ok=True)
    d = lexo_provat()
    gap_sipas_instancave(d, 1, "gap_grupi1.png")
    gap_sipas_instancave(d, 2, "gap_grupi2.png")
    boxplot(d)
    konvergjenca("grf13")
    konvergjenca("grf134")
    if (REZ / "pa_pikenisje_greedy").exists() and (REZ / "versioni_python").exists():
        para_pas()
    if (REZ / "versioni_python").exists():
        python_c()
    print("Grafikët u ruajtën te:", DALJA)


if __name__ == "__main__":
    main()
