import json, re, sys, zhconv
S = sys.argv[1]
m = json.load(open(f'{S}/matches.json'))
def core(t):
    t = zhconv.convert(t or '', 'zh-cn').lower()
    t = re.sub(r'[\(\[（]\s*(feat|ft|with)\.?[^\)\]）]*[\)\]）]', '', t)
    t = re.sub(r'\s(feat|ft)\.?\s.*$', '', t)
    t = t.replace('more ', '')
    return re.sub(r'[\s\W_]+', '', t)
def ar(a): return {re.sub(r'[\s\W_]+', '', zhconv.convert(x, 'zh-cn').lower()) for x in a}
ok, rest = [], []
for r in m:
    if r.get('score') == 8 or 'ne_id' not in r:
        if 'ne_id' not in r: rest.append(r)
        continue
    tsame = core(r['yt_title']) == core(r['ne_name'])
    asame = bool(ar(r['yt_artists']) & ar(r['ne_artists']))
    dd = abs(r['dur'] - r['ne_dur'])
    if tsame and ((asame and dd <= 3) or dd <= 1): ok.append(r)
    else: rest.append(r)
json.dump(ok, open(f'{S}/ok2.json', 'w'), ensure_ascii=False)
json.dump(rest, open(f'{S}/rest.json', 'w'), ensure_ascii=False)
print('ok2', len(ok), 'rest', len(rest))
for r in ok: print('OK |', r['yt_title'], '-', ', '.join(r['yt_artists']), '=>', r['ne_name'], '-', ', '.join(r['ne_artists']), r['dur'], r['ne_dur'])
