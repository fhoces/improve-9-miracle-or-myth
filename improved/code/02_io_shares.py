"""Step 2: shares of the 43-sector model from the OECD Input-Output table, United States 2019 (total flows, 2025 edition).

For each sector: value-added share, output over GDP, value added over output (alpha), final demand share (beta), and the
matrix Omega of intermediate input shares (row = using sector, sums to 1). GDP = value added of the 43 sectors.
Final demand = output less intermediate sales; negative values are set to zero and rescaled (default).
Then the plan's first gate: the value-added-weighted mean of the Figure 4 bars.
Run: python3 code/02_io_shares.py     Output: out/sectors.csv, out/omega.csv; appends to out/checks.txt
"""
import csv, os
import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda f: os.path.join(BASE, f)

def main():
    for f in ('out/fig4.csv', 'inputs/USA2019ttl.csv', 'inputs/sector_map.tsv'):
        if not os.path.exists(P(f)):
            raise SystemExit(f'{f} is missing: ' + ('run step 1 first (it needs the paper PDF)' if f.startswith('out') else 'see "Where to get the original materials" in README.md'))
    m = {r['label']: r['oecd_codes'].split() for r in csv.DictReader(open(P('inputs/sector_map.tsv')), delimiter='\t')}
    R = {r[0]: r for r in csv.reader(open(P('inputs/USA2019ttl.csv')))}
    h = R[''][1:]; S = list(m); ind = h[:h.index('T') + 1]
    used = [c for v in m.values() for c in v]
    assert len(ind) == 50 and len(used) == len(set(used)) and set(ind) - set(used) == {'O', 'T'} and len(S) == 43
    v = lambda row, col: float(R[row][1 + h.index(col)])
    Z = np.array([[sum(v('TTL_' + a, b) for a in m[i] for b in m[j]) for j in S] for i in S])     # supplier i, user j
    Y = np.array([sum(v('OUTPUT', c) for c in m[s]) for s in S]); V = np.array([sum(v('VALU', c) for c in m[s]) for s in S])
    al = V / Y; Om = (Z / Z.sum(0)).T
    f = (Y - ((1 - al) * Y) @ Om) / V.sum()
    assert abs(f.sum() - 1) < 1e-9
    f4 = {r['sector']: r for r in csv.DictReader(open(P('out/fig4.csv')))}
    b = np.clip(f, 0, None); b /= b.sum()
    with open(P('out/sectors.csv'), 'w', newline='') as fo:
        w = csv.writer(fo)
        w.writerow('sector oecd_codes va_share output_over_gdp alpha beta final_raw'.split())
        for i, s in enumerate(S):
            w.writerow([s, ' '.join(m[s])] + [repr(float(x)) for x in (V[i] / V.sum(), Y[i] / V.sum(), al[i], b[i], f[i])])
    np.savetxt(P('out/omega.csv'), Om, delimiter=',', header=','.join(s.replace(',', ' ') for s in S), comments='')
    sv = V / V.sum(); L = ['shares and first gate (step 2):']
    k = S.index('Coke/petrol.'); t = int(Om[k].argmax())
    L.append(f'Coke and petroleum buys most from {S[t]} ({100*Om[k, t]:.0f} percent; Figure 9 note: the vast majority from energy minerals): '
             + ('PASS' if S[t] == 'Energy min.' and Om[k, t] > .5 else 'FAIL'))
    L.append(f'output over GDP, sum: {Y.sum()/V.sum():.3f}; final demand negative in: '
             + ', '.join(f'{S[i]} {100*f[i]:.2f}%' for i in np.where(f < 0)[0]) + ' of GDP')
    for n, lo, hi, k in (('baseline', .334, .362, .069), ('expanded', .496, .537, .12)):
        e = np.array([float(f4[s][n]) for s in S]); mu = float(sv @ e)
        L.append(f'gate, value-added-weighted {n} exposure of the Figure 4 bars: {mu:.4f} (window {lo} to {hi}; unweighted {e.mean():.3f}): '
                 + ('PASS' if lo <= mu <= hi else 'FAIL'))
        d = float(sv @ (e * k * al)) * 10; tot = mu * k * 10
        L.append(f'   first-order parts, ten-year gain over 10: direct {d:.3f}, multiplier {tot - d:.3f}, sum {tot:.3f}')
    open(P('out/checks.txt'), 'a').write('\n'.join(L) + '\n'); print('\n'.join(L))

if __name__ == '__main__':
    main()
