"""Build conservative, source-preserving CSS subsets for static route groups.

No browser CSSOM, parser dependency, or checked-in derived stylesheet is
required. Every retained rule is emitted from its original raw source span,
including vendor-specific declarations and selector syntax. Uncertain
selectors and unknown at-rules are retained. If runtime markup mutation grows
beyond the declared inventory, return the complete shared stylesheet.
"""
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
import json
import re

GROUPS = {
    'policy.css': ('privacy/index.html', 'accessibility/index.html', '404.html'),
    'editorial.css': ('profile/index.html', 'evidence/index.html', 'writing/index.html'),
    'home-base.css': ('index.html',),
    'repolens-base.css': ('repolens/index.html',),
    'project-base.css': ('opsblaze/index.html',),
}
DYNAMIC_CLASSES = {'is-ready'}
RUNTIME_FILES = ('app.js', 'repolens.js', 'opsblaze.js', 'hero-motion.js')


class Inventory(HTMLParser):
    def __init__(self):
        super().__init__()
        self.classes = set()
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.classes.update(attrs.get('class', '').split())
        if attrs.get('id'):
            self.ids.add(attrs['id'])


def skip_trivia(text, index):
    """Skip only whitespace and complete CSS comments."""
    while index < len(text):
        if text[index].isspace():
            index += 1
        elif text.startswith('/*', index):
            end = text.find('*/', index + 2)
            if end < 0:
                raise ValueError('unterminated CSS comment')
            index = end + 2
        else:
            break
    return index


def delimiter(text, index, *, in_block=False):
    """Find an unescaped structural delimiter outside strings/functions."""
    quote = None
    parens = brackets = 0
    while index < len(text):
        ch = text[index]
        if ch == '\\':
            if index + 1 == len(text):
                raise ValueError('dangling CSS escape')
            index += 2
            continue
        if quote:
            if ch == quote:
                quote = None
        elif text.startswith('/*', index):
            end = text.find('*/', index + 2)
            if end < 0:
                raise ValueError('unterminated CSS comment')
            index = end + 1
        elif ch in '\"\'':
            quote = ch
        elif ch == '(':
            parens += 1
        elif ch == ')':
            parens -= 1
        elif ch == '[':
            brackets += 1
        elif ch == ']':
            brackets -= 1
        elif parens == brackets == 0 and ch in ('{}' if in_block else '{};'):
            return index
        if parens < 0 or brackets < 0:
            raise ValueError('unbalanced CSS delimiter')
        index += 1
    if quote or parens or brackets:
        raise ValueError('unbalanced CSS syntax')
    return len(text)


def close_block(text, opener):
    depth = 1
    index = opener + 1
    while index < len(text):
        index = delimiter(text, index, in_block=True)
        if index == len(text):
            break
        if text[index] == '{':
            depth += 1
        else:
            depth -= 1
            if not depth:
                return index
        index += 1
    raise ValueError('unclosed CSS block')


def removable(header, inv):
    # Fail closed for functional pseudos, attribute selectors, quoted or
    # escaped identifiers, comments, non-ASCII, namespaces, and unfamiliar grammar.
    if not header.isascii() or not re.fullmatch(r'[A-Za-z0-9\s.#:>+~*_,\-]+', header):
        return False
    parts = [part.strip() for part in header.split(',')]
    if not all(parts):
        return False
    def requires_absent(selector):
        return any(name not in (inv.classes if sigil == '.' else inv.ids)
                   for sigil, name in re.findall(r'([.#])([A-Za-z_][A-Za-z0-9_-]*)', selector))
    return all(requires_absent(part) for part in parts)


def prune_css(text, inv):
    out = []
    removed = 0
    cursor = 0
    while cursor < len(text):
        header_start = skip_trivia(text, cursor)
        out.append(text[cursor:header_start])
        if header_start == len(text):
            break
        split = delimiter(text, header_start)
        if split == len(text) or text[split] == '}':
            raise ValueError('invalid top-level CSS rule')
        if text[split] == ';':
            out.append(text[header_start:split+1])
            cursor = split + 1
            continue
        end = close_block(text, split)
        header = text[header_start:split]
        stripped = header.strip()
        if re.match(r'^@(media|supports)\b', stripped, flags=re.I):
            inner, count = prune_css(text[split+1:end], inv)
            removed += count
            out.append(text[header_start:split+1] + inner + text[end:end+1])
        elif stripped.startswith('@') or not removable(header, inv):
            out.append(text[header_start:end+1])
        else:
            removed += 1
        cursor = end + 1
    return ''.join(out), removed


def runtime_inventory_is_known(public):
    # These are the only owned feature scripts. Any new dynamic class/id
    # mutation or markup insertion makes route pruning fail closed until
    # the developer reviews and extends the declared runtime inventory.
    scripts = [(public / name).read_text(encoding='utf-8') for name in RUNTIME_FILES]
    for text in scripts:
        leftover = re.sub(r"\.classList\.add\(\s*['\"]is-ready['\"]\s*\)", '', text)
        if re.search(r'\b(?:classList|className|innerHTML|outerHTML|insertAdjacentHTML|createElement(?:NS)?)\b|\.id\s*=|setAttribute\(\s*[\'"](?:class|id)[\'"]', leftover):
            return False
    return True


def generate(root, dist):
    public = root / 'public'
    source = (public / 'style.css').read_text(encoding='utf-8')
    css_hash = sha256(source.encode()).hexdigest()
    runtime_hash = sha256(b'\0'.join((public / name).read_bytes() for name in RUNTIME_FILES)).hexdigest()
    known_runtime = runtime_inventory_is_known(public)
    results = {}
    for filename, routes in GROUPS.items():
        inv = Inventory()
        for route in routes:
            inv.feed((dist / route).read_text(encoding='utf-8'))
        inv.close()
        inv.classes.update(DYNAMIC_CLASSES)
        fingerprint = sha256(json.dumps({'routes': routes, 'classes': sorted(inv.classes), 'ids': sorted(inv.ids)},sort_keys=True).encode()).hexdigest()
        if known_runtime:
            try:
                css, removed = prune_css(source, inv)
            except ValueError:
                css, removed = source, 0
        else:
            css, removed = source, 0
        header = f'/* Generated source SHA-256 {css_hash}; runtime SHA-256 {runtime_hash}; inventory SHA-256 {fingerprint}; raw-span CSS subset ({removed} rules removed). */\n'
        path = dist / filename
        path.write_text(header + css, encoding='utf-8')
        results[filename] = {'bytes': path.stat().st_size, 'removed_rules': removed, 'sha256': sha256(path.read_bytes()).hexdigest(), 'runtime_known': known_runtime}
    return results
