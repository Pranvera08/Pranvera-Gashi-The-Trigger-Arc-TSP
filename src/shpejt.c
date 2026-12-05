/*
 * Pjesa e shpejtë e projektit, në C.
 *
 * Këtu janë vetëm ciklet që zgjasin më shumë: vlerësimi i kostos, kërkimi
 * lokal (first-improvement me insertion të segmenteve dhe swap) dhe cikli i
 * Simulated Annealing. Logjika është e njëjtë me versionin në Python
 * (kosto.py, levizjet.py, sa.py); ndryshon vetëm shpejtësia.
 *
 * Python-i e kompilon këtë skedar vetë (shpejt.py) dhe e thërret me ctypes.
 * Nëse nuk ka kompajler, programi përdor versionin në Python.
 *
 * Shënimet:
 *   n        numri i nyjeve; rruga ka n + 1 nyje: [0, v1, ..., v(n-1), 0]
 *   m        numri i harqeve
 *   tabela   m*m: tabela[t*m + a] = kostoja e re e a kur trigger-i i fundit
 *            është t, ose NaN kur nuk ka marrëdhënie
 *   baze     m: kostoja bazë e çdo harku
 *   hsm      n*n: indeksi i harkut (u, v), ose -1 kur nuk ekziston
 */
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#ifdef _WIN32
#define EKSPORTO __declspec(dllexport)
#include <windows.h>
static double tani(void) {
    LARGE_INTEGER f, c;
    QueryPerformanceFrequency(&f);
    QueryPerformanceCounter(&c);
    return (double)c.QuadPart / (double)f.QuadPart;
}
#else
#define EKSPORTO
static double tani(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}
#endif

/* ---------- gjeneratori i numrave të rastit (xorshift64*) ---------- */
typedef struct { uint64_t s; } Rng;

static uint64_t rng_next(Rng *r) {
    uint64_t x = r->s;
    x ^= x >> 12; x ^= x << 25; x ^= x >> 27;
    r->s = x;
    return x * 2685821657736338717ULL;
}
static double rng_uniform(Rng *r) { return (rng_next(r) >> 11) * (1.0 / 9007199254740992.0); }
/* numër i plotë në [a, b] */
static int rng_int(Rng *r, int a, int b) { return a + (int)(rng_next(r) % (uint64_t)(b - a + 1)); }

/* ---------- konteksti dhe gjendja ---------- */
typedef struct {
    int n, m;
    const double *tabela;
    const double *baze;
    const int *hsm;
} Ktx;

typedef struct {
    int *nyjet;      /* n + 1 */
    int *harqet;     /* n: indeksi i harkut në pozitën k */
    double *kostot;  /* n */
    double *prefiksi;/* n + 1 */
    double kosto;
} Gjendja;

static int harku(const Ktx *c, int u, int v) { return c->hsm[u * c->n + v]; }

/*
 * Vlerëson rrugën 'kand', ku harqet 0 .. s-1 janë si te 'gj'.
 * Shkruan harqet dhe kostot e reja te h_dal / k_dal (nga pozita s).
 * Kthen koston, ose INFINITY nëse kalon kufirin (ndërprerje e hershme).
 */
static double vlereso_nga(const Ktx *c, const Gjendja *gj, const int *kand, int s,
                          double kufiri, int *h_dal, double *k_dal) {
    const int n = c->n, m = c->m;
    const double *tab = c->tabela;
    if (s > 0) memcpy(h_dal, gj->harqet, sizeof(int) * s);
    double totali = gj->prefiksi[s];
    for (int p = s; p < n; p++) {
        int j = harku(c, kand[p], kand[p + 1]);
        double kost = c->baze[j];
        for (int k = p - 1; k >= 0; k--) {
            double v = tab[(size_t)h_dal[k] * m + j];
            if (v == v) { kost = v; break; }
        }
        h_dal[p] = j;
        k_dal[p] = kost;
        totali += kost;
        if (totali >= kufiri) return INFINITY;
    }
    return totali;
}

static void prano(const Ktx *c, Gjendja *gj, const int *kand, int s,
                  const int *h_re, const double *k_re, double kosto) {
    const int n = c->n;
    memcpy(gj->nyjet, kand, sizeof(int) * (n + 1));
    memcpy(gj->harqet + s, h_re + s, sizeof(int) * (n - s));
    memcpy(gj->kostot + s, k_re + s, sizeof(double) * (n - s));
    for (int k = s; k < n; k++) gj->prefiksi[k + 1] = gj->prefiksi[k] + gj->kostot[k];
    gj->kosto = kosto;
}

