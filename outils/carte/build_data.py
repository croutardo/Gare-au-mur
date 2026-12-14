import json, sys, openpyxl
sys.path.insert(0, '/home/claude/carte')
from italie import IT
pts = []
def load(f, country):
    wb = openpyxl.load_workbook(f'/mnt/project-files/prospection-gares/Prospection_gares_{f}.xlsx', read_only=True, data_only=True)
    rows = list(wb['Stations'].iter_rows(values_only=True))
    h = rows[0]; ix = {k: i for i, k in enumerate(h)}
    for r in rows[1:]:
        if not r[0] or r[ix['Latitude']] is None: continue
        g = r[ix['Gares hors téléskis (cible peinture)']] or 0
        name = r[ix['Station / secteur']]
        reg = r[ix['Région']] or ''
        if country == 'CH': reg = 'Suisse'
        pts.append([name, round(r[ix['Latitude']], 3), round(r[ix['Longitude']], 3), reg, country, g, r[ix['Score priorité']] or 0])
load('France', 'FR'); load('Suisse', 'CH')
for line in IT.split('\n'):
    n, la, lo, z = line.split(';')
    pts.append([n, float(la), float(lo), 'Alpes italiennes' if z == 'A' else 'Apennins et îles', 'IT', 0, 0])
from collections import Counter
print(Counter(p[3] for p in pts))
json.dump(pts, open('/home/claude/carte/stations.json', 'w'), ensure_ascii=False)
