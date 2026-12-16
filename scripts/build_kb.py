import json, re, glob, os
import pymupdf as fitz
R = '/tmp/claude-tool-results/ecd368a5-becf-5d3c-ae3a-ffdea9ac73c3/'
HEB = re.compile(r'[֐-׿]')

def unrev(line):
    # Google's PDF text gives Hebrew lines reversed; flip the line and re-flip Latin/number runs
    if not HEB.search(line): return line
    s = line[::-1]
    s = re.sub(r'[A-Za-z0-9][A-Za-z0-9 .,:/+\-_%()]*[A-Za-z0-9]|[A-Za-z0-9]', lambda m: m.group(0)[::-1], s)
    return s.translate(str.maketrans('()[]', ')(]['))

def drive_text(path):
    raw = open(path).read()
    try:
        j = json.loads(raw)
        if isinstance(j, list): j = json.loads(j[0]['text'])
        return j.get('title', ''), j['fileContent']
    except Exception:
        j = json.loads(raw)
        return j.get('title', ''), j['fileContent']

docs = []
# large guides read as text through Drive
for p, title in [
    ('mcp-Google_Drive-read_file_content-1797453274316-dmkhjx-47ef67cd.txt', 'MyHOME Technical Guide'),
    ('toolu_01JsjYYjp2dTP8ThY8vVo7Z1-70d8ea5d.json', 'MyHOME Technical Guide 2'),
    ('toolu_01RkRPeWHUSHuSUcCzxFNDe5-8ca50220.json', 'GB Living NOW catalogue 3 MODULES 2025'),
    ('toolu_01QQybt5YpQZAfgQupJinhSw-1ca01cfa.json', 'BTicino Light Now - Catalogue 2024'),
    ('mcp-Google_Drive-read_file_content-1797453279721-3fkczg-eaf3b41b.txt', 'Living Light 2 module catalogue'),
    ('mcp-Google_Drive-read_file_content-1797453280355-lfky2r-df62cae0.txt', 'Living Now catalogue 3 modules'),
]:
    try:
        _, txt = drive_text(R + p)
        docs.append((title, txt))
    except Exception as e:
        print('skip', title, e)
# small/medium PDFs downloaded: extract with PyMuPDF (Hebrew comes out in logical order)
names = {
    '2f5003a9': 'Light Air catalogue', '48a091c6': 'מסכים אינספניה לבית חכם', 'fde2002b': 'אינספניה אינטרקום',
    '78da6f16': 'מפרט מערכת בית חכם קווי', 'd403b84f': 'KFH100_74 datasheet', '8945466d': 'KFH245U_74 datasheet',
    '7d8d2788': 'KFH100_72 datasheet', '4b611f-500b5e55': 'KFH246U_72 datasheet', 'b7fbf69e': 'Classia brochure',
    '876f5fd7': 'קטלוג בית חכם מלא', '2d5996df': 'Linea 5000 catalogue', 'bdc7413f': 'Linea 5000 press release',
    'c95f3c96': 'Living Now Premium', 'f70d2568': 'Datasheet מסכי אינספניה INS8SQ', '7d6f70e8': 'Domintell catalogue',
    'e286ac02': 'Quick installation guide מסכי אינספניה 8SQ-10SQ',
}
for f in glob.glob(R + 'mcp-Google_Drive-blob-17974532*.pdf'):
    key = next((k for k in names if f.endswith(k + '.pdf') or k in f), None)
    if not key: continue
    d = fitz.open(f)
    docs.append((names[key], '\n'.join(p.get_text() for p in d)))
# the V2 smart-home catalogue (Hebrew, reversed by Drive)
v2 = '/home/claude/kb/v2.txt'
if os.path.exists(v2):
    docs.append(('קטלוג בית חכם מורחב 2026', '\n'.join(unrev(l) for l in open(v2).read().split('\n'))))
# Kashtan price-list notes (installation remarks under tables)
for f, t in [('ln_acc', 'מחירון Living Now'), ('ln_smart', 'מחירון Living Now חכם'), ('lnow_acc', 'מחירון Light Now'),
             ('lnow_smart', 'מחירון Light Now חכם'), ('ll_acc', 'מחירון Living Light'), ('ll_smart', 'מחירון Living Light חכם'),
             ('cl_acc', 'מחירון Classia'), ('cl_smart', 'מחירון Classia חכם')]:
    d = fitz.open(f'/home/claude/pdfs/{f}.pdf')
    docs.append((t, '\n'.join(p.get_text() for p in d)))

chunks = []
for title, txt in docs:
    txt = re.sub(r'\.{4,}', ' ', txt)
    txt = re.sub(r'[ \t]+', ' ', txt)
    paras = [p.strip() for p in re.split(r'\n\s*\n|\n', txt) if len(p.strip()) > 2]
    buf = ''
    for p in paras:
        if len(buf) + len(p) > 900 and buf:
            chunks.append({'t': title, 'x': buf.strip()}); buf = ''
        buf += p + '\n'
    if buf.strip(): chunks.append({'t': title, 'x': buf.strip()})
# drop near-empty / numeric chunks
chunks = [c for c in chunks if len(re.findall(r'[A-Za-z֐-׿]{3,}', c['x'])) >= 8]
json.dump(chunks, open('/home/claude/app/kb.json', 'w'), ensure_ascii=False, separators=(',', ':'))
from collections import Counter
print(len(chunks), os.path.getsize('/home/claude/app/kb.json'))
print(Counter(c['t'] for c in chunks))