static void inicializo(const Ktx *c, Gjendja *gj, const int *nyjet) {
    const int n = c->n;
    gj->prefiksi[0] = 0.0;
    double tot = vlereso_nga(c, gj, nyjet, 0, INFINITY, gj->harqet, gj->kostot);
    memcpy(gj->nyjet, nyjet, sizeof(int) * (n + 1));
    for (int k = 0; k < n; k++) gj->prefiksi[k + 1] = gj->prefiksi[k] + gj->kostot[k];
    gj->kosto = tot;
}

static int gjendja_e_re(const Ktx *c, Gjendja *gj) {
    const int n = c->n;
    gj->nyjet = malloc(sizeof(int) * (n + 1));
    gj->harqet = malloc(sizeof(int) * n);
    gj->kostot = malloc(sizeof(double) * n);
    gj->prefiksi = malloc(sizeof(double) * (n + 1));
    return gj->nyjet && gj->harqet && gj->kostot && gj->prefiksi;
}
static void liro(Gjendja *gj) { free(gj->nyjet); free(gj->harqet); free(gj->kostot); free(gj->prefiksi); }
static void kopjo(const Ktx *c, Gjendja *d, const Gjendja *b) {
    const int n = c->n;
    memcpy(d->nyjet, b->nyjet, sizeof(int) * (n + 1));
    memcpy(d->harqet, b->harqet, sizeof(int) * n);
    memcpy(d->kostot, b->kostot, sizeof(double) * n);
    memcpy(d->prefiksi, b->prefiksi, sizeof(double) * (n + 1));
    d->kosto = b->kosto;
}

/* ---------- kostoja e plotë (për kontroll) ---------- */
EKSPORTO double tatsp_kosto(int n, int m, const double *tabela, const double *baze,
                            const int *hsm, const int *nyjet) {
    Ktx c = {n, m, tabela, baze, hsm};
    Gjendja gj;
    if (!gjendja_e_re(&c, &gj)) return NAN;
    inicializo(&c, &gj, nyjet);
    double k = gj.kosto;
    liro(&gj);
    return k;
}

/* ---------- kërkimi lokal ---------- */
/*
 * First-improvement: lëvizjet (insertion me segment 1 .. L dhe swap) provohen
 * në rend të rastit; pranohet përmirësimi i parë dhe kërkimi rinis, derisa
 * asnjë lëvizje të mos e përmirësojë rrugën ose të mbarojë koha.
 * 'nyjet' ndryshohet në vend. Kthen numrin e përmirësimeve, ose -1 për gabim.
 */
static int kerkim_lokal(const Ktx *c, Gjendja *gj, Rng *r, int L, double koha_fund,
                        int *kand, int *pa, int *h_re, double *k_re, int *lista_a, int *lista_b) {
    const int n = c->n;
    if (L < 1) L = 1;
    if (L > n - 2) L = n - 2;
    int permiresime = 0;

    for (;;) {
        if (tani() >= koha_fund) break;
        /* lista e lëvizjeve: (gj, i) për insertion, (0, a) për swap */
        int numri = 0;
        for (int g = 1; g <= L; g++)
            for (int i = 1; i <= n - g; i++) { lista_a[numri] = g; lista_b[numri] = i; numri++; }
        for (int a = 1; a < n - 1; a++) { lista_a[numri] = 0; lista_b[numri] = a; numri++; }
        for (int k = numri - 1; k > 0; k--) {       /* përzierje Fisher-Yates */
            int z = rng_int(r, 0, k);
            int t = lista_a[k]; lista_a[k] = lista_a[z]; lista_a[z] = t;
            t = lista_b[k]; lista_b[k] = lista_b[z]; lista_b[z] = t;
        }

        int u_permiresua = 0;
        const int *ny = gj->nyjet;
        for (int q = 0; q < numri && !u_permiresua; q++) {
            if ((q & 63) == 0 && tani() >= koha_fund) break;
            int g = lista_a[q];
            if (g > 0) {
                int i = lista_b[q];
                /* pa = nyjet pa segmentin [i, i+g) */
                int lp = 0;
                for (int k = 0; k <= n; k++) if (k < i || k >= i + g) pa[lp++] = ny[k];
                if (harku(c, pa[i - 1], pa[i]) < 0) continue;
                int s0 = ny[i], s1 = ny[i + g - 1];
                for (int j = 1; j < lp; j++) {
                    if (j == i) continue;
                    if (harku(c, pa[j - 1], s0) < 0 || harku(c, s1, pa[j]) < 0) continue;
                    memcpy(kand, pa, sizeof(int) * j);
                    memcpy(kand + j, ny + i, sizeof(int) * g);
                    memcpy(kand + j + g, pa + j, sizeof(int) * (lp - j));
                    int s = (i < j ? i : j) - 1;
                    double v = vlereso_nga(c, gj, kand, s, gj->kosto - 1e-9, h_re, k_re);
                    if (v < INFINITY) {
                        prano(c, gj, kand, s, h_re, k_re, v);
                        u_permiresua = 1;
                        break;
                    }
                }
            } else {
                int a = lista_b[q];
                for (int b = a + 1; b < n; b++) {
                    memcpy(kand, ny, sizeof(int) * (n + 1));
                    int t = kand[a]; kand[a] = kand[b]; kand[b] = t;
                    int ok = 1;
                    int poz[4] = {a - 1, a, b - 1, b};
                    for (int z = 0; z < 4 && ok; z++)
                        if (harku(c, kand[poz[z]], kand[poz[z] + 1]) < 0) ok = 0;
                    if (!ok) continue;
                    double v = vlereso_nga(c, gj, kand, a - 1, gj->kosto - 1e-9, h_re, k_re);
                    if (v < INFINITY) {
                        prano(c, gj, kand, a - 1, h_re, k_re, v);
                        u_permiresua = 1;
                        break;
                    }
                }
            }
        }
        if (!u_permiresua) break;
        permiresime++;
    }
    return permiresime;
}

