# НАШЕТО ЛАРГО (12.12.2026, София) — сглобката като една забележителност: П-образно около площада, оста запад→изток по −Z.
#   Партийният дом в оста (лице към +Z, запад), Министерският съвет — северното крило (−X, лице към площада), Президентството — южното (+X),
#   ЦУМ — по-навътре, зад (северно от) МС през улица; в средата стъклените куполи над Сердика, тревата, булевардите с платната, тротоари, дървета по южната страна.
#   ./uni.sh largo   (сградите: largo_zgradi.py; атлас: nash_atlas_largo.py)
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from largo_zgradi import *
U.nachalo('largo', seed=1956, grub=.8); b, l = B(), B(); H90 = PI / 2
MESTA = dict(partien_dom=(0.0, 0.0, 0.0), ms_largo=(H90, -75.0, 125.0), prezidentstvo=(-H90, 75.0, 125.0), tsum=(H90, -135.0, 160.0), serdika_kupoli=(0.0, 0.0, 110.0))
for q in (b, l):
    d = q is b; F = lambda a, c: a if d else c; M = lambda n: BT(q, *MESTA[n])
    partien(M('partien_dom'), d, False); krilo(M('ms_largo'), d, 0, False); krilo(M('prezidentstvo'), d, 1, False); tsum(M('tsum'), d, False); serdika(M('serdika_kupoli'), d, False)
    # земята: асфалт навсякъде, пешеходната ос, площадът пред Партийния дом, тротоарите покрай крилата
    rz = (-175.0, 150.0, -60.0, 300.0); prosto(q, rz, -.4, .02, 'asfalt'); pokriv(q, rz, .02, 'asfalt', F(24, 81))
    pokriv(q, (-26.0, 26.0, 40.0, 205.0), .04, 'kaldaram', F(10, 41)); pokriv(q, (-62.0, 62.0, 22.0, 40.0), .04, 'kaldaram', F(10, 31))
    for s in (-1, 1): pokriv(q, (*sorted((s * 50.0, s * 61.0)), 40.0, 215.0), .04, 'plocha', F(10, 88))
    pokriv(q, (-70.0, 70.0, -60.0, 22.0), .04, 'plocha', F(12, 70))
    if d:
        for z in range(55, 215, 24): dyrvo(q, 53.5, float(z), 9.0); fener(q, -52.0, float(z) + 12); fener(q, 52.0, float(z) + 12); fener(q, -24.5, float(z)); fener(q, 24.5, float(z))
o0, o1 = kraj(b, l, 30)
if '--render' in ARGV:
    V = {'snimka': ((-28, 58, 290), (4, 6, 70), 30, 1400, 900), 'os': ((0, 2.6, 205), (0, 24, 0), 30, 1400, 900), 'otgore': ((230, 260, 420), (0, 0, 120), 32, 1400, 900), 'iztok': ((120, 90, -170), (0, 10, 120), 30, 1400, 900)}
    snimki(o0, o1, V, ['snimka', 'os', 'otgore'], None, sila=1.1)
