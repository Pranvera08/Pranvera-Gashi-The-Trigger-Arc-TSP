"""
Teste automatike për projektin Trigger Arc TSP.

Ekzekutimi (nga folderi kryesor i projektit):
    python -m unittest discover -s tests -v

Testet kontrollojnë:
  - funksionin e kostos kundrejt një vlerësuesi të dytë, të shkruar ndryshe
    (fjalor i trigger-ave aktivë gjatë kalimit të rrugës);
  - vlerësimin e pjesshëm (prefiksi) kundrejt vlerësimit të plotë;
  - që lëvizjet dhe ndërtimet japin gjithmonë cikle Hamiltonian të vlefshëm;
  - që të tre algoritmet kthejnë rrugë të vlefshme me kosto të saktë;
  - që Branch and Bound jep optimumin e saktë (krahasuar me provë të plotë);
  - që pjesa në C (shpejt.c) jep të njëjtën kosto si Python-i (nëse ka gcc).
"""
import itertools
import random
import sys
import unittest
from pathlib import Path

DOSJA = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(DOSJA / "src"))

from ekzakt import branch_and_bound                         # noqa: E402
from grasp import grasp                                     # noqa: E402
from ils import iterated_local_search                       # noqa: E402
from instanca import ngarko                                 # noqa: E402
from kosto import Gjendja, kontrollo_rrugen, llogarit_koston, vlereso_nga  # noqa: E402
from levizjet import levizje_e_rastit                       # noqa: E402
from ndertimi import nderto_grasp, nderto_pikenisjen, nderto_rruge_fillestare  # noqa: E402
from sa import simulated_annealing                          # noqa: E402
import shpejt                                               # noqa: E402

INST = DOSJA / "instances"


def vleresues_i_pavarur(skedari, rruga):
    """
    Vlerësues i dytë, i shkruar pa kodin e projektit: lexon skedarin vetë dhe
    mban një fjalor me koston e re të çdo objektivi nga trigger-i i fundit.
    """
    with open(skedari, encoding="utf-8") as f:
        rreshtat = (l.split() for l in f if l.strip() and not l.startswith("#"))
        n, m, r = map(int, next(rreshtat)[:3])
        kosto = {}
        for _ in range(m):
            _, a, b, c = next(rreshtat)
            kosto[(int(a), int(b))] = float(c)
        trigger = {}
        for _ in range(r):
            x = next(rreshtat)
            t = (int(x[2]), int(x[3]))
            a = (int(x[5]), int(x[6]))
            trigger.setdefault(t, []).append((a, float(x[7])))
    harqet = list(zip(rruga, rruga[1:]))
    kaluar, aktive, totali = set(), {}, 0.0
    for h in harqet:
        totali += aktive.get(h, kosto[h])
        kaluar.add(h)
        for a, c in trigger.get(h, []):
            if a not in kaluar:
                aktive[a] = c          # trigger-i i fundit e mbishkruan të mëparshmin
    return totali


