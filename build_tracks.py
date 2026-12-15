"""Compact, time-true tracks for the video's TrackLayer from the filtered cargo day.
Simplified in space AND time: a dropped point is never more than EPS degrees from where the plane is drawn at that second.
Gaps up to 30 min are bridged (straight line); longer gaps split the track. Usage: python3 -I build_tracks.py IN.jsonl.gz OUT.json
Output: {"t0": epoch, "pieces": [[op, [t, lon*1000, lat*1000, ...]]]}  op 0 = FedEx, 1 = UPS, 2 = other cargo airlines (ODbL derived data)"""
import sys, gzip, json, math
EPS, GAP = 0.03, 1800
def simp(P):
    keep = {0, len(P) - 1}; st = [(0, len(P) - 1)]
    while st:
        i, j = st.pop(); a, b = P[i], P[j]; m, k = 0, None
        for n in range(i + 1, j):
            f = (P[n][0] - a[0]) / max(1, b[0] - a[0])
            d = math.hypot((a[1] + f * (b[1] - a[1]) - P[n][1]) * math.cos(math.radians(P[n][2])), a[2] + f * (b[2] - a[2]) - P[n][2])
            if d > m: m, k = d, n
        if k and m > EPS: keep.add(k); st += [(i, k), (k, j)]
    return [P[i] for i in sorted(keep)]
pieces, t0 = [], None; npt = 0
for l in gzip.open(sys.argv[1], 'rt'):
    a = json.loads(l); t0 = t0 or a['ts']; off = a['ts'] - t0
    op = 0 if 'FDX' in a['ops'] else 1 if 'UPS' in a['ops'] else 2
    cur = []
    def flush():
        global npt
        if len(cur) > 5 and cur[-1][0] - cur[0][0] > 300:
            s = simp(cur); npt += len(s)
            pieces.append([op, [v for p in s for v in (round(p[0]), round(p[1] * 1000), round(p[2] * 1000))]])
    for p in a['points']:
        air = p[3] != 'ground'
        if cur and (not air or p[0] + off - cur[-1][0] > GAP or abs(p[2] - cur[-1][1]) > 90):
            flush(); cur = []
        if air: cur.append((p[0] + off, p[2], p[1]))
    flush()
pieces.sort(key=lambda q: q[1][0])
json.dump({'t0': t0, 'pieces': pieces}, open(sys.argv[2], 'w'), separators=(',', ':'))
print(len(pieces), 'flights/pieces', npt, 'points')
