import collections, json, re, unittest
from pathlib import Path
TOP = Path(__file__).resolve().parent.parent; D = TOP / 'data'
OPEN = {'MIT', 'Apache-2.0', 'BSD-2-Clause', 'BSD-3-Clause', 'ISC', 'CC0-1.0', 'CC-BY-4.0', 'Unlicense', '0BSD', 'MIT-0'}
load = lambda name: [json.loads(l) for l in open(D / name, encoding='utf-8') if l.strip()]
skills, frameworks, about = load('skills.jsonl'), load('frameworks.jsonl'), json.loads((D / 'about.json').read_text(encoding='utf-8'))
front = (TOP / 'README.md').read_text(encoding='utf-8')
def number(label): return int(re.search(r'^\| ' + re.escape(label) + r' \| ([\d,]+) \|$', front, re.M)[1].replace(',', ''))
def part(title): return front.split('\n## ' + title + '\n', 1)[1].split('\n## ', 1)[0]

class Data(unittest.TestCase):
    def test_the_numbers_on_the_front_page_equal_the_data(self):
        self.assertEqual(number('Different skills'), len(skills))
        self.assertEqual(number('Repositories they stand in'), len({s['repo'] for s in skills}))
        self.assertEqual(number('Skills that bring programs'), sum(bool(s['has_scripts']) for s in skills))
        self.assertEqual(number('Skills with a description shown (open licence)'), sum(bool(s['words_shown']) for s in skills))
        self.assertEqual(number('Skills with lines to look at before use'), sum(bool(s['look_at']) for s in skills))
        self.assertEqual(number('Frameworks and tools'), len(frameworks))
    def test_the_table_of_repositories_adds_up(self):
        rows = re.findall(r'^\| \[([\w.-]+/[\w.-]+)\]\([^)]*\) \| ([\d,]+) \|', part('Repositories'), re.M)
        self.assertEqual({r: int(k.replace(',', '')) for r, k in rows}, dict(collections.Counter(s['repo'] for s in skills)))
    def test_every_skill_is_on_a_page_of_the_list(self):
        rows = sum(len(re.findall(r'^\| \[.*?\]\(https://github\.com/', p.read_text(encoding='utf-8'), re.M)) for p in (TOP / 'all_skills').glob('page-*.md'))
        self.assertEqual(rows, len(skills))
    def test_every_skill_is_of_this_subject_and_stands_once(self):
        self.assertTrue(skills); self.assertEqual(len({s['print'] for s in skills}), len(skills))
        for s in skills:
            self.assertEqual(s['subjects'][0], about['subject'], s['link']); self.assertTrue(s['link'].startswith('https://github.com/' + s['repo'] + '/tree/'), s['link'])
    def test_words_of_others_stand_only_under_an_open_licence(self):
        for s in skills + frameworks:
            if s['description']:
                self.assertIn(s['licence'], OPEN, s['repo']); self.assertFalse(re.search(r'[<>`]', s['description']), s['link'])
                self.assertFalse(re.search(r'ignore (all |any )?(previous|prior|above) (instructions|rules)', s['description'], re.I), s['link'])
                self.assertFalse(re.search(r'https?://(?!github\.com/)|\bwww\.\w', s['description'], re.I), s['link'])
    def test_the_frameworks(self):
        self.assertGreaterEqual(len(frameworks), 15); self.assertEqual(len({f['repo'].lower() for f in frameworks}), len(frameworks))
        for f in frameworks:
            self.assertGreaterEqual(f['stars'], 1000, f['repo']); self.assertRegex(f['pushed'], r'^\d{4}-\d\d-\d\d$'); self.assertIn('| [' + f['repo'] + '](', part('Frameworks and tools'))
            self.assertFalse(re.search(r'https?://(?!github\.com/)|\bwww\.\w', f['description'], re.I), f['repo'])
    def test_no_path_of_one_machine(self):
        mine = re.compile('/home/' + 'username|/run/' + 'media/')
        for p in TOP.rglob('*'):
            if p.is_file() and p.suffix in ('.py', '.md', '.json', '.jsonl', '.txt') and not {'.git', 'tests'} & set(p.relative_to(TOP).parts):
                self.assertIsNone(mine.search(p.read_text(encoding='utf-8', errors='replace')), p.name)

if __name__ == '__main__': unittest.main()