def rruge_te_rastit(ktx, sa, seed=1):
    """Gjeneron rrugë të vlefshme me lëvizje të rastit nga rruga fillestare."""
    g = random.Random(seed)
    rruga = nderto_rruge_fillestare(ktx.n, ktx.harqet)
    rrugat = [rruga]
    while len(rrugat) < sa:
        x = levizje_e_rastit(rrugat[-1], ktx.hs, g, max(3, ktx.n // 2))
        if x:
            rrugat.append(x[0])
    return rrugat


class TestKosto(unittest.TestCase):
    def test_kosto_kundrejt_vleresuesit_te_pavarur(self):
        for emri in ("demo", "grf1", "grf7", "grf101", "grf116"):
            ktx = ngarko(INST / f"{emri}.txt")
            for r in rruge_te_rastit(ktx, 30):
                with self.subTest(instanca=emri):
                    self.assertAlmostEqual(llogarit_koston(ktx, r),
                                           vleresues_i_pavarur(INST / f"{emri}.txt", r), places=6)

    def test_vleresimi_i_pjesshem(self):
        g = random.Random(7)
        for emri in ("grf7", "grf116"):
            ktx = ngarko(INST / f"{emri}.txt")
            gj = Gjendja(ktx, nderto_rruge_fillestare(ktx.n, ktx.harqet))
            provuar = 0
            while provuar < 200:
                x = levizje_e_rastit(gj.nyjet, ktx.hs, g, ktx.n // 2)
                if not x:
                    continue
                kandidati, s = x
                pjesshem = vlereso_nga(ktx, gj, kandidati, s)[0]
                self.assertAlmostEqual(pjesshem, llogarit_koston(ktx, kandidati), places=6)
                gj.prano(kandidati, vlereso_nga(ktx, gj, kandidati, s))
                provuar += 1

    def test_rruga_e_pavlefshme_refuzohet(self):
        ktx = ngarko(INST / "grf1.txt")
        with self.assertRaises(ValueError):
            kontrollo_rrugen(ktx, [0, 1, 1, 0])


class TestNdertimi(unittest.TestCase):
    def test_backtracking_dhe_warnsdorff(self):
        # grf116 ka graf të rrallë: aty nevojitet ndërtimi me Warnsdorff
        for emri in ("grf1", "grf13", "grf101", "grf116", "grf134"):
            ktx = ngarko(INST / f"{emri}.txt")
            r = nderto_rruge_fillestare(ktx.n, ktx.harqet)
            with self.subTest(instanca=emri):
                kontrollo_rrugen(ktx, r)

    def test_pikenisja_greedy(self):
        # pikënisja e re duhet të jetë e vlefshme dhe jo më e shtrenjtë se backtracking-u
        for emri in ("grf1", "grf111", "grf116", "grf133"):
            ktx = ngarko(INST / f"{emri}.txt")
            r = nderto_pikenisjen(ktx)
            kontrollo_rrugen(ktx, r)
            with self.subTest(instanca=emri):
                self.assertLessEqual(llogarit_koston(ktx, r),
                                     llogarit_koston(ktx, nderto_rruge_fillestare(ktx.n, ktx.harqet)) + 1e-9)

    def test_ndertimi_grasp(self):
        g = random.Random(3)
        for emri, me_prerje in (("grf7", False), ("grf116", True), ("grf134", True)):
            ktx = ngarko(INST / f"{emri}.txt")
            sukses = 0
            for _ in range(20):
                r = nderto_grasp(ktx, 0.2, g, me_prerje=me_prerje)
                if r is not None:
                    kontrollo_rrugen(ktx, r)
                    sukses += 1
            with self.subTest(instanca=emri):
                self.assertGreater(sukses, 0)


class TestAlgoritmet(unittest.TestCase):
    def kontrollo(self, ktx, rez):
        kontrollo_rrugen(ktx, rez["rruga"])
        self.assertAlmostEqual(rez["kosto"], llogarit_koston(ktx, rez["rruga"]), places=6)
        self.assertLessEqual(rez["kosto"], rez["kosto_fillestare"] + 1e-9)

    def test_tre_algoritmet(self):
        for emri in ("grf1", "grf116"):
            ktx = ngarko(INST / f"{emri}.txt")
            r0 = nderto_rruge_fillestare(ktx.n, ktx.harqet)
            with self.subTest(instanca=emri, alg="sa"):
                self.kontrollo(ktx, simulated_annealing(ktx, r0, seed=1, koha_max=1))
            with self.subTest(instanca=emri, alg="grasp"):
                self.kontrollo(ktx, grasp(ktx, seed=1, koha_max=1))
            with self.subTest(instanca=emri, alg="ils"):
                self.kontrollo(ktx, iterated_local_search(ktx, r0, seed=1, koha_max=1))


@unittest.skipUnless(shpejt.aktive(), "pjesa në C nuk është e kompiluar (s'ka gcc)")
class TestPjesaNeC(unittest.TestCase):
    def test_kosto_c_si_python(self):
        for emri in ("demo", "grf1", "grf13", "grf116"):
            ktx = ngarko(INST / f"{emri}.txt")
            for r in rruge_te_rastit(ktx, 30):
                with self.subTest(instanca=emri):
                    self.assertAlmostEqual(shpejt.kosto_c(ktx, r), llogarit_koston(ktx, r), places=6)

    def test_kerkim_lokal_c(self):
        for emri in ("grf1", "grf116"):
            ktx = ngarko(INST / f"{emri}.txt")
            r0 = nderto_rruge_fillestare(ktx.n, ktx.harqet)
            r, kosto, _ = shpejt.kerkim_lokal_c(ktx, r0, ktx.n - 2, 10, 7)
            kontrollo_rrugen(ktx, r)
            with self.subTest(instanca=emri):
                self.assertAlmostEqual(kosto, llogarit_koston(ktx, r), places=6)
                self.assertLessEqual(kosto, llogarit_koston(ktx, r0) + 1e-9)


class TestEkzakt(unittest.TestCase):
    def test_branch_and_bound_kundrejt_proves_se_plote(self):
        # demo: të gjitha permutacionet provohen një nga një
        ktx = ngarko(INST / "demo.txt")
        me_e_mira = float("inf")
        for p in itertools.permutations(range(1, ktx.n)):
            r = [0, *p, 0]
            if all((a, b) in ktx.hs for a, b in zip(r, r[1:])):
                me_e_mira = min(me_e_mira, llogarit_koston(ktx, r))
        rruga, kosto, e_provuar, _, _ = branch_and_bound(ktx)
        self.assertTrue(e_provuar)
        self.assertAlmostEqual(kosto, me_e_mira, places=6)
        self.assertAlmostEqual(llogarit_koston(ktx, rruga), kosto, places=6)

    def test_optimumi_grf101(self):
        ktx = ngarko(INST / "grf101.txt")
        rruga, kosto, e_provuar, _, _ = branch_and_bound(ktx, koha_max=60)
        self.assertTrue(e_provuar)
        self.assertAlmostEqual(kosto, 16.96, places=2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
