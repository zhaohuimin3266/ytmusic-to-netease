import json, sys, time, re, urllib.request, urllib.parse
S = sys.argv[1]
liked = json.load(open(f'{S}/liked.json'))
H = {'Referer': 'https://music.163.com/', 'User-Agent': 'Mozilla/5.0', 'Cookie': 'NMTID=1'}
def norm(s): return re.sub(r'[\s\W_]+', '', (s or '').lower())
def search(q):
    data = urllib.parse.urlencode({'s': q, 'type': 1, 'limit': 10, 'offset': 0}).encode()
    for _ in range(3):
        try:
            r = urllib.request.urlopen(urllib.request.Request('https://music.163.com/api/cloudsearch/pc', data, H), timeout=15)
            return json.load(r).get('result', {}).get('songs', []) or []
        except Exception: time.sleep(2)
    return []
out = []
for i, t in enumerate(liked):
    title = t['title']; arts = [a['name'] for a in (t.get('artists') or [])]
    dur = t.get('duration_seconds') or 0
    songs = search(f"{title} {' '.join(arts[:2])}") or search(title)
    best, bs = None, -1
    for s in songs:
        sa = [a['name'] for a in s['ar']]
        sc = 0
        if norm(s['name']) == norm(title): sc += 3
        elif norm(title) in norm(s['name']) or norm(s['name']) in norm(title): sc += 1
        if any(norm(a) == norm(b) for a in arts for b in sa): sc += 3
        if dur and abs(s['dt']/1000 - dur) <= 5: sc += 2
        if sc > bs: best, bs = s, sc
    rec = {'yt_title': title, 'yt_artists': arts, 'videoId': t.get('videoId'), 'dur': dur}
    if best:
        rec.update(ne_id=best['id'], ne_name=best['name'], ne_artists=[a['name'] for a in best['ar']], score=bs,
                   ne_dur=best['dt']//1000, playable=best.get('privilege', {}).get('st', 0) >= 0)
    out.append(rec)
    if i % 50 == 0: print(i, flush=True)
    time.sleep(0.3)
json.dump(out, open(f'{S}/matches.json', 'w'), ensure_ascii=False, indent=1)
print('done', len(out))
