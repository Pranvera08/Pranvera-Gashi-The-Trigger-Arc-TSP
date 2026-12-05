"""
Lidhja me pjesën në C (shpejt.c), përmes ctypes.

shpejt.c përmban vetëm ciklet më të rënda: vlerësimin e kostos, kërkimin
lokal dhe ciklin e Simulated Annealing, me të njëjtën logjikë si kosto.py,
levizjet.py dhe sa.py. Algoritmet (SA, GRASP, ILS, ndërtimi, perturbimi)
mbeten në Python.

Skedari C kompilohet automatikisht herën e parë (gcc ose cc) dhe ruhet në
folderin e përkohshëm të sistemit. Nëse nuk ka kompajler (p.sh. Windows pa
gcc), ose nëse caktohet TATSP_PA_C=1, programi përdor versionin në Python.
"""
import ctypes
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
from array import array
from pathlib import Path

_BURIMI = Path(__file__).resolve().parent / "shpejt.c"
_LIB = None
_PROVUAR = False


def _kompilo():
    kompajleri = shutil.which("gcc") or shutil.which("cc")
    if kompajleri is None or not _BURIMI.exists():
        return None
    kodi = _BURIMI.read_bytes()
    shenja = hashlib.sha1(kodi).hexdigest()[:12]
    prapashtesa = ".dll" if sys.platform == "win32" else ".so"
    dalja = Path(tempfile.gettempdir()) / f"tatsp_shpejt_{shenja}{prapashtesa}"
    if not dalja.exists():
        perkohshem = dalja.with_suffix(f".{os.getpid()}{prapashtesa}")
        komanda = [kompajleri, "-O3", "-shared", "-fPIC", str(_BURIMI), "-o", str(perkohshem), "-lm"]
        r = subprocess.run(komanda, capture_output=True, text=True)
        if r.returncode != 0:
            return None
        os.replace(perkohshem, dalja)          # i sigurt edhe me disa procese njëherësh
    return dalja


def lib():
    """Kthen bibliotekën C, ose None nëse nuk mund të përdoret."""
    global _LIB, _PROVUAR
    if _PROVUAR:
        return _LIB
    _PROVUAR = True
    if os.environ.get("TATSP_PA_C") == "1":
        return None
    try:
        rruga = _kompilo()
        if rruga is None:
            return None
        L = ctypes.CDLL(str(rruga))
        P = ctypes.POINTER
        d, i, u64 = ctypes.c_double, ctypes.c_int, ctypes.c_uint64
        L.tatsp_kosto.restype = d
        L.tatsp_kosto.argtypes = [i, i, P(d), P(d), P(i), P(i)]
        L.tatsp_kerkim_lokal.restype = i
        L.tatsp_kerkim_lokal.argtypes = [i, i, P(d), P(d), P(i), P(i), i, d, u64, P(d)]
        L.tatsp_sa.restype = ctypes.c_longlong
        L.tatsp_sa.argtypes = [i, i, P(d), P(d), P(i), P(i), i, d, u64, d, d, i,
                               P(d), P(d), P(d), i, P(i)]
        L.tatsp_mat_kohen.restype = d
        L.tatsp_mat_kohen.argtypes = [i, i, P(d), P(d), P(i), P(i), i, i]
        _LIB = L
    except OSError:
        _LIB = None
    return _LIB


def aktive():
    return lib() is not None


def _te_dhenat(ktx):
    """Vektorët që i duhen C-së, të përgatitur një herë për instancë."""
    t = getattr(ktx, "_c", None)
    if t is None:
        n = ktx.n
        hsm = array("i", [-1]) * (n * n)
        for (u, v), a in ktx.hs.items():
            hsm[u * n + v] = a
        baze = array("d", ktx.kostot_baze)
        tab = ktx.tabela if isinstance(ktx.tabela, array) else array("d", ktx.tabela)
        P = ctypes.POINTER
        t = {
            "hsm": hsm, "baze": baze, "tab": tab,
            "p_hsm": ctypes.cast(hsm.buffer_info()[0], P(ctypes.c_int)),
            "p_baze": ctypes.cast(baze.buffer_info()[0], P(ctypes.c_double)),
            "p_tab": ctypes.cast(tab.buffer_info()[0], P(ctypes.c_double)),
        }
        ktx._c = t
    return t


def _rruga(nyjet):
    return (ctypes.c_int * len(nyjet))(*nyjet)


def kosto_c(ktx, nyjet):
    t = _te_dhenat(ktx)
    return lib().tatsp_kosto(ktx.n, ktx.m, t["p_tab"], t["p_baze"], t["p_hsm"], _rruga(nyjet))


def kerkim_lokal_c(ktx, nyjet, maks_segment, sekonda, seed):
    """Kthen (nyjet_e_reja, kosto, permiresime)."""
    t = _te_dhenat(ktx)
    r = _rruga(nyjet)
    kosto = ctypes.c_double()
    p = lib().tatsp_kerkim_lokal(ktx.n, ktx.m, t["p_tab"], t["p_baze"], t["p_hsm"], r,
                                 int(maks_segment), max(0.0, float(sekonda)), seed,
                                 ctypes.byref(kosto))
    if p < 0:
        raise MemoryError("Kërkimi lokal në C dështoi.")
    return list(r), kosto.value, p


def sa_c(ktx, nyjet, maks_segment, koha_max, seed, T0, T1, kufiri_pa, hist_max=200000):
    """Kthen (rruga_me_e_mire, kosto, iteracione, historia)."""
    t = _te_dhenat(ktx)
    r = _rruga(nyjet)
    kosto = ctypes.c_double()
    ht = (ctypes.c_double * hist_max)()
    hk = (ctypes.c_double * hist_max)()
    hn = ctypes.c_int()
    it = lib().tatsp_sa(ktx.n, ktx.m, t["p_tab"], t["p_baze"], t["p_hsm"], r,
                        int(maks_segment), float(koha_max), seed, float(T0), float(T1),
                        int(kufiri_pa), ctypes.byref(kosto), ht, hk, hist_max, ctypes.byref(hn))
    if it < 0:
        raise MemoryError("Simulated Annealing në C dështoi.")
    historia = [(ht[k], hk[k]) for k in range(hn.value)]
    return list(r), kosto.value, it, historia


def mat_kohen_c(ktx, rrugat, perseritje):
    """Koha mesatare (sekonda) e një vlerësimi të plotë në C, pa kohën e ctypes."""
    t = _te_dhenat(ktx)
    bashke = [v for r in rrugat for v in r]
    arr = (ctypes.c_int * len(bashke))(*bashke)
    return lib().tatsp_mat_kohen(ktx.n, ktx.m, t["p_tab"], t["p_baze"], t["p_hsm"], arr,
                                 len(rrugat), int(perseritje))
