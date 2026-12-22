"""Step 1: read the bars of Figure 4 (PDF page 20) and Figure 8 (PDF page 24) of the paper, which are vector drawings.

Figure 4: exposure of 43 sectors to AI, baseline and expanded. Figure 8: ten-year gains by sector, low adoption, high
adoption with expanded capabilities, and (triangles) uneven gains. The sector labels are outlines, not text: they were
typed from a render. The two figures list the sectors in different orders, so they are joined by label.
Run: python3 code/01_read_figures.py <paper.pdf>     Output: out/fig4.csv, out/fig8.csv; starts out/checks.txt
The two figure files hold the bars as read off the paper. They are made here and are not part of the repository.
"""
import csv, os, sys
import fitz, openpyxl

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda f: os.path.join(BASE, f)
FIG4 = ('Agriculture|Fishing|Non-energ. min|Food & tob.|Accom. & food|Wood prod.|Construct.|Basic metals|Rubber/plast.|'
        'Warehouse|Non-met. min|Fab. metals|Textiles|Mining sup.|Land trans.|Postal|Paper/print.|Manuf./rep.|Water/waste|'
        'Motor veh.|Other trans.|Coke/petrol.|Water trans.|Air trans.|Machinery|Chemicals|Energy min.|Pharma.|Admin/sup.|'
        'Utilities|Elec. equip.|Arts/rec.|Other serv.|Health/soc.|Whole/retail|Education|Real estate|Comp./elec.|Telecom.|'
        'Prof./tech.|Publish/AV|IT/info serv.|Finance/ins.').split('|')
FIG8 = ('Agriculture|Fishing|Non-energ. min|Food & tob.|Wood prod.|Accom. & food|Construct.|Basic metals|Rubber/plast.|'
        'Warehouse|Land trans.|Non-met. min|Mining sup.|Textiles|Fab. metals|Postal|Paper/print.|Water/waste|Manuf./rep.|'
        'Motor veh.|Other trans.|Water trans.|Air trans.|Coke/petrol.|Machinery|Chemicals|Energy min.|Pharma.|Admin/sup.|'
        'Utilities|Elec. equip.|Arts/rec.|Other serv.|Health/soc.|Whole/retail|Education|Real estate|Comp./elec.|Telecom.|'
        'Prof./tech.|Publish/AV|IT/info serv.|Finance/ins.').split('|')

def bars(page, colour):
    for p in page.get_drawings():
        r = [i[1] for i in p['items'] if i[0] == 're']
        if len(r) == 43 and p.get('fill') and max(abs(a - b) for a, b in zip(p['fill'], colour)) < 0.02:
            return sorted(r, key=lambda x: x.x0)
    raise SystemExit('bars not found')

def main():
    if len(sys.argv) < 2 or not os.path.exists(sys.argv[1]):
        raise SystemExit('the paper PDF is missing: OECD Artificial Intelligence Papers No. 29, https://doi.org/10.1787/b524a072-en; pass its path as the argument')
    if not os.path.exists(P('inputs/SectoralProductivityGains_website.xlsx')):
        raise SystemExit("inputs/SectoralProductivityGains_website.xlsx is missing: it is the OECD's file 'AI total factor productivity gains across sectors (US calibration)' on https://www.oecd.org/en/topics/policy-issues/productivity-and-long-term-growth/understanding-macro-effects-of-ai.html (download it in a browser)")
    d = fitz.open(sys.argv[1])
    a = d[19]                                                   # zero at y 295.4; 0.1 = 16.56 points (grid lines)
    f4 = [[(295.4 - b.y0) / 165.6 for b in bars(a, c)] for c in ((0.01, 0.48, 0.76), (0.55, 0.78, 0.25))]
    b8 = d[23]                                                  # zero at y 453.3; 5 percent = 43.3 points
    f8 = [[(453.3 - b.y0) / 866.0 for b in bars(b8, c)] for c in ((0.27, 0.45, 0.77), (0.5, 0.5, 0.5))]
    tri = sorted((p['rect'] for p in b8.get_drawings() if p.get('fill') == (1.0, 0.0, 0.0) and p['rect'].x0 < 495
                  and p['rect'].width < 6 and p['rect'].y0 > 200), key=lambda r: r.x0)
    posted = {r[1]: r[2:5] for r in openpyxl.load_workbook(P('inputs/SectoralProductivityGains_website.xlsx'))['Data']
              .iter_rows(min_row=2, values_only=True) if r[1]}
    tri = [t for t in tri if min(abs((t.x0 + t.x1) / 2 - (b.x0 + b.x1) / 2) for b in bars(b8, (0.27, 0.45, 0.77))) < 4]
    # one triangle sits in the legend: it is the one that shares its column with another at the legend's height
    cols = {}
    for t in tri:
        cols.setdefault(round((t.x0 - 117.0) / 8.915), []).append(t)
    assert sorted(cols) == list(range(43)), sorted(cols)
    f8.append([(453.3 - (max(cols[i], key=lambda r: r.y0).y0 + max(cols[i], key=lambda r: r.y0).y1) / 2) / 866.0 for i in range(43)])
    assert len(set(FIG4)) == len(set(FIG8)) == 43 and set(FIG4) == set(FIG8) == set(posted)
    for name, labs, cs, head in (('fig4', FIG4, f4, ['baseline', 'expanded']), ('fig8', FIG8, f8, ['low', 'high', 'uneven'])):
        with open(P(f'out/{name}.csv'), 'w', newline='') as f:
            w = csv.writer(f); w.writerow(['sector'] + head)
            w.writerows([l] + [f'{c[i]:.5f}' for c in cs] for i, l in enumerate(labs))
    L = ['figure reads (step 1):',
         f'Figure 4: sum of 43 baseline bars {sum(f4[0]):.2f} (plan read 11.73), expanded {sum(f4[1]):.2f} (plan read 18.21)']
    for j, n in enumerate(('low', 'high', 'uneven')):
        g = max((abs(f8[j][i] - posted[l][j]), l) for i, l in enumerate(FIG8))
        L.append(f'Figure 8 {n}: largest gap to the OECD posted file {100*g[0]:.3f} points of ten-year gain ({g[1]}): '
                 + ('PASS' if g[0] < 0.002 else 'FAIL'))
    for j, (n, k) in enumerate((('baseline', 0.069), ('expanded', 0.12))):
        g = sorted(((posted[l][j] / k - f4[j][i], l) for i, l in enumerate(FIG4)), key=lambda t: -abs(t[0]))
        L.append(f'Figure 4 {n} against posted gain / {k}: mean absolute gap {sum(abs(x[0]) for x in g)/43:.4f}, largest '
                 + ', '.join(f'{l} {v:+.4f}' for v, l in g[:3]))
    open(P('out/checks.txt'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))

if __name__ == '__main__':
    main()
