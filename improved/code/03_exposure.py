"""Step 3: US sector exposures computed from public data (Annex A, section 4.1, PDF pages 58 and 59).

Tasks to occupations: human labels of Eloundou and others; baseline (beta) = E1 + 0.5 x E2, expanded (gamma) =
E1 + E2; core tasks weigh 2, all others 1; simple mean over the O*NET codes that share a 6-digit SOC code.
Occupations to industries: BLS OEWS national file, NAICS 3 digits, detailed occupations, employment weights.
Industries to sectors: the employment of a 3-digit industry is spread evenly over its 6-digit codes, then evenly
over the ISIC 4-digit codes of each 6-digit code (Census concordance, 2017 NAICS to ISIC Rev. 4); a sector is the
employment-weighted mean over its cells. The 2022 and 2023 OEWS files use 2022 NAICS: their 6-digit codes go
through the Census 2022-to-2017 table first, evenly.
Variants: OEWS May 2019, 2021, 2022, 2023; tasks with no type in (weight 1) or out. The variant kept is the one
closest to the Figure 4 bars of step 1 (mean absolute gap over the 43 sectors and both measures). Table 2 is not
looked at here. An occupation with no label, or an employment figure the BLS suppresses, is left out of the
industry mean; the share is printed. A sensitivity gives the combined OEWS codes (last digit 0) the mean of their parts.
Run: python3 code/03_exposure.py   (after steps 1 and 2)
Output: out/exposure43_variants.csv, out/exposure43_tier2.csv; lines appended to out/checks.txt
"""
import csv, os, re, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore', category=UserWarning)

BASE = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
YEARS, NOTYPE = [2019, 2021, 2022, 2023], ['in', 'out']
P = lambda *a: os.path.join(BASE, *a)

def occupations(notype):
    t = pd.read_csv(P('inputs/eloundou/full_labelset.tsv'), sep='\t', dtype=str)
    assert set(t['human_labels']) == {'E0', 'E1', 'E2'}
    t['b'] = t['human_labels'].map({'E0': 0.0, 'E1': 1.0, 'E2': 0.5})
    t['g'] = t['human_labels'].map({'E0': 0.0, 'E1': 1.0, 'E2': 1.0})
    t['w'] = t['Task Type'].map({'Core': 2.0, 'Supplemental': 1.0}).fillna(1.0 if notype == 'in' else 0.0)
    t = t[t['w'] > 0]
    for c in 'bg':
        t[c + 'w'] = t[c] * t['w']
    o = t.groupby('O*NET-SOC Code')[['bw', 'gw', 'w']].sum()
    o = pd.DataFrame({'b': o.bw / o.w, 'g': o.gw / o.w})
    return o.groupby(o.index.str[:7]).mean()                  # 8-digit O*NET codes to 6-digit SOC

def oews(year):
    d = pd.read_excel(P(f'inputs/oews/nat3d_M{year}_dl.xlsx'), dtype=str)
    d.columns = [c.upper() for c in d.columns]
    d['emp'] = pd.to_numeric(d['TOT_EMP'], errors='coerce')   # '**' = suppressed by the BLS
    d['n3'] = d['NAICS'].str[:3]
    tot = d[d['O_GROUP'] == 'total'].set_index('n3')['emp']
    det = d[d['O_GROUP'] == 'detailed'][['n3', 'OCC_CODE', 'emp']]
    assert tot.index.is_unique and not det.duplicated(['n3', 'OCC_CODE']).any()
    return tot, det

def industry_means(det, occ, fill):
    """Employment-weighted exposure of each 3-digit industry, and the share of employment with a label."""
    o = occ
    if fill:                                                  # sensitivity: 31-1120 = mean of 31-1121, 31-1122
        miss = [c for c in det['OCC_CODE'].unique() if c not in occ.index and c.endswith('0')]
        add = {c: occ[occ.index.str[:6] == c[:6]].mean() for c in miss if (occ.index.str[:6] == c[:6]).any()}
        o = pd.concat([occ, pd.DataFrame(add).T])
    m = det.merge(o, left_on='OCC_CODE', right_index=True, how='left')
    known = m[m['emp'].notna()]
    ok = known[known['b'].notna()]
    s = ok.assign(b=ok.b * ok.emp, g=ok.g * ok.emp).groupby('n3')[['b', 'g', 'emp']].sum()
    return pd.DataFrame({'b': s.b / s.emp, 'g': s.g / s.emp}), ok['emp'].sum() / known['emp'].sum()

