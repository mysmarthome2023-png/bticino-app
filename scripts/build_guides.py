import pymupdf as fitz, json, os, re, hashlib
OUT = '/home/claude/app'
os.makedirs(f'{OUT}/g', exist_ok=True)
GUIDES = [
    ('full', '/home/claude/guides/full_guide.pdf', 'Home + Control – מדריך מלא ללקוחות'),
    ('project', '/home/claude/guides/project_guide.pdf', 'מדריך האפליקציות Home + Control ו־Home + Project'),
    ('summary', '/home/claude/guides/summary.pdf', 'Home + Control – סיכום'),
]
guides = []; chunks = []; images = {}
for gid, path, title in GUIDES:
    d = fitz.open(path); pages = []
    for pi, p in enumerate(d):
        # full page render for the guide viewer
        pix = p.get_pixmap(dpi=110)
        pf = f'g/{gid}_{pi+1}.jpg'; pix.save(f'{OUT}/{pf}', jpg_quality=72)
        pages.append(pf)
        words = p.get_text('words')
        ids = []
        for info in p.get_image_info(xrefs=True):
            r = fitz.Rect(info['bbox']) & p.rect
            if r.width < 60 or r.height < 40: continue
            # caption: words right under the picture, within its width
            cap = [w for w in words if r.y1 - 2 <= w[1] <= r.y1 + 26 and w[0] >= r.x0 - 30 and w[2] <= r.x1 + 30]
            if cap:
                y0 = min(w[1] for w in cap); cap = [w for w in cap if abs(w[1] - y0) < 5]
            capt = ' '.join(w[4] for w in sorted(cap, key=lambda w: (round(w[1]), -w[0])))
            iid = hashlib.md5(f'{gid}{pi}{r}'.encode()).hexdigest()[:8]
            z = min(2.5, 700 / max(r.width, 1))
            p.get_pixmap(matrix=fitz.Matrix(z, z), clip=r).save(f'{OUT}/g/{iid}.jpg', jpg_quality=80)
            images[iid] = {'src': f'g/{iid}.jpg', 'cap': capt, 'g': gid, 'p': pi + 1}
            ids.append(iid)
        txt = re.sub(r'[ \t]+', ' ', p.get_text()).strip()
        if len(txt) > 30 or ids:
            chunks.append({'t': f'{title} · עמ׳ {pi+1}', 'x': txt[:2500], 'im': ids})
    guides.append({'id': gid, 'title': title, 'pages': pages})
json.dump({'guides': guides, 'images': images}, open(f'{OUT}/guides.json', 'w'), ensure_ascii=False, separators=(',', ':'))
# merge into the knowledge base (replace earlier guide chunks)
kb = json.load(open(f'{OUT}/kb.json'))
titles = {g[2] for g in GUIDES}
kb = [c for c in kb if not any(c['t'].startswith(t) for t in titles)]
kb = chunks + kb
json.dump(kb, open(f'{OUT}/kb.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(guides), sum(len(g['pages']) for g in guides), 'pages', len(images), 'images', len(chunks), 'chunks', len(kb), 'kb')
for k, v in list(images.items())[:12]: print(k, v['g'], v['p'], v['cap'][:60])
