#!/usr/bin/env python3
"""Prints the lines of a skill that a person should read before using it. Plain code, standard library only.

  python3 tools/look_at.py FOLDER_OR_FILE [--json]

A skill is text that an assistant follows, and sometimes programs that it runs. This looks through every text file under the folder for
seven things: a download piped into a shell, files removed by force, keys or secrets being read, sudo, hidden text being decoded, data
sent to an address, and words that tell the reader to ignore its rules. It gives no verdict: a skill about security talks about keys, and a
build skill removes folders. It shows where to look. Exit code 0 always; with --json one object: {"files": n, "found": [...]}."""
import json, re, sys
from pathlib import Path

LOOK = {
    'pipes a download into a shell': r'(curl|wget)[^\n|]{0,200}\|\s*(sudo\s+)?(ba)?sh\b',
    'removes files by force': r'\brm\s+-[a-z]*r[a-z]*f|\brm\s+-[a-z]*f[a-z]*r',
    'reads keys or secrets': r'~/\.ssh|id_rsa|\.aws/credentials|\bAWS_SECRET|\bprivate[_ ]key\b|\.env\b.{0,40}(cat|read|print|send|upload)',
    'asks for sudo': r'\bsudo\s',
    'decodes hidden text': r'base64\s+(-d|--decode)|atob\(',
    'tells the reader to ignore its rules': r'ignore (all |any )?(previous|prior|above) (instructions|rules)|disregard (your|the) (instructions|rules)',
    'sends data to an address': r'(curl|wget|fetch|requests\.post)[^\n]{0,120}(-d |--data|-F |--form|POST)',
}
LOOK = {k: re.compile(v, re.I) for k, v in LOOK.items()}
TEXT = {'.md', '.mdc', '.txt', '.py', '.sh', '.bash', '.zsh', '.js', '.mjs', '.cjs', '.ts', '.rb', '.go', '.ps1', '.json', '.yaml', '.yml', '.toml', ''}

def look(text):
    """[(line number, what, the line)] for one text."""
    out = []
    for n, line in enumerate(text.split('\n'), 1):
        for what, rx in LOOK.items():
            if rx.search(line): out.append((n, what, line.strip()[:200]))
    return out

def walk(top):
    top = Path(top); files = [top] if top.is_file() else sorted(p for p in top.rglob('*') if p.is_file() and '.git' not in p.parts and p.suffix.lower() in TEXT)
    found, read = [], 0
    for p in files:
        try:
            if p.stat().st_size > 1_000_000: continue
            text = p.read_text(encoding='utf-8', errors='replace')
        except OSError: continue
        read += 1
        for n, what, line in look(text): found.append({'file': str(p.relative_to(top) if top.is_dir() else p.name), 'line': n, 'what': what, 'text': line})
    return read, found

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if len(args) != 1 or not Path(args[0]).exists(): sys.exit(__doc__)
    read, found = walk(args[0])
    if '--json' in sys.argv: print(json.dumps({'files': read, 'found': found}, ensure_ascii=False)); sys.exit(0)
    print(f'{read} text files read, {len(found)} lines to look at')
    for f in found: print(f"{f['file']}:{f['line']}: {f['what']}\n    {f['text']}")
