#!/usr/bin/env python3
"""Build the 實證地圖 site: episodes/*.json + site/frontier.json -> evidence/index.html.

Run from the repo root:  python3 site/build_site.py
Per-episode fields web_chip (short map label) and web_topic (topic) are used when present;
otherwise site/meta.json; otherwise derived from the title.
"""
import glob, json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, 'site')
META = json.load(open(os.path.join(SITE, 'meta.json'), encoding='utf-8'))
TOPICS = ["血壓", "聽力與視力", "保健品", "抗老療法", "生活習慣", "運動與睡眠", "藥物與疫苗", "血糖與體重", "大腦與心情", "其他"]

def slide(sl, kind):
    for s in sl:
        if s['kind'] == kind:
            return s
    return {}

out = []
for f in sorted(glob.glob(os.path.join(ROOT, 'episodes', '*.json'))):
    if f.endswith('.youtube.json'):
        continue
    n = os.path.basename(f)[:-5]
    e = json.load(open(f, encoding='utf-8'))
    sl = e.get('slides', [])
    res = [s for s in sl if s['kind'] == 'result']
    tk = slide(sl, 'takeaway')
    if not res or not res[0].get('answer') or not tk.get('stars'):
        continue  # early episodes without a verdict or stars
    d = e.get('youtube_description', '')
    lines = [l.strip() for l in d.split('\n')]
    m = re.search(r'(答案|判決)：[^。]*。(.*)', lines[0] if lines else '')
    summary = m.group(2).strip() if m else (lines[0] if lines else '')
    todo = re.sub(r'^你可以做：', '', lines[1] if len(lines) > 1 else '')
    todo = re.split(r'(?:判決)?可信度', todo)[0].strip()
    pro = d.split('【給醫療專業人員 For professionals】')[1] if '【給醫療專業人員' in d else ''
    pro = pro.split('本影片為衛教資訊')[0].strip()
    yt = f[:-5] + '.youtube.json'
    url = None
    if os.path.exists(yt):
        try:
            url = json.load(open(yt, encoding='utf-8')).get('url')
        except Exception:
            url = None
    title = e.get('title_zh', n)
    chip = e.get('web_chip') or META['chip'].get(n) or re.sub(r'[，,].*$', '', title).rstrip('？?')[:12]
    topic = e.get('web_topic') or META['topic'].get(n) or '其他'
    if topic not in TOPICS:
        topic = '其他'
    out.append(dict(
        id=n, date=e.get('date', n[:10]),
        kind='court' if e.get('series') == 'court' else ('classic' if e.get('classic') else 'new'),
        topic=topic, title=title, chip=chip,
        verdict=res[0]['answer'].replace('答案：', '').replace('判決：', '').strip(),
        stars=int(tk['stars']), summary=summary, todo=todo,
        who=slide(sl, 'study').get('zh', '').replace('\n', '，'),
        how=slide(sl, 'method').get('zh', '').replace('\n', '，'),
        caveats=[c.strip('•· ').strip() for c in slide(sl, 'caveat').get('zh', '').split('\n') if c.strip()],
        source=tk.get('source', ''), pro=pro, url=url))

# Site-only entries (weekly 文獻速報 and backfilled landmark studies), see site/UPDATE.md.
# An entry is dropped when an episode already covers the same DOI (the video version wins).
ep_text = ' '.join(open(f, encoding='utf-8').read().lower() for f in glob.glob(os.path.join(ROOT, 'episodes', '*.json')) if not f.endswith('.youtube.json'))
REQ = ['id', 'date', 'kind', 'topic', 'chip', 'title', 'verdict', 'stars', 'summary', 'todo', 'who', 'how', 'caveats', 'source']
for f in sorted(glob.glob(os.path.join(SITE, 'entries', '*.json'))):
    x = json.load(open(f, encoding='utf-8'))
    miss = [k for k in REQ if k not in x]
    if miss:
        raise SystemExit(f'{f}: missing {miss}')
    if x['kind'] not in ('brief', 'landmark'):
        raise SystemExit(f'{f}: kind must be brief or landmark')
    doi = (x.get('doi') or '').lower().strip()
    if doi and doi in ep_text:
        print(f'skip {os.path.basename(f)}: covered by an episode ({doi})')
        continue
    if x['topic'] not in TOPICS:
        x['topic'] = '其他'
    x['stars'] = int(x['stars'])
    x.setdefault('pro', '')
    x.setdefault('url', None)
    x.setdefault('link', f'https://doi.org/{doi}' if doi else None)
    out.append(x)

# Sanity checks for the curated front-page groups in meta.json (warnings only, so a video
# run never fails because of them; the weekly update task fixes what they report).
ids = {x['id']: x for x in out}
grouped = set()
for key, ok in (('top', None), ('do', ('有幫助', '好像有幫助')), ('skip', ('沒有幫助',))):
    for g in META.get(key, []):
        for i in g.get('ids', []):
            grouped.add(i)
            if i not in ids:
                print(f'WARN meta.{key} "{g.get("label") or g.get("title")}": id {i} not found')
            elif ok and ids[i]['verdict'] not in ok:
                print(f'WARN meta.{key} "{g.get("label")}": {i} verdict is {ids[i]["verdict"]}')
for x in out:
    if x['id'] not in grouped and (x['verdict'] in ('有幫助', '好像有幫助') or (x['verdict'] == '沒有幫助' and x['stars'] >= 3 and x['topic'] in ('保健品', '藥物與疫苗', '抗老療法'))):
        print(f'NOTE ungrouped front-page item: {x["id"]} ({x["verdict"]} {x["stars"]}★ {x["chip"]}) - add it to meta.json do/skip')

F = json.load(open(os.path.join(SITE, 'frontier.json'), encoding='utf-8'))
data = json.dumps({"updated": max(s['date'] for s in out), "studies": out, "frontier": F, "top": META.get("top", []), "do": META.get("do", []), "skip": META.get("skip", [])}, ensure_ascii=False).replace('</', '<\\/')
html = open(os.path.join(SITE, 'template.html'), encoding='utf-8').read().replace('__DATA__', data)
os.makedirs(os.path.join(ROOT, 'evidence'), exist_ok=True)
open(os.path.join(ROOT, 'evidence', 'index.html'), 'w', encoding='utf-8').write(html)
import shutil
shutil.copyfile(os.path.join(SITE, 'games.html'), os.path.join(ROOT, 'evidence', 'games.html'))
print(f'evidence/index.html: {len(out)} studies ({sum(1 for x in out if x["kind"] in ("brief","landmark"))} site-only), updated {max(s["date"] for s in out)}')