/* Thirrja nga Python: nyjet (n+1) hyjnë dhe dalin; kthen numrin e përmirësimeve. */
EKSPORTO int tatsp_kerkim_lokal(int n, int m, const double *tabela, const double *baze,
                                const int *hsm, int *nyjet, int maks_segment,
                                double sekonda, uint64_t seed, double *kosto_dal) {
    Ktx c = {n, m, tabela, baze, hsm};
    Rng r = {seed ? seed : 88172645463325252ULL};
    Gjendja gj;
    int L = maks_segment < 1 ? 1 : maks_segment;
    size_t lmax = (size_t)L * n + n;
    int *kand = malloc(sizeof(int) * (n + 1)), *pa = malloc(sizeof(int) * (n + 1));
    int *h_re = malloc(sizeof(int) * n);
    double *k_re = malloc(sizeof(double) * n);
    int *la = malloc(sizeof(int) * lmax), *lb = malloc(sizeof(int) * lmax);
    int rez = -1;
    if (gjendja_e_re(&c, &gj) && kand && pa && h_re && k_re && la && lb) {
        inicializo(&c, &gj, nyjet);
        rez = kerkim_lokal(&c, &gj, &r, L, tani() + sekonda, kand, pa, h_re, k_re, la, lb);
        memcpy(nyjet, gj.nyjet, sizeof(int) * (n + 1));
        *kosto_dal = gj.kosto;
        liro(&gj);
    }
    free(kand); free(pa); free(h_re); free(k_re); free(la); free(lb);
    return rez;
}

/* ---------- Simulated Annealing ---------- */
/*
 * Si sa.py: 70% insertion (segment deri në maks_segment), 30% swap;
 * kandidati pranohet nëse d <= -T ln(u), me u të zgjedhur para vlerësimit;
 * T ulet eksponencialisht me kohën nga T0 në T1; rinisje nga më e mira pas
 * 'kufiri_pa' iteracioneve pa përmirësim.
 * Hyrje/dalje: nyjet (fillestare -> më e mira). Historia: deri në hist_max
 * çifte (sekonda, kosto). Kthen numrin e iteracioneve.
 */
