#!/usr/bin/env python3
"""Build the Publications page (content/publications.md) from Tony's CV bibliography.

    python3 tools/build_publications.py              # rebuild the page
    python3 tools/build_publications.py --sync-pdfs  # also (re)copy the PDFs into static/pubs/

Sources
  * The bibliography: the CV's zador.bib (DEFAULT_BIB below). Each run copies it to
    tools/zador.bib so the repo keeps the snapshot the page was built from; if the CV path
    is not there (another machine), the snapshot is used. --bib PATH overrides both.
  * tools/pdf_sources.tsv: which PDF on disk goes with which .bib key, and which version
    it is (preprint, manuscript, publisher-OA, publisher, ...). Entries not listed get no
    PDF link. --sync-pdfs copies each listed PDF to static/pubs/<key>.pdf, compressing
    any over COMPRESS_MB with ghostscript (/ebook) when that makes it smaller. A source
    that is a URL (a preprint downloaded from bioRxiv) has no copy on disk: the file in
    static/pubs/ is kept as is and is only downloaded again if it is missing.

Layout follows zador_cv.tex: the "refereed" keyword is the first section, "review" the
second ("Reviews, Chapters & Commentary"); inside each, years newest first, and within a
year by first author then title (biblatex's ydnt order).
"""
import argparse
import html
import os
import re
import shutil
import subprocess
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import bibparse  # noqa: E402

DOCS = '/Users/zador/Library/CloudStorage/Dropbox/Docs'
DEFAULT_BIB = os.path.join(DOCS, 'lab stuff/my cv/cv-biblatex/zador.bib')
SNAPSHOT = os.path.join(HERE, 'zador.bib')
SOURCES = os.path.join(HERE, 'pdf_sources.tsv')
PUBS_DIR = os.path.join(REPO, 'static', 'pubs')
PAGE = os.path.join(REPO, 'content', 'publications.md')
COMPRESS_MB = 8
MAX_MB = 95  # GitHub refuses files over 100 MB

SECTIONS = [('refereed', 'Research Papers'), ('review', 'Reviews, Chapters &amp; Commentary')]

ACCENTS = {"'": '\u0301', '`': '\u0300', '"': '\u0308', '^': '\u0302', '~': '\u0303', 'c': '\u0327'}


def delatex(s):
    import unicodedata
    s = re.sub(r"\\([`'\"^~c])\s*\{?\\?([A-Za-z])\}?",
               lambda m: unicodedata.normalize('NFC', m.group(2) + ACCENTS[m.group(1)]), s)
    s = s.replace('--', '\u2013').replace('``', '\u201c').replace("''", '\u201d')
    s = re.sub(r"`([^`']*)'", '\u2018\\1\u2019', s)
    s = s.replace('\\&', '&').replace('~', ' ')
    return re.sub(r'[{}]', '', s).strip()


def fmt_person(name):
    """'Zador, A. M.' -> ('Zador AM', is_tony)."""
    name = name.strip()
    if name == 'others':
        return None, False
    if ',' in name:
        last, first = [p.strip() for p in name.split(',', 1)]
        suffix = ''
        if ',' in first:
            first, suffix = first.split(',', 1)
        initials = ''.join(w[0] for w in re.split(r'[\s.]+', delatex(first)) if w)
        # hyphenated first names: J.-M. -> J-M
        if '-' in first:
            initials = '-'.join(''.join(w[0] for w in re.split(r'[\s.]+', part) if w)
                                for part in delatex(first).split('-'))
        out = f'{delatex(last)} {initials}'.strip()
        if suffix.strip():
            out += ' ' + suffix.strip()
    else:
        out = delatex(name)
        last = out
    is_tony = delatex(last) == 'Zador' and (',' not in name or name.split(',', 1)[1].strip().startswith('A'))
    return out, is_tony


def shorten(parts):
    """Same rule as the CV template (Tony, 6 Dec 2026: for more than 7 authors, stop at
    his name). zador.bib keeps every author; only the printed list is shortened.
    Zador 8th or later: first three, ..., Zador (+ et al.). Otherwise: through Zador, et al."""
    if len(parts) <= 7:
        return parts
    z = next((i for i, p in enumerate(parts) if p.strip() == 'Zador, A. M.'), None)
    if z is None:
        return parts
    tail = ['others'] if z < len(parts) - 1 else []
    if z >= 7:
        return parts[:3] + ['…', parts[z]] + tail
    return parts[:z + 1] + tail


