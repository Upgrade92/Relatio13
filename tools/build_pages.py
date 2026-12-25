"""Export only the allowlisted public site, plus the 19 trial files and four PDFs."""
from __future__ import annotations

import argparse
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
import zipfile


ROOT = Path(__file__).resolve().parents[1]
DOCS = ['ARECIBO_XIII_BOOK_V3.pdf', 'ARECIBO_XIII_Audit_REV01.pdf',
        'ARECIBO_XIII_Audit_REV02.pdf', 'ARECIBO_XIII_Audit_FINAL_REV03.pdf']
TRIALS = [f'trial_{n:02}.txt' for n in range(1, 20)]


def require(condition, message):
    if not condition:
        raise ValueError(message)


class Site(HTMLParser):
    def __init__(self):
        super().__init__()
        self.documents = set()
        self.ids = set()
        self.anchors = set()

    def handle_starttag(self, tag, attrs):
        info = dict(attrs)
        if 'id' in info:
            require(info['id'] not in self.ids, f"Duplicate ID {info['id']}")
            self.ids.add(info['id'])
        if 'data-doc' in info:
            self.documents.add(info['data-doc'])
        href = info.get('href', '')
        if href.startswith('#'):
            self.anchors.add(href[1:])
        if tag in ('script', 'img', 'iframe', 'link'):
            require('src' not in info and not href.startswith('http'), 'Unexpected external asset')


def verify_site():
    html = (ROOT / 'website/index.html').read_text(encoding='utf-8')
    page = Site()
    page.feed(html)
    require(page.documents == set(DOCS), 'Check PDF links')
    require(page.anchors <= page.ids, f'Broken links: {page.anchors - page.ids}')
    for line in (ROOT / 'docs/SHA256SUMS').read_text(encoding='utf-8').splitlines():
        sha, file = line.split('  ', 1)
        require(hashlib.sha256((ROOT/'docs'/file).read_bytes()).hexdigest() == sha, file)
    for file in ('signal.bits', 'signal.bin'):
        digest = hashlib.sha256((ROOT / 'src/run' / file).read_bytes()).hexdigest()
        require(digest in html, f'Stale digest for {file}')
    bits = (ROOT / 'src/run/signal.bits').read_text(encoding='ascii')
    actual = []
    pos = 1
    for block in bits[:33256].split('0000'):
        actual.append((pos, pos + len(block)-1))
        pos += len(block)+4
    ranges = [(int(a), int(b)) for a,b in re.findall(
        r"\['[IVX]+','[A-Za-z]+',([0-9]+),([0-9]+),", html)]
    require(len(ranges) == 13 and actual == ranges, f'Wrong module ranges: {actual} vs {ranges}')
    for lang in ('en', 'de'):
        prompt = (ROOT / 'trials' / f'prompt.{lang}.md').read_text(encoding='utf-8').strip()
        require(json.dumps(prompt, ensure_ascii=False) in html, f'Stale prompt {lang}')
    with zipfile.ZipFile(ROOT / 'trials/Proben.zip') as archive:
        for i, file in enumerate(TRIALS, 1):
            b = (ROOT / 'trials' / file).read_bytes()
            require(len(b) == 100296 and b.count(b'1') == 55890 and set(b) == {48, 49}
                    and b == archive.read(f'{i:02}.bits'), file)
    print('PASS  All module ranges, prompts, hashes, local links, PDFs and 19 trial files.')


def build(dest: Path):
    # Refuse a non-empty output directory: stale files might disclose solutions.
    dest.mkdir(parents=True, exist_ok=True)
    require(not any(dest.iterdir()), 'Choose a new or empty destination')
    (dest / '.nojekyll').write_bytes(b'')
    shutil.copyfile(ROOT / 'website/index.html', dest / 'index.html')
    for folder, files in [('docs', DOCS), ('trials', TRIALS)]:
        (dest / folder).mkdir()
        for name in files:
            shutil.copyfile(ROOT / folder / name, dest / folder / name)
    print(f'Pages export: {dest}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Validate without exporting')
    parser.add_argument('--output', type=Path, default=ROOT / '_site')
    args = parser.parse_args()
    verify_site()
    if not args.check:
        build(args.output)
