"""Second computation of out/exposure43_tier2.csv by another route (plain loops, no pandas, nothing imported from code/).
All 43 sectors, both measures, OEWS May 2021, tasks with no type in. Exits with an error on a gap above 0.000002.
Run: python3 test/check_exposure.py [workdir]
"""
import collections, csv, os, sys, warnings
import openpyxl
warnings.filterwarnings('ignore')
W = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda f: os.path.join(W, f)

task = collections.defaultdict(lambda: [0, 0, 0])
with open(P('inputs/eloundou/full_labelset.tsv'), encoding='utf-8') as f:
    for r in csv.DictReader(f, delimiter='\t'):
        w = 2 if r['Task Type'] == 'Core' else 1
        a = task[r['O*NET-SOC Code']]
        a[0] += w * {'E0': 0, 'E1': 1, 'E2': .5}[r['human_labels']]
        a[1] += w * (r['human_labels'] != 'E0')
        a[2] += w
soc = collections.defaultdict(list)
for k, (b, g, w) in task.items():
    soc[k[:7]].append((b / w, g / w))
occ = {k: [sum(x[j] for x in v) / len(v) for j in (0, 1)] for k, v in soc.items()}

rows = openpyxl.load_workbook(P('inputs/oews/nat3d_M2021_dl.xlsx'), read_only=True).worksheets[0].iter_rows(values_only=True)
h = [str(x).upper() for x in next(rows)]
N, O, G, E = (h.index(c) for c in ('NAICS', 'OCC_CODE', 'O_GROUP', 'TOT_EMP'))
ind, tot = collections.defaultdict(lambda: [0, 0, 0]), {}
for r in rows:
    try:
        e = float(r[E])
    except (TypeError, ValueError):
        continue
    n = str(r[N])[:3]
    if r[G] == 'total':
        tot[n] = e
    elif r[G] == 'detailed' and r[O] in occ:
        a = ind[n]
        a[0] += e * occ[r[O]][0]; a[1] += e * occ[r[O]][1]; a[2] += e

conc = collections.defaultdict(set)
for r in openpyxl.load_workbook(P('inputs/census/2017_NAICS_to_ISIC_4.xlsx')).worksheets[0].iter_rows(min_row=2, values_only=True):
    if r[1] and str(r[1]) != '0':
        conc[str(r[1])].add(str(r[4]).strip().zfill(4))
n6 = collections.Counter(k[:3] for k in conc)

DIV = {'Agriculture': '01 02', 'Fishing': '03', 'Energy min.': '05 06', 'Non-energ. min': '07 08', 'Mining sup.': '09',
       'Food & tob.': '10 11 12', 'Textiles': '13 14 15', 'Wood prod.': '16', 'Paper/print.': '17 18', 'Coke/petrol.': '19',
       'Chemicals': '20', 'Pharma.': '21', 'Rubber/plast.': '22', 'Non-met. min': '23', 'Basic metals': '24', 'Fab. metals': '25',
       'Comp./elec.': '26', 'Elec. equip.': '27', 'Machinery': '28', 'Motor veh.': '29', 'Other trans.': '30',
       'Manuf./rep.': '31 32 33', 'Utilities': '35', 'Water/waste': '36 37 38 39', 'Construct.': '41 42 43',
       'Whole/retail': '45 46 47', 'Land trans.': '49', 'Water trans.': '50', 'Air trans.': '51', 'Warehouse': '52', 'Postal': '53',
       'Accom. & food': '55 56', 'Publish/AV': '58 59 60', 'Telecom.': '61', 'IT/info serv.': '62 63', 'Finance/ins.': '64 65 66',
       'Real estate': '68', 'Prof./tech.': '69 70 71 72 73 74 75', 'Admin/sup.': '77 78 79 80 81 82', 'Education': '85',
       'Health/soc.': '86 87 88', 'Arts/rec.': '90 91 92 93', 'Other serv.': '94 95 96'}
with open(P('out/exposure43_tier2.csv')) as f:
    ours = {r['sector']: r for r in csv.DictReader(f)}
assert set(ours) == set(DIV)
worst = 0
for s, divs in DIV.items():
    b = g = t = 0
    for k, isic in conc.items():
        if k[:3] in ind:
            for z in isic:
                if z[:2] in divs.split():
                    e = tot[k[:3]] / n6[k[:3]] / len(isic)
                    a = ind[k[:3]]
                    t += e; b += e * a[0] / a[2]; g += e * a[1] / a[2]
    worst = max(worst, abs(b / t - float(ours[s]['exp_baseline'])), abs(g / t - float(ours[s]['exp_expanded'])))
print(f'43 sectors, two measures, second computation: largest gap {worst:.7f}: ' + ('PASS' if worst < 2e-6 else 'FAIL'))
sys.exit(worst >= 2e-6)