def fmt_authors(field):
    parts = shorten([p for p in re.split(r'\s+and\s+', field)])
    out = []
    for i, p in enumerate(parts):
        txt, tony = fmt_person(p)
        if txt is None:
            out.append('et al.' if i == len(parts) - 1 else '\u2026')
            continue
        txt = html.escape(txt)
        out.append(txt)  # Tony, 28 Nov 2026: journal in bold, not his name
    s = ', '.join(out)
    return s.replace(', et al.', ' et al.')


def fmt_editors(field):
    names = [delatex(n) for n in re.split(r'\s+and\s+', field)]
    return html.escape(', '.join(names)) + (' (eds.)' if len(names) > 1 else ' (ed.)')


def sentence(s):
    s = s.rstrip()
    return s if s[-1:] in '.?!' else s + '.'


def entry_html(x, pdf):
    authors = fmt_authors(x['author'])
    title = html.escape(sentence(delatex(x['title'])))
    year = x.get('year', '')
    note = x.get('note', '')
    links = []
    venue = ''
    t = x['type']
    if t in ('article', 'inproceedings'):
        j = delatex(x.get('journal') or x.get('booktitle', ''))
        venue = f'<strong><em>{html.escape(j)}</em></strong>'
        vol, num, pages = x.get('volume'), x.get('number'), x.get('pages')
        if vol:
            venue += f' {html.escape(vol)}'
            if num:
                venue += f'({html.escape(num)})'
        if pages:
            venue += (':' if vol else ', ') + html.escape(delatex(pages))
        if j.lower() in ('arxiv', 'biorxiv') and note:
            venue += ' ' + html.escape(note)
            if j.lower() == 'arxiv':
                links.append(('arXiv', f'https://arxiv.org/abs/{note}'))
            note = ''
    elif t == 'incollection':
        bits = []
        if x.get('editor'):
            bits.append(fmt_editors(x['editor']))
        bt = f'<strong><em>{html.escape(delatex(x["booktitle"]))}</em></strong>'
        if x.get('edition'):
            bt += f', {html.escape(x["edition"])} edition'
        bits.append(bt)
        venue = 'In ' + ', '.join(bits)
        if x.get('pages'):
            venue += ', pp. ' + html.escape(delatex(x['pages']))
        pub = ', '.join(html.escape(x[k]) for k in ('publisher', 'address') if x.get(k))
        if pub:
            venue += '. ' + pub
    elif t == 'unpublished':
        m = re.match(r'(arXiv|bioRxiv):\s*(\S+)', note)
        if m:
            venue = f'<strong><em>{m.group(1)}</em></strong> {html.escape(m.group(2))}'
            if m.group(1) == 'arXiv':
                links.append(('arXiv', f'https://arxiv.org/abs/{m.group(2)}'))
            elif re.fullmatch(r'\d{6}', m.group(2)):
                links.append(('bioRxiv', f'https://doi.org/10.1101/{m.group(2)}'))
            note = ''
        else:
            venue = 'Unpublished'
    if note:
        venue += f' ({html.escape(note)})'
    if x.get('doi'):
        links.insert(0, ('DOI', f'https://doi.org/{x["doi"]}'))
    if pdf:
        links.insert(0, ('PDF', f'/pubs/{pdf}'))
    # Tony, 28 Nov 2026: DOI, arXiv and other external links open in a new tab; the PDF
    # links stay as they are
    link_html = ''.join(
        f' <a class="pub-link{" pub-pdf" if lab == "PDF" else ""}" href="{html.escape(u)}"'
        + ('' if lab == 'PDF' else ' target="_blank" rel="noopener"') + f'>{lab}</a>'
        for lab, u in links)
    return (f'<li class="pub" id="{html.escape(x["key"])}">{authors} ({html.escape(year)}). '
            f'{title} {venue}.{link_html}</li>')


def read_sources():
    src = {}
    if not os.path.exists(SOURCES):
        return src
    for line in open(SOURCES):
        if line.startswith('#') or not line.strip():
            continue
        key, path, version = (line.rstrip('\n').split('\t') + ['', ''])[:3]
        src[key] = (path, version)
    return src


