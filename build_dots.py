"""Compact positions of airliners, cargo planes and FedEx feeder Caravans for the video, from snapshots.jsonl.gz.
Usage: python3 -I build_dots.py SNAP OUT_DOTS.json OUT_FEEDERS.json COUNTRIES.geojson
DOTS: [[cargo 0/1, region 0=NA 1=EU, start_step, [lon*100, lat*100, ...]]] one position every 10 min (step = minute/10 UTC)"""
import sys, gzip, json, re
CARGO={'FDX','UPS','GTI','ABX','ATN','CKS','PAC','SOO','WGN','CJT','AMF','BCS','DHK','DHX','DAE','CLX','ICV','GEC','MPH','TAY','ABR','SWN','NPT','MNB','CAO','CKK','CSS','YZR','NCA','ABW'}
FEED={'PCM','CFS','BVN','MTN','WIG','CPT'}   # airlines that fly FedEx's feeder Caravans
JET=re.compile(r'^(A3\d\w|A2\dN|A19N|A20N|A21N|B7\w\w|B3\wM|B3XM|BCS\d|CRJ\w|E1[3479]\w|E[27]\w\w|E75\w|DC\w\w|MD\d\w|DH8\w|AT[47]\w|SU95|B46\d|RJ\d\w|F70|F100)$')
out=[];feed=[];snap={}
for l in gzip.open(sys.argv[1],'rt'):
    t,calls,p=json.loads(l); t=t or ''
    pre={c[:3] for c in calls if len(c)>3 and c[:3].isalpha() and c[3:4].isdigit()}
    cargo=bool(pre&CARGO)
    if t=='C208' and pre&FEED:
        cur=[]
        for q in p+[[99999,0,0,0]]:
            if cur and q[0]-cur[-1][0]>10:
                if len(cur)>1: feed.append([3,[v for m,la,lo,_ in cur for v in(m*60,round(lo*1000),round(la*1000))]])
                cur=[]
            cur.append(q)
    if not(cargo or JET.match(t)): continue
    for reg in(0,1):
        cur=[]
        for q in [x for x in p if (x[2]<-50)==(reg==0)]+[[99999,0,0,0]]:
            m=q[0]
            keep=(m<=645 or m>=1070) if reg==0 else (m<=330 or m>=1000)
            if cur and (m-cur[-1][0]>10 or not keep):
                out.append([int(cargo),reg,cur[0][0]//10,[v for _,la,lo,_ in cur for v in(round(lo*100),round(la*100))]]); cur=[]
            if keep and m<99999: cur.append(q); snap.setdefault((reg,m),[]).append((q[2],q[1],cargo))
json.dump(out,open(sys.argv[2],'w'),separators=(',',':')); feed.sort(key=lambda f:f[1][0]); json.dump(feed,open(sys.argv[3],'w'),separators=(',',':'))
G={f['properties'].get('a3') or f['properties'].get('ADM0_A3'):f['geometry'] for f in json.load(open(sys.argv[4]))['features']}
def inside(g,x,y):
    for poly in (g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]):
        r=poly[0];c=False
        for (x1,y1),(x2,y2) in zip([a[:2] for a in r],[a[:2] for a in r[1:]]):
            if (y1>y)!=(y2>y) and x<(x2-x1)*(y-y1)/(y2-y1)+x1: c=not c
        if c: return True
for n,reg,m,k in(('US noon',0,1080,'USA'),('US 03',0,540,'USA'),('US 04',0,600,'USA'),('DE 04',1,180,'DEU')):
    s=[a for a in snap.get((reg,m),[]) if inside(G[k],a[0],a[1])]; print(n,len(s),'cargo',sum(a[2] for a in s)/max(1,len(s)))
print(len(out),'dot runs',len(feed),'feeder legs')
