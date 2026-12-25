#!/usr/bin/env python3
"""Finds a skill by words in data/skills.jsonl. Plain code, standard library only.
  python3 tools/find.py "words of the job" [--subject NAME] [--open] [--most 10]
A word in the name counts three times, in the description once, in the subjects twice. --open keeps only skills whose repository has an
open licence. Prints the facts of each hit: read them before the skill itself."""
import argparse, json, re
from pathlib import Path
TOP = Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('words'); ap.add_argument('--subject', default=''); ap.add_argument('--open', action='store_true'); ap.add_argument('--most', type=int, default=10)
a = ap.parse_args(); words = [w for w in re.findall(r'[a-z0-9]{2,}', a.words.lower())]
hits = []
for line in open(TOP / 'data' / 'skills.jsonl', encoding='utf-8'):
    s = json.loads(line)
    if a.open and not s['words_shown'] or a.subject and a.subject.lower() not in [x.lower() for x in s['subjects']]: continue
    name, text, subj = s['name'].lower().replace('-', ' ').replace('_', ' '), s['description'].lower(), ' '.join(s['subjects']).lower()
    score = sum(3 * (w in name) + (w in text) + 2 * (w in subj) for w in words)
    if score and all(w in name + ' ' + text + ' ' + subj for w in words[:2]): hits.append((score, s['stars'], s))
hits.sort(key=lambda h: (-h[0], -h[1]))
print(f'{len(hits)} skills match; the first {min(a.most, len(hits))}:')
for score, _, s in hits[:a.most]:
    print(f"\n{s['name']}   {s['link']}")
    print(f"  repository {s['repo']} ({s['stars']:,} stars, licence {s['licence'] or 'none stated'}), {s['lines']} lines, {s['files']} files, programs: {'yes' if s['has_scripts'] else 'no'}, in {s['places']} collection(s)")
    if s['look_at']: print('  lines to look at before use:', ', '.join(s['look_at']))
    if s['description']: print('  in its own words:', s['description'][:220])