EKSPORTO long long tatsp_sa(int n, int m, const double *tabela, const double *baze,
                            const int *hsm, int *nyjet, int maks_segment, double koha_max,
                            uint64_t seed, double T0, double T1, int kufiri_pa,
                            double *kosto_dal, double *hist_t, double *hist_k,
                            int hist_max, int *hist_n) {
    Ktx c = {n, m, tabela, baze, hsm};
    Rng r = {seed ? seed : 88172645463325252ULL};
    Gjendja akt, me_mira;
    int *kand = malloc(sizeof(int) * (n + 1)), *pa = malloc(sizeof(int) * (n + 1));
    int *h_re = malloc(sizeof(int) * n);
    double *k_re = malloc(sizeof(double) * n);
    if (!gjendja_e_re(&c, &akt) || !gjendja_e_re(&c, &me_mira) || !kand || !pa || !h_re || !k_re)
        return -1;
    inicializo(&c, &akt, nyjet);
    kopjo(&c, &me_mira, &akt);
    int hn = 0;
    if (hist_max > 0) { hist_t[0] = 0.0; hist_k[0] = me_mira.kosto; hn = 1; }

    double fillimi = tani(), T = T0;
    int pa_perm = 0;
    long long it = 0;
    int Lmax = maks_segment < 1 ? 1 : maks_segment;
    if (Lmax > n - 2) Lmax = n - 2;

    for (;; it++) {
        if (it % 100 == 0) {
            double progresi = (tani() - fillimi) / koha_max;
            if (progresi >= 1.0) break;
            T = T0 * pow(T1 / T0, progresi);
        }
        const int *ny = akt.nyjet;
        int s;
        if (rng_uniform(&r) < 0.7) {               /* insertion */
            int g = rng_int(&r, 1, Lmax);
            int i = rng_int(&r, 1, n - g);
            int lp = 0;
            for (int k = 0; k <= n; k++) if (k < i || k >= i + g) pa[lp++] = ny[k];
            if (harku(&c, pa[i - 1], pa[i]) < 0) continue;
            int j = rng_int(&r, 1, lp - 1);
            if (j == i) continue;
            if (harku(&c, pa[j - 1], ny[i]) < 0 || harku(&c, ny[i + g - 1], pa[j]) < 0) continue;
            memcpy(kand, pa, sizeof(int) * j);
            memcpy(kand + j, ny + i, sizeof(int) * g);
            memcpy(kand + j + g, pa + j, sizeof(int) * (lp - j));
            s = (i < j ? i : j) - 1;
        } else {                                    /* swap */
            int a = rng_int(&r, 1, n - 1), b = rng_int(&r, 1, n - 2);
            if (b >= a) b++;
            if (a > b) { int t = a; a = b; b = t; }
            memcpy(kand, ny, sizeof(int) * (n + 1));
            int t = kand[a]; kand[a] = kand[b]; kand[b] = t;
            int poz[4] = {a - 1, a, b - 1, b}, ok = 1;
            for (int z = 0; z < 4 && ok; z++)
                if (harku(&c, kand[poz[z]], kand[poz[z] + 1]) < 0) ok = 0;
            if (!ok) continue;
            s = a - 1;
        }
        double u = rng_uniform(&r);
        double kufiri = u > 0 ? akt.kosto - T * log(u) : INFINITY;
        double v = vlereso_nga(&c, &akt, kand, s, kufiri, h_re, k_re);
        if (v == INFINITY) {
            pa_perm++;
        } else {
            prano(&c, &akt, kand, s, h_re, k_re, v);
            if (akt.kosto < me_mira.kosto - 1e-9) {
                kopjo(&c, &me_mira, &akt);
                if (hn < hist_max) { hist_t[hn] = tani() - fillimi; hist_k[hn] = me_mira.kosto; hn++; }
                pa_perm = 0;
            } else {
                pa_perm++;
            }
        }
        if (pa_perm > kufiri_pa) { kopjo(&c, &akt, &me_mira); pa_perm = 0; }
    }
    memcpy(nyjet, me_mira.nyjet, sizeof(int) * (n + 1));
    *kosto_dal = me_mira.kosto;
    *hist_n = hn;
    liro(&akt); liro(&me_mira);
    free(kand); free(pa); free(h_re); free(k_re);
    return it;
}

/* ---------- matja e kohës (për src/kompleksiteti.py) ---------- */
/* Vlerëson 'perseritje' herë rrugët (numri rrugë njëra pas tjetrës, secila n+1
 * nyje) dhe kthen kohën mesatare të një vlerësimi në sekonda. */
EKSPORTO double tatsp_mat_kohen(int n, int m, const double *tabela, const double *baze,
                                const int *hsm, const int *rrugat, int numri, int perseritje) {
    Ktx c = {n, m, tabela, baze, hsm};
    Gjendja gj;
    if (!gjendja_e_re(&c, &gj)) return NAN;
    volatile double shuma = 0.0;
    double t0 = tani();
    for (int k = 0; k < perseritje; k++) {
        const int *r = rrugat + (size_t)(k % numri) * (n + 1);
        gj.prefiksi[0] = 0.0;
        shuma += vlereso_nga(&c, &gj, r, 0, INFINITY, gj.harqet, gj.kostot);
    }
    double t = (tani() - t0) / perseritje;
    liro(&gj);
    return t;
}