def concordances():
    c = pd.read_excel(P('inputs/census/2017_NAICS_to_ISIC_4.xlsx'), dtype=str).iloc[:, [1, 4]]
    c.columns = ['n17', 'isic']
    c = c[c['n17'] != '0'].dropna().drop_duplicates()         # code 0 = households' own use (ISIC 98)
    c['isic'] = c['isic'].str.strip().str.zfill(4)            # the file drops the leading zero
    d = pd.read_excel(P('inputs/census/2022_to_2017_NAICS.xlsx'), header=None, skiprows=3, dtype=str).iloc[:, [0, 2]]
    d.columns = ['n22', 'n17']
    d = d.dropna().drop_duplicates()
    return c, d

def cells(tot, c17, c22, year):
    """One row per (3-digit industry, 6-digit code, ISIC code) with its share of the industry's employment."""
    if year >= 2022:
        a = c22.assign(n3=c22['n22'].str[:3])
        a = a[a['n3'].isin(tot.index)]
        a['s'] = 1 / a.groupby('n3')['n22'].transform('nunique') / a.groupby('n22')['n17'].transform('size')
    else:
        a = c17[['n17']].drop_duplicates()
        a['n3'] = a['n17'].str[:3]
        a = a[a['n3'].isin(tot.index)]
        a['s'] = 1 / a.groupby('n3')['n17'].transform('size')
    x = a.merge(c17, on='n17', how='left')
    assert x['isic'].notna().all(), x[x['isic'].isna()]
    x['s'] = x['s'] / x.groupby([c for c in ['n3', 'n22', 'n17'] if c in x])['isic'].transform('size')
    x['emp'] = x['s'] * x['n3'].map(tot)
    lost = set(tot.index) - set(x['n3'])
    assert lost <= {'999'}, lost                              # 999 = government, no NAICS code
    assert abs(x['emp'].sum() / tot.drop('999').sum() - 1) < 1e-9
    return x

def sector_of(code, smap):
    d = code[:2]
    return next((s for s, divs in smap.items() if d in divs), None)

def divisions(oecd):
    """ISIC divisions of an OECD industry code: C10T12 = 10, 11, 12; C301 and C302T309 = 30; a letter = its section."""
    sec = {'D': '35', 'E': '36 37 38 39', 'F': '41 42 43', 'G': '45 46 47', 'I': '55 56', 'K': '64 65 66', 'L': '68',
           'M': '69 70 71 72 73 74 75', 'N': '77 78 79 80 81 82', 'P': '85', 'Q': '86 87 88', 'R': '90 91 92 93',
           'S': '94 95 96'}
    out = set()
    for c in oecd.split():
        if c in sec:
            out |= set(sec[c].split()); continue
        n = re.sub(r'^[A-Z]', '', c)
        if 'T' in n and len(n) == 5:
            a, b = n.split('T'); out |= {f'{i:02d}' for i in range(int(a), int(b) + 1)}
        elif '_' in n:
            out |= set(n.split('_'))
        else:
            out.add(n[:2])                                    # C24A, C24B, C301, C302T309
    return out

