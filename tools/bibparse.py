"""Minimal BibTeX reader for zador.bib (no external dependencies)."""
import re


def _read_value(s, i):
    """Read a field value starting at s[i]; return (value, new_index)."""
    while s[i].isspace():
        i += 1
    if s[i] == '{':
        depth, j = 0, i
        while True:
            if s[j] == '{':
                depth += 1
            elif s[j] == '}':
                depth -= 1
                if depth == 0:
                    return s[i + 1:j], j + 1
            j += 1
    if s[i] == '"':
        j = i + 1
        while s[j] != '"':
            j += 1
        return s[i + 1:j], j + 1
    m = re.match(r'[^,}\s]+', s[i:])
    return m.group(0), i + m.end()


def parse(text):
    # drop comment lines
    text = '\n'.join(l for l in text.splitlines() if not l.lstrip().startswith('%'))
    entries = []
    for m in re.finditer(r'@(\w+)\s*\{\s*([^,\s]+)\s*,', text):
        etype, key = m.group(1).lower(), m.group(2)
        if etype in ('comment', 'string', 'preamble'):
            continue
        i = m.end()
        fields = {}
        while True:
            fm = re.compile(r'\s*,?\s*(\w+)\s*=\s*').match(text, i)
            if not fm:
                break
            val, i = _read_value(text, fm.end())
            fields[fm.group(1).lower()] = re.sub(r'\s+', ' ', val).strip()
        entries.append({'type': etype, 'key': key, **fields})
    return entries