def sync_pdfs(sources):
    os.makedirs(PUBS_DIR, exist_ok=True)
    report = []
    for key, (path, version) in sources.items():
        dest = os.path.join(PUBS_DIR, f'{key}.pdf')
        if path.startswith('http'):
            # downloaded preprint: the hosted copy is the only copy; fetch only if absent
            if not os.path.exists(dest):
                subprocess.run(['curl', '-sL', '--max-time', '120', '-A', 'Mozilla/5.0',
                                '-o', dest + '.dl', path], check=False)
                ok = os.path.exists(dest + '.dl') and open(dest + '.dl', 'rb').read(4) == b'%PDF'
                if ok:
                    os.replace(dest + '.dl', dest)
                else:
                    report.append(f'DOWNLOAD FAILED {key}: {path}')
                    if os.path.exists(dest + '.dl'):
                        os.remove(dest + '.dl')
            continue
        srcpath = path if os.path.isabs(path) else os.path.join(DOCS, path)
        if not os.path.exists(srcpath):
            report.append(f'MISSING SOURCE {key}: {srcpath}')
            continue
        size = os.path.getsize(srcpath) / 1e6
        shutil.copyfile(srcpath, dest)
        if size > COMPRESS_MB and shutil.which('gs'):
            tmp = dest + '.gs.pdf'
            subprocess.run(['gs', '-q', '-dNOPAUSE', '-dBATCH', '-dSAFER', '-sDEVICE=pdfwrite',
                            '-dCompatibilityLevel=1.5', '-dPDFSETTINGS=/ebook',
                            f'-sOutputFile={tmp}', srcpath], check=False)
            if os.path.exists(tmp) and 0 < os.path.getsize(tmp) < os.path.getsize(dest):
                os.replace(tmp, dest)
            elif os.path.exists(tmp):
                os.remove(tmp)
        new = os.path.getsize(dest) / 1e6
        if new > MAX_MB:
            os.remove(dest)
            report.append(f'SKIPPED {key}: {new:.0f} MB even after compression')
            continue
        if new < size * 0.95:
            report.append(f'compressed {key}: {size:.1f} -> {new:.1f} MB')
    # drop PDFs no longer listed
    for f in os.listdir(PUBS_DIR):
        if f.endswith('.pdf') and f[:-4] not in sources:
            os.remove(os.path.join(PUBS_DIR, f))
            report.append(f'removed unlisted {f}')
    return report


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--bib')
    ap.add_argument('--sync-pdfs', action='store_true')
    a = ap.parse_args()

    bib = a.bib or (DEFAULT_BIB if os.path.exists(DEFAULT_BIB) else SNAPSHOT)
    if os.path.abspath(bib) != SNAPSHOT:
        shutil.copyfile(bib, SNAPSHOT)
    entries = bibparse.parse(open(bib, encoding='utf-8').read())

    sources = read_sources()
    if a.sync_pdfs:
        for line in sync_pdfs(sources):
            print(line)

    # Tony, 28 Nov 2026: one merged list by year (no separate "Reviews, Chapters &
    # Commentary" section); Transmitter pieces are left out here because they live
    # under "Published elsewhere".
    groups = defaultdict(list)
    unsorted = []
    for x in entries:
        kw = x.get('keywords', '')
        if not any(k in kw for k, _ in SECTIONS):
            unsorted.append(x['key'])  # same as the CV: no keyword, not printed
            continue
        venue = ' '.join(x.get(f, '') for f in ('journal', 'journaltitle', 'booktitle', 'publisher', 'howpublished', 'url'))
        if 'transmitter' in venue.lower():
            continue
        groups[x.get('year', '')].append(x)

    def sortkey(x):
        return (delatex(x['author'].split(' and ')[0]).lower(), delatex(x['title']).lower())

    n_total = n_pdf = 0
    body = []
    for year in sorted(groups, reverse=True):
        body.append(f'<h3 class="pub-year">{html.escape(year)}</h3>\n<ul class="pubs">')
        for x in sorted(groups[year], key=sortkey):
            pdf = f'{x["key"]}.pdf' if os.path.exists(os.path.join(PUBS_DIR, f'{x["key"]}.pdf')) else None
            n_total += 1
            n_pdf += bool(pdf)
            body.append(entry_html(x, pdf))
        body.append('</ul>')

    front = ('---\ntitle: "Publications"\nurl: "/publications/"\nShowReadingTime: false\n'
             'ShowToc: false\nShowPostNavLinks: false\nhideMeta: true\ncomments: false\n---\n\n'
             '<!-- Generated by tools/build_publications.py from the CV bibliography. '
             'Do not edit by hand; edit zador.bib and rerun. -->\n\n')
    with open(PAGE, 'w', encoding='utf-8') as f:
        f.write(front + '\n'.join(body) + '\n')
    print(f'{PAGE}: {n_total} entries, {n_pdf} with PDFs')
    if unsorted:
        print('Not printed (no refereed/review keyword, as in the CV):', ', '.join(unsorted))


if __name__ == '__main__':
    main()