def main():
    if not os.path.exists(P('out/fig4.csv')):
        raise SystemExit('out/fig4.csv is missing: run step 1 first (it needs the paper PDF)')
    sec = pd.read_csv(P('out/sectors.csv'))
    f4 = pd.read_csv(P('out/fig4.csv')).set_index('sector').loc[sec.sector]       # the yardstick: Figure 4 as read in step 1
    sec['exp_baseline'], sec['exp_expanded'] = f4.baseline.values, f4.expanded.values
    smap = {r.sector: divisions(r.oecd_codes) for r in sec.itertuples()}
    alld = [d for v in smap.values() for d in v]
    assert len(alld) == len(set(alld)) == 84, len(alld)       # the 88 ISIC divisions less 84, 97, 98 and 99, none twice
    c17, c22 = concordances()
    res, rows = {}, []
    for y in YEARS:
        tot, det = oews(y)
        x = cells(tot, c17, c22, y)
        x['sector'] = [sector_of(i, smap) for i in x['isic']]
        inn = x[x['sector'].notna()]
        for nt in NOTYPE:
            occ = occupations(nt)
            for fill in (False, True):
                ind, cover = industry_means(det, occ, fill)
                z = inn.assign(b=inn['n3'].map(ind.b) * inn.emp, g=inn['n3'].map(ind.g) * inn.emp)
                a = z.groupby('sector')[['b', 'g', 'emp']].sum()
                e = pd.DataFrame({'b': a.b / a.emp, 'g': a.g / a.emp}).reindex(sec['sector'])
                gb = (e.b.values - sec.exp_baseline.values); gg = (e.g.values - sec.exp_expanded.values)
                rows.append({'oews': y, 'no_type_tasks': nt, 'combined_codes': 'filled' if fill else 'left out',
                             'sectors': int(e.b.notna().sum()), 'employment_with_label': round(cover, 4),
                             'mean_abs_gap_baseline': np.nanmean(abs(gb)), 'mean_abs_gap_expanded': np.nanmean(abs(gg)),
                             'mean_gap_baseline': np.nanmean(gb), 'mean_gap_expanded': np.nanmean(gg),
                             'va_weighted_baseline': float(np.nansum(sec.va_share.values * e.b.values)),
                             'va_weighted_expanded': float(np.nansum(sec.va_share.values * e.g.values)),
                             'max_abs_gap': np.nanmax(abs(np.r_[gb, gg])),
                             'employment_outside_43': round(x[x.sector.isna()].emp.sum() / x.emp.sum(), 4)})
                rows[-1]['mean_abs_gap'] = (rows[-1]['mean_abs_gap_baseline'] + rows[-1]['mean_abs_gap_expanded']) / 2
                res[(y, nt, fill)] = e
    v = pd.DataFrame(rows)
    own = v[v.combined_codes == 'left out']
    best = own.loc[own.mean_abs_gap.idxmin()]
    v['kept'] = ['yes' if i == best.name else '' for i in v.index]
    v.to_csv(P('out/exposure43_variants.csv'), index=False, float_format='%.5f')
    e = res[(best.oews, best.no_type_tasks, False)]
    missing = list(e.index[e.b.isna()])
    out = pd.DataFrame({'sector': sec.sector, 'va_share': sec.va_share, 'exp_baseline': e.b.values, 'exp_expanded': e.g.values,
                        'fig4_baseline': sec.exp_baseline, 'fig4_expanded': sec.exp_expanded})
    out['gap_baseline'] = out.exp_baseline - out.fig4_baseline
    out['gap_expanded'] = out.exp_expanded - out.fig4_expanded
    assert not missing, missing
    out[['sector', 'va_share', 'exp_baseline', 'exp_expanded']].to_csv(P('out/exposure43_tier2.csv'), index=False, float_format='%.6f')   # Figure 4 values stay out of the file
    r = np.corrcoef(out.exp_baseline, out.fig4_baseline)[0, 1], np.corrcoef(out.exp_expanded, out.fig4_expanded)[0, 1]
    w = out.va_share
    big = out.reindex(out.gap_expanded.abs().sort_values(ascending=False).index)[:4]
    lines = ['exposure checks (step 3), computed from public data against the Figure 4 bars:',
             f'variant kept: OEWS May {best.oews}, tasks with no type {best.no_type_tasks}; mean absolute gap over {best.sectors} sectors '
             f'{best.mean_abs_gap_baseline:.4f} (baseline), {best.mean_abs_gap_expanded:.4f} (expanded): '
             + ('PASS' if max(best.mean_abs_gap_baseline, best.mean_abs_gap_expanded) <= 0.03 else 'FAIL') + ' (0.03 or less)',
             f'all 8 variants: mean absolute gap {own.mean_abs_gap.min():.4f} to {own.mean_abs_gap.max():.4f}; correlation of the kept one '
             f'{r[0]:.3f} (baseline), {r[1]:.3f} (expanded)',
             'largest gaps (expanded, ours less Figure 4): ' + '; '.join(f'{b.sector} {b.gap_expanded:+.3f}' for b in big.itertuples()),
             f'VA-weighted exposure: baseline {sum(w*out.exp_baseline):.3f} (Figure 4 {sum(w*out.fig4_baseline):.3f}), '
             f'expanded {sum(w*out.exp_expanded):.3f} (Figure 4 {sum(w*out.fig4_expanded):.3f})',
             f'employment in occupations with a label: {best.employment_with_label:.3f}; the rest is left out of the industry means']
    with open(P('out/checks.txt'), 'a') as f:
        f.write('\n'.join(lines) + '\n')
    print('\n'.join(lines)); print(v.to_string())

if __name__ == '__main__':
    main()
