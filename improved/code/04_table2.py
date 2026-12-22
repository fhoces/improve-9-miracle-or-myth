"""Step 4: Table 2 of the paper (PDF page 30): annual TFP growth from AI in the United States and its three parts.

Gains (equation 1) = 0.30 x exposure x adoption (0.23 or 0.40); times value added over output (equation 2); through the
model (equations 3 to 6); ten-year gain to an annual rate, compound (default) or divided by 10.
Tier 1: exposures as printed (Figure 4). Tier 2 (default): exposures computed from public data (step 3).
Run: python3 code/04_table2.py    Output: out/table2.csv, out/variants.csv; appends to out/checks.txt
"""
import csv, hashlib, importlib.util, os
import numpy as np, pandas as pd
from model import Economy

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda f: os.path.join(BASE, f)
MICRO, ADOPT, YEARS, CAPITAL = 0.30, (0.23, 0.40), 10, 1.5
PRINTED = {1: (.14, .09, .00, .24, .36), 2: (.37, .25, .00, .62, .93), 3: (.38, .24, -.08, .53, .80)}

def main():
    frozen = open(P('out/FREEZE.txt')).read()
    assert hashlib.sha256(open(P('out/choices.tsv'), 'rb').read()).hexdigest() in frozen, 'choices changed after the freeze'
    for f in ('out/fig4.csv', 'out/fig8.csv'):
        if not os.path.exists(P(f)):
            raise SystemExit(f'{f} is missing: run step 1 first (it needs the paper PDF)')
    if not os.path.exists(P('inputs/SectoralProductivityGains_website.xlsx')):
        raise SystemExit("inputs/SectoralProductivityGains_website.xlsx is missing: it is the OECD's file 'AI total factor productivity gains across sectors (US calibration)' on https://www.oecd.org/en/topics/policy-issues/productivity-and-long-term-growth/understanding-macro-effects-of-ai.html (download it in a browser)")
    s = pd.read_csv(P('out/sectors.csv')); Om = np.loadtxt(P('out/omega.csv'), delimiter=',', skiprows=1)
    t2 = pd.read_csv(P('out/exposure43_tier2.csv')).set_index('sector').loc[s.sector]
    f4 = pd.read_csv(P('out/fig4.csv')).set_index('sector').loc[s.sector]
    s['exp_baseline'], s['exp_expanded'] = f4.baseline.values, f4.expanded.values
    f8 = pd.read_csv(P('out/fig8.csv')).set_index('sector').loc[s.sector]
    import openpyxl
    po = {r[1]: r[2:5] for r in openpyxl.load_workbook(P('inputs/SectoralProductivityGains_website.xlsx'))['Data']
          .iter_rows(min_row=2, values_only=True) if r[1]}
    po = np.array([po[x] for x in s.sector], float)
    al = s.alpha.values
    def eco(**k):
        b = k.pop('beta', s.beta.values)
        return Economy(al, Om, b, **k)
    gains = lambda b, g: (MICRO * ADOPT[0] * np.asarray(b), MICRO * ADOPT[1] * np.asarray(g))
    g1, g2 = gains(s.exp_baseline, s.exp_expanded), gains(t2.exp_baseline, t2.exp_expanded)
    def run(e, g, mobile=True, factor_only=False, expo=False):
        ga = g * al
        if factor_only:
            Y = e.solve(np.ones(43), mobile, B=1 + g)[0]
        else:
            Y = e.solve(np.exp(ga) if expo else 1 + ga, mobile)[0]
        return Y - 1, e.parts(ga, Y - 1)
    ann = {'compound': lambda T: 100 * ((1 + T) ** (1 / YEARS) - 1), 'divided by 10': lambda T: 100 * T / YEARS}
    rows = []
    def add(tier, sc, label, T, parts):
        for a, f in ann.items():
            r = f(T) / T; pr = PRINTED[sc]
            rows.append(dict(tier=tier, scenario=sc, exposures=label, annualisation=a, ten_year_gain=T, direct=parts[0] * r, multiplier=parts[1] * r,
                             baumol=parts[2] * r, total=f(T), labour_productivity=CAPITAL * f(T), printed_total=pr[3],
                             gap_percent=100 * (f(T) / pr[3] - 1), within_4_percent=abs(f(T) / pr[3] - 1) <= .04,
                             equal_digits=round(f(T), 2) == pr[3], printed_parts='/'.join(f'{x:.2f}' for x in pr[:3])))
    e = eco()
    for tier, lab, g in (('tier 2 (default)', 'computed from public data', g2), ('tier 1', 'as printed, Figure 4', g1), ('tier 1, posted', 'OECD posted file', po[:, :2].T)):
        for sc in (1, 2):
            add(tier, sc, lab, *run(e, np.asarray(g[sc - 1])))
    e3 = eco(sigma=.01)
    for lab, g in (('as printed, Figure 8 triangles', f8.uneven.values), ('OECD posted file', po[:, 2])):
        add('scenario 3', 3, lab, *run(e3, g, mobile=False))
    d = pd.DataFrame(rows); d.to_csv(P('out/table2.csv'), index=False, float_format='%.5f')
    # reported variants (listed in out/choices.tsv before the run)
    spec = importlib.util.spec_from_file_location('exposure', P('code/03_exposure.py')); X = importlib.util.module_from_spec(spec); spec.loader.exec_module(X)
    v = []
    def var(name, e, g, **k):
        T = [run(e, x, **k)[0] for x in g]
        for a, f in ann.items():
            z = [f(t) for t in T]
            v.append(dict(variant=name, annualisation=a, scenario1=z[0], scenario2=z[1], both_within_4_percent=all(abs(x / y - 1) <= .04 for x, y in zip(z, (.24, .62))),
                          both_equal_digits=all(round(x, 2) == y for x, y in zip(z, (.24, .62)))))
    var('default: tier 2', e, g2)
    bk = s.final_raw.values
    var('tier 2, negative final shares kept', eco(beta=bk), g2)
    var('tier 2, productivity on the factor only (footnote 47)', e, g2, factor_only=True)
    var('tier 2, elasticity across inputs 0.001 (footnote 50)', eco(eps=.001), g2)
    var('tier 2, exponential shock', e, g2, expo=True)
    var('tier 1, Figure 4', e, g1); var('tier 1, OECD posted file', e, po[:, :2].T)
    smap = {r.sector: X.divisions(r.oecd_codes) for r in s.itertuples()}; c17, c22 = X.concordances()
    for y in X.YEARS:
        tot, det = X.oews(y); x = X.cells(tot, c17, c22, y); x['sector'] = [X.sector_of(i, smap) for i in x['isic']]; x = x[x.sector.notna()]
        for nt in X.NOTYPE:
            for fill in (False, True):
                ind, _ = X.industry_means(det, X.occupations(nt), fill)
                a = x.assign(b=x.n3.map(ind.b) * x.emp, g=x.n3.map(ind.g) * x.emp).groupby('sector')[['b', 'g', 'emp']].sum().loc[s.sector]
                var(f"public data: OEWS {y}, untyped tasks {nt}, combined codes {'filled' if fill else 'left out'}", e, gains(a.b / a.emp, a.g / a.emp))
    v = pd.DataFrame(v); v.to_csv(P('out/variants.csv'), index=False, float_format='%.5f')
    va = s.va_share.values
    L = ['Table 2 (step 4), printed 0.24 and 0.62:']
    for r in d.itertuples():
        L.append(f'{r.tier}, scenario {r.scenario}, {r.exposures}, {r.annualisation}: total {r.total:.4f} (printed {r.printed_total}, {r.gap_percent:+.1f}%), direct {r.direct:.3f}, '
                 f'multiplier {r.multiplier:.3f}, Baumol {r.baumol:+.4f} (printed {r.printed_parts}); labour productivity {r.labour_productivity:.3f}; '
                 f"within 4 percent {'PASS' if r.within_4_percent else 'FAIL'}, equal digits {'yes' if r.equal_digits else 'no'}")
    L.append(f'scenario 3 gains, value-added-weighted mean: triangles {va @ f8.uneven.values:.4f}, scenario 2 bars of Figure 8 {va @ f8.high.values:.4f} (the paper keeps the two equal, footnote 56)')
    L.append(f"variants with both values within 4 percent: {int(v.both_within_4_percent.sum())} of {len(v)}; by annualisation: {v.groupby('annualisation').both_within_4_percent.sum().to_dict()}")
    open(P('out/checks.txt'), 'a').write('\n'.join(L) + '\n'); print('\n'.join(L)); print(v.to_string())

if __name__ == '__main__':
    main()
