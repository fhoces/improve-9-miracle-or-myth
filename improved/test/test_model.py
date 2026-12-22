"""Tests of code/model.py, written before it was run on the paper's scenarios. Run: python3 test/test_model.py"""
import os, sys
import numpy as np
from scipy.special import logsumexp
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'code'))
from model import Economy
rng = np.random.default_rng(1); out = []
def ok(name, gap, tol):
    out.append(gap < tol); print(f"{'PASS' if gap < tol else 'FAIL'}  {name}: {gap:.2e} (limit {tol:.0e})")
def economy(n=12, **k):
    Om = rng.dirichlet(np.ones(n) * .5, n) + 1e-9; Om /= Om.sum(1, keepdims=True)
    return Economy(rng.uniform(.3, .8, n), Om, rng.dirichlet(np.ones(n)), **k)
def feasible(e, A, r, Y):
    """The solved quantities put back into equations 3 to 5 of the paper, in ratios to the initial equilibrium."""
    X0 = (e.lam * (1 - e.al))[:, None] * e.Om
    m = X0 > 0
    lx = np.where(m, np.log(np.where(m, r['X'], 1) / np.where(m, X0, 1)), 0)
    k = (e.ep - 1) / e.ep; Xh = logsumexp(k * lx, axis=1, b=e.Om) / k                       # equation 4
    t = (e.th - 1) / e.th
    y = A * (e.al * (r['L'] / e.va) ** t + (1 - e.al) * np.exp(Xh) ** t) ** (1 / t)          # equation 3
    s = (e.si - 1) / e.si; b = e.be > 0
    Yq = (e.be[b] @ (r['c'][b] / e.be[b]) ** s) ** (1 / s)                                   # equation 5
    clear = np.max(abs(r['c'] + r['X'].sum(0) - r['y']) / r['y'])
    return max(np.max(abs(y / (r['y'] / e.lam) - 1)), abs(Yq / Y - 1), clear)
A = np.exp(rng.uniform(0, .2, 12))
for mob in (True, False):
    n = 'mobile' if mob else 'fixed'
    e = economy(theta=1., eps=1., sigma=1.)
    ok(f'all elasticities 1, {n} factors: log output equals the output-weighted sum', abs(np.log(e.solve(A, mob)[0]) - e.lam @ np.log(A)), 1e-10)
    e = economy(); d = 1e-5 * rng.uniform(size=12)
    ok(f'tiny shock, {n} factors: first-order sum holds', abs(e.solve(1 + d, mob)[0] - 1 - e.lam @ d) / (e.lam @ d), 1e-4)
    Y, r = e.solve(A, mob)
    ok(f'printed elasticities, {n} factors: solution satisfies equations 3 to 5 and markets clear', feasible(e, A, r, Y), 1e-7)
    ok(f'{n} factors: factor use adds to supply', np.max(abs(r['L'] / e.va - 1)) if not mob else abs(r['L'].sum() - 1), 1e-9)
e = economy(); u = np.full(12, 1.05) ; Y1, _ = e.solve(np.ones(12), B=u)
ok('same factor gain everywhere: output rises by that gain', abs(Y1 - 1.05), 1e-10)
ea = economy(sigma=.01)
Ym, Yf = ea.solve(A)[0], ea.solve(A, False)[0]
ok('fixed factors never beat mobile factors (excess)', max(Yf - Ym, 0), 1e-12)
# no input-output links, two sectors: closed form with mobile labour
s = .3; e = Economy(np.array([1., 1.]) - 1e-12, np.eye(2), np.array([.5, .5]), sigma=s); a = np.exp([0., 1.])
ok('two sectors without links, mobile: closed form', abs(e.solve(a)[0] - (.5 * a ** (s - 1)).sum() ** (1 / (s - 1))), 1e-8)
ok('two sectors without links, fixed: closed form', abs(e.solve(a, False)[0] - (.5 * a ** ((s - 1) / s)).sum() ** (s / (s - 1))), 1e-8)
# Table A.1 (PDF page 51) from equation 10 (PDF page 50) with rho = 1/(2 - sigma), two equal sectors
for la, want in (((.4, .6), (-.0065, -.0585)), ((0., 1.), (-.0125, -.1125))):
    for s, t in zip((.9, .1), want):
        rho = 1 / (2 - s); x = np.array(la)
        # with two equal sectors the cross term of equation 10 as printed is zero (1 - 1/2 - 1/2)
        ok(f'Table A.1 cell {t} from equation 10 as printed (sigma {s})', abs(.5 * (.25 * (1 - 1 / rho) * x ** 2).sum() - t), 5.1e-5)
print('ALL PASS' if all(out) else 'SOME FAILED'); sys.exit(not all(out))
