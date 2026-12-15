"""Stream an adsb.lol globe_history day (tar on stdin) and keep only cargo-operator traces.
Usage: (curl -sL URL.aa; curl -sL URL.ab) | python3 -I filter_cargo.py OUT.jsonl.gz STATS.json
Output per aircraft (ODbL derived data): icao, reg, type, callsigns, day start ts,
points [sec_offset, lat, lon, alt_ft|'ground', gs_kt]."""
import sys, tarfile, gzip, json, time, collections
CARGO = {  # ICAO airline designators of cargo-only operators
 'FDX':'FedEx','UPS':'UPS','GTI':'Atlas Air','ABX':'ABX Air','ATN':'ATI','CKS':'Kalitta',
 'PAC':'Polar','SOO':'Southern Air','WGN':'Western Global','CJT':'Cargojet','AMF':'Ameriflight',
 'BCS':'DHL (EAT Leipzig)','DHK':'DHL Air UK','DHX':'DHL Intl Aviation ME','DAE':'DHL Aero Expreso',
 'CLX':'Cargolux','ICV':'Cargolux Italia','GEC':'Lufthansa Cargo','MPH':'Martinair','TAY':'ASL Belgium',
 'ABR':'ASL Ireland','SWN':'West Atlantic','NPT':'West Atlantic UK','MNB':'MNG','CAO':'Air China Cargo',
 'CKK':'China Cargo','CSS':'SF Airlines','YZR':'YTO Cargo','NCA':'Nippon Cargo','ABW':'AirBridgeCargo',
}
out, statp = sys.argv[1], sys.argv[2]
seen = kept = 0; per_op = collections.Counter(); t0 = time.time(); nbytes = 0
with gzip.open(out, 'wt') as fo, tarfile.open(fileobj=sys.stdin.buffer, mode='r|') as tar:
    for m in tar:
        nbytes += m.size
        if not (m.isfile() and '/traces/' in m.name): continue
        seen += 1
        raw = tar.extractfile(m).read()
        try: raw = gzip.decompress(raw)
        except OSError: pass
        try: d = json.loads(raw)
        except ValueError: continue
        tr = d.get('trace') or []
        calls = sorted({(p[8] or {}).get('flight','').strip() for p in tr if len(p) > 8 and isinstance(p[8], dict)} - {''})
        ops = {c[:3] for c in calls if c[:3] in CARGO and c[3:4].isdigit()}
        if not ops: continue
        kept += 1; per_op.update(ops)
        pts = [[round(p[0]), round(p[1], 4), round(p[2], 4), p[3], p[4] if p[4] is None else round(p[4])] for p in tr]
        fo.write(json.dumps({'icao': d.get('icao'), 'reg': d.get('r'), 'type': d.get('t'), 'desc': d.get('desc'),
                             'ts': d.get('timestamp'), 'callsigns': calls, 'ops': sorted(ops), 'points': pts}) + '\n')
        if seen % 20000 == 0:
            print(f'{time.time()-t0:6.0f}s  {nbytes/1e9:5.2f} GB  aircraft {seen}  cargo {kept}', flush=True)
json.dump({'aircraft_seen': seen, 'cargo_kept': kept, 'per_operator': dict(per_op.most_common()),
           'seconds': round(time.time()-t0), 'bytes_uncompressed_tar': nbytes}, open(statp, 'w'), indent=1)
print('DONE', seen, kept, flush=True)
