"""Stream an adsb.lol day (tar on stdin); position of EVERY airborne aircraft at fixed instants (every 10 min), for
North America and central Europe. Counts at one moment, unlike hourly_all.py (distinct aircraft per hour).
Usage: ... | python3 -I snapshots.py OUT.jsonl.gz     one line per aircraft: [type, callsigns, [[minute, lat, lon, alt], ...]]"""
import sys, tarfile, gzip, json
BOX = [(22, 52, -130, -62), (45, 57, 3, 18)]
n = 0
with gzip.open(sys.argv[1], 'wt') as out, tarfile.open(fileobj=sys.stdin.buffer, mode='r|') as tar:
    for m in tar:
        if not (m.isfile() and '/traces/' in m.name): continue
        raw = tar.extractfile(m).read()
        try: raw = gzip.decompress(raw)
        except OSError: pass
        try: d = json.loads(raw)
        except ValueError: continue
        tr = d.get('trace') or []
        if not any(a < p[1] < b and c < p[2] < e for p in tr[::10] + tr[-1:] for a, b, c, e in BOX): continue
        calls = sorted({p[8].get('flight', '').strip() for p in tr if len(p) > 8 and isinstance(p[8], dict) and p[8].get('flight')} - {''})
        hits = []
        for p, q in zip(tr, tr[1:]):
            if p[3] == 'ground' or q[3] == 'ground' or q[0] - p[0] > 600 or q[0] <= p[0]: continue
            t = int(p[0] // 600 + 1) * 600
            while t <= q[0]:
                k = (t - p[0]) / (q[0] - p[0]); la = p[1] + k * (q[1] - p[1]); lo = p[2] + k * (q[2] - p[2])
                if any(a < la < b and c < lo < e for a, b, c, e in BOX): hits.append([t // 60, round(la, 3), round(lo, 3), p[3]])
                t += 600
        if hits: out.write(json.dumps([d.get('t'), calls, hits]) + '\n'); n += 1
print('DONE', n)
