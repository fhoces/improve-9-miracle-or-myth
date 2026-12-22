"""Second check, written after the build and after its results were known (22 December 2026). It changes no result of the build.
1. How much of scenarios 1 and 2 of Table 2 comes from the model and how much from a plain weighted sum of sector gains.
2. What each BLS year gives (read from out/variants.csv and out/exposure43_variants.csv).
3. Scenario 4 of Table 3 (PDF page 36): the model on uneven gains that need no figure of the paper. The table does not say which
   exposure it uses, and says "three" sectors where its note says "four". All four readings are shown.
Run: python3 test/second_check.py   (after steps 1 to 4)    Output: out/second_check.txt
"""
import os, sys
import numpy as np, pandas as pd
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(W, 'code'))
from model import Economy
P = lambda f: os.path.join(W, 'out', f)
s = pd.read_csv(P('sectors.csv')); Om = np.loadtxt(P('omega.csv'), delimiter=',', skiprows=1)
x = pd.read_csv(P('exposure43_tier2.csv')).set_index('sector').loc[s.sector]
al, va, lam, be = s.alpha.values, s.va_share.values, s.output_over_gdp.values, s.beta.values
comp = lambda T: 100 * ((1 + T) ** .1 - 1)
g = (.30 * .23 * x.exp_baseline.values, .30 * .40 * x.exp_expanded.values)
L = ['1. Scenarios 1 and 2, exposures from public data (printed 0.24 and 0.62)']
def line(name, T):
    L.append(f'{name}: compound {comp(T[0]):.4f} and {comp(T[1]):.4f}; divided by 10 {10*T[0]:.4f} and {10*T[1]:.4f}')
line('full model', [Economy(al, Om, be).solve(1 + a * al)[0] - 1 for a in g])
line('no model, gains weighted by value-added shares', [va @ a for a in g])
mix = np.tile(lam / lam.sum(), (43, 1)); f = np.clip(lam - ((1 - al) * lam) @ mix, 0, None)
line('model with one input mix for every sector', [Economy(al, mix, f / f.sum()).solve(1 + a * al)[0] - 1 for a in g])
line('no weights, plain mean of the 43 gains', [a.mean() for a in g])
L.append('2. BLS year (tasks with no type kept, occupations with no rating left out)')
v = pd.read_csv(P('variants.csv')); e = pd.read_csv(P('exposure43_variants.csv'))
for y in (2019, 2021, 2022, 2023):
    r = v[v.variant == f'public data: OEWS {y}, untyped tasks in, combined codes left out'].set_index('annualisation')
    q = e[(e.oews == y) & (e.no_type_tasks == 'in') & (e.combined_codes == 'left out')].iloc[0]
    c, d = r.loc['compound'], r.loc['divided by 10']
    L.append(f'May {y}: mean gap to Figure 4 {q.mean_abs_gap:.4f}; compound {c.scenario1:.3f} and {c.scenario2:.3f}; divided by 10 {d.scenario1:.3f} and {d.scenario2:.3f}')
L.append('3. Scenario 4 of Table 3 (printed: direct 0.55, multiplier 0.37, Baumol -0.30, total 0.61)')
for col in ('exp_expanded', 'exp_baseline'):
    for n, top in (('four', ['IT/info serv.', 'Finance/ins.', 'Prof./tech.', 'Publish/AV']), ('three', ['IT/info serv.', 'Finance/ins.', 'Publish/AV'])):
        a = np.where(s.sector.isin(top), 1.0, .14) * .40 * x[col].values
        m = Economy(al, Om, be, sigma=.01); T = m.solve(1 + a * al, mobile=False)[0] - 1; p = m.parts(a * al, T)
        for lab, r in (('compound', comp(T) / T), ('divided by 10', 10)):
            L.append(f'{col[4:]} exposure, {n} sectors, {lab}: direct {r*p[0]:.3f}, multiplier {r*p[1]:.3f}, Baumol {r*p[2]:+.3f}, total {r*T:.3f}')
open(P('second_check.txt'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
