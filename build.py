"""Rebuild index.html from every file in data/ (.csv .xlsx .md .txt .pdf).
Put each word source in its own sub-folder of data/ (it becomes a practice set in the app).
Usage:  python build.py        (needs: pip install openpyxl pdfplumber  -- only for xlsx / pdf)
Accepted layouts
  csv/xlsx : Serial,Hindi,English
  md/txt   : one entry per line:  Hindi - English | Hindi: English | Hindi, English | | Hindi | English | (tables)
             a line with only Hindi is fine (the English meaning is then optional)
  pdf      : tables are read row by row, otherwise text line by line, then treated like md."""
import csv, glob, json, os, re, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__))
DEV = re.compile(r'[\u0900-\u097F]')
SEP = ' \t-\u2013\u2014:|=,;\u2022\u00b7.'
norm = lambda s: unicodedata.normalize('NFC', re.sub(r'\s+', ' ', s)).strip()

def parse_cols(tokens):                                   # Serial,Hindi,English rows
    t = [x.strip() for x in tokens]
    if not t or not t[0].isdigit(): return None
    rest, i = t[1:], 0
    while i < len(rest) and DEV.search(rest[i]): i += 1
    h, e = norm(', '.join(rest[:i])), norm(', '.join(rest[i:]))
    return (h, e) if h and e else None

def parse_line(l):                                        # free text / markdown / pdf lines
    l = re.sub(r'^\s*(?:[#>*+\u2022-]+\s+|\d+(?:[.)]\s+|\s*[,\t]\s*))', '', l)
    l = l.replace('**', '').replace('`', '').replace('__', '').replace('|', '\t')
    if not DEV.search(l): return None
    m = re.search(r'[A-Za-z]', l)
    h, e = (l[:m.start()], l[m.start():]) if m else (l, '')
    h, e = norm(h.strip(SEP + '([{')), norm(e.strip(SEP + ')]}'))
    if not h or not DEV.search(h) or len(h.split()) > 14: return None
    return h, e

def pdf_lines(f):
    try: import pdfplumber
    except ImportError:
        print('  ! pdfplumber missing: pip install pdfplumber'); return
    with pdfplumber.open(f) as pdf:
        for page in pdf.pages:
            tables = page.extract_tables()
            for tb in tables:
                for row in tb: yield '\t'.join((c or '').replace('\n', ' ') for c in row)
            if not tables:
                yield from (page.extract_text() or '').splitlines()

def read(f):
    ext = f.lower().rsplit('.', 1)[-1]
    if ext == 'csv':
        for r in csv.reader(open(f, encoding='utf-8-sig')):
            p = parse_cols(r)
            if p: yield p
    elif ext == 'xlsx':
        from openpyxl import load_workbook
        for ws in load_workbook(f, read_only=True).worksheets:
            for r in ws.iter_rows(values_only=True):
                cells = [str(c) for c in r if c is not None]
                if len(cells) == 1: cells = next(csv.reader(cells))     # whole row in one cell
                p = parse_cols(cells)
                if p: yield p
    elif ext in ('md', 'txt', 'pdf'):
        lines = pdf_lines(f) if ext == 'pdf' else open(f, encoding='utf-8-sig').read().splitlines()
        for l in lines:
            p = parse_line(l)
            if p: yield p

seen = {}
tags = {}
root = os.path.join(HERE, 'data')
for f in sorted(glob.glob(os.path.join(root, '**', '*'), recursive=True)):
    if not os.path.isfile(f): continue
    rel = os.path.relpath(f, root).split(os.sep)
    tag = rel[0] if len(rel) > 1 else 'general'
    got = list(read(f))
    print(f'{os.path.relpath(f, root)}: {len(got)} entries' + ('   <-- none found (scanned PDF or old Hindi font? see README)' if not got else ''))
    for h, e in got:
        alts = seen.setdefault(h, [])
        if tag not in tags.setdefault(h, []): tags[h].append(tag)
        if e and e.lower() not in [a.lower() for a in alts]: alts.append(e)
data = [[h, ' / '.join(a), tags[h]] for h, a in seen.items()]
tpl = open(os.path.join(HERE, 'template.html'), encoding='utf-8').read()
open(os.path.join(HERE, 'index.html'), 'w', encoding='utf-8').write(
    tpl.replace('__DATA__', json.dumps(data, ensure_ascii=False, separators=(',', ':'))))
print(f'Built index.html with {len(data)} unique entries ({sum(1 for d in data if not d[1])} without English).')
