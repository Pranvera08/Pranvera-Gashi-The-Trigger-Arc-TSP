"""
Testet statistikore për krahasimin e SA, GRASP dhe ILS.

    python src/statistika.py
Për çdo instancë merret kostoja mesatare e 5 seed-eve (60 s). Pastaj:
  - testi i Friedman-it: a ka dallim mes tre algoritmeve?
  - testi Wilcoxon (çift për çift) me korrigjimin Holm për 3 krahasime.
Rezultati ruhet te results/statistika.csv. Kërkon pandas dhe scipy.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import friedmanchisquare, wilcoxon

DOSJA = Path(__file__).resolve().parent.parent
REZ = DOSJA / "results"
ALG = ["sa", "grasp", "ils"]
KOPJE = {"grf19", "grf20", "grf21"}
CIFTET = [("sa", "grasp"), ("sa", "ils"), ("grasp", "ils")]


def holm(vlerat_p):
    """Korrigjimi Holm: p-të e renditura shumëzohen me (k, k-1, ..., 1)."""
    k = len(vlerat_p)
    rendi = np.argsort(vlerat_p)
    korrigjuar = np.empty(k)
    maksimumi = 0.0
    for i, j in enumerate(rendi):
        maksimumi = max(maksimumi, min(1.0, (k - i) * vlerat_p[j]))
        korrigjuar[j] = maksimumi
    return korrigjuar


def main():
    d = pd.concat([pd.read_csv(REZ / a / "provat.csv").assign(alg=a) for a in ALG])
    d = d[(d["koha_max"] == 60.0) & ~d["instanca"].isin(KOPJE)]
    d["grupi"] = np.where(d["instanca"].str[3:].astype(int) > 100, "2", "1")
    rreshtat = []
    for grupi in ("1", "2", "te_dy"):
        x = d if grupi == "te_dy" else d[d["grupi"] == grupi]
        m = x.groupby(["instanca", "alg"])["kosto"].mean().unstack()[ALG]
        p_friedman = friedmanchisquare(*[m[a] for a in ALG]).pvalue
        rangu = m.rank(axis=1).mean()
        p = [wilcoxon(m[a], m[b]).pvalue for a, b in CIFTET]
        for (a, b), p_v, p_h in zip(CIFTET, p, holm(p)):
            rreshtat.append({
                "grupi": grupi, "instanca": len(m), "p_friedman": p_friedman,
                "rangu_sa": rangu["sa"], "rangu_grasp": rangu["grasp"], "rangu_ils": rangu["ils"],
                "krahasimi": f"{a} - {b}",
                f"me_i_mire_i_pari": int((m[a] < m[b]).sum()),
                f"me_i_mire_i_dyti": int((m[a] > m[b]).sum()),
                "barazim": int((m[a] == m[b]).sum()),
                "p_wilcoxon": p_v, "p_holm": p_h,
                "dallim_i_rendesishem": "po" if p_h < 0.05 else "jo",
            })
    t = pd.DataFrame(rreshtat)
    t.to_csv(REZ / "statistika.csv", index=False, float_format="%.6g")
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        print(t)


if __name__ == "__main__":
    main()
