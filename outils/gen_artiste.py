import random, sys
out = sys.argv[1]
PAL = ["#C8102E", "#F2B400", "#1F3A5F", "#5D9BC0", "#2C3A2F", "#F06A23", "#E8A0AA", "#16171A"]
X0, X1, Y0, Y1 = 50, 550, 55, 225

def ronds():
    r = random.Random(3); s = []
    for _ in range(34):
        c = r.choice(PAL); rad = r.choice([6, 10, 16, 24, 34, 48])
        x = r.uniform(X0, X1); y = r.uniform(Y0, Y1)
        if r.random() < 0.3:
            s.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rad}" fill="none" stroke="{c}" stroke-width="5"></circle>')
        else:
            s.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rad}" fill="{c}" fill-opacity="0.9"></circle>')
    return s

def blob(r, cx, cy, rad, c):
    import math
    n = 7; pts = []
    for i in range(n):
        a = 2 * math.pi * i / n; k = rad * r.uniform(0.65, 1.25)
        pts.append((cx + k * math.cos(a), cy + k * math.sin(a) * 0.8))
    d = ""
    for i in range(n):
        p0 = pts[i - 1]; p1 = pts[i]; p2 = pts[(i + 1) % n]
        m1 = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2); m2 = ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2)
        if i == 0: d += f"M{m1[0]:.0f} {m1[1]:.0f} "
        d += f"Q{p1[0]:.0f} {p1[1]:.0f} {m2[0]:.0f} {m2[1]:.0f} "
    return f'<path d="{d}Z" fill="{c}"></path>'

def organique():
    r = random.Random(11); s = []
    for _ in range(22):
        s.append(blob(r, r.uniform(X0, X1), r.uniform(Y0, Y1), r.choice([22, 34, 48, 64]), r.choice(['#C8102E', '#F2B400', '#1F3A5F', '#5D9BC0', '#F06A23', '#E8A0AA', '#5E7F69'])))
    return s

def vagues():
    r = random.Random(5); s = []
    y = Y0 - 10; i = 0
    cols = ["#1F3A5F", "#5D9BC0", "#F1F0EA", "#C8102E", "#F2B400", "#2C3A2F", "#E8A0AA"]
    while y < Y1 + 20:
        h = r.choice([14, 20, 28]); c = cols[i % len(cols)]; i += 1
        d = f"M{X0-20} {y} "
        for x in range(X0 - 20, X1 + 40, 60):
            d += f"Q{x+30} {y + r.choice([-14, 14])} {x+60} {y} "
        d += f"L{X1+40} {y+h} "
        for x in range(X1 + 40, X0 - 40, -60):
            d += f"Q{x-30} {y + h + r.choice([-14, 14])} {x-60} {y+h} "
        s.append(f'<path d="{d}Z" fill="{c}"></path>')
        y += h - 2
    return s

def galets():
    r = random.Random(8); s = []
    for _ in range(40):
        c = r.choice(PAL)
        s.append(f'<ellipse cx="{r.uniform(X0,X1):.0f}" cy="{r.uniform(Y0,Y1):.0f}" rx="{r.choice([10,16,24,30])}" ry="{r.choice([6,9,12])}" transform="rotate({r.randint(-40,40)})" fill="{c}"></ellipse>')
    # rotate around origin would drift; use per-shape rotation centre instead
    s2 = []
    for e in s:
        import re
        m = re.search(r'cx="(\d+)" cy="(\d+)"', e)
        s2.append(e.replace('transform="rotate(', 'transform="rotate(').replace(')" fill', f' {m.group(1)} {m.group(2)})" fill'))
    return s2

motifs = {"0": ronds(), "1": organique(), "2": vagues(), "3": galets()}
with open(out, "w", encoding="utf-8") as f:
    for k, v in motifs.items():
        f.write(f"@@{k}\n" + "\n".join(v) + "\n")
