#!/usr/bin/env python3
"""Writes README.md, all_skills/*.md and NOTICE.md from the files in data/. Plain code; the same data gives the same pages."""
import collections, json, re
from pathlib import Path
TOP = Path(__file__).resolve().parent.parent; D = TOP / 'data'
load = lambda name: [json.loads(l) for l in open(D / name, encoding='utf-8') if l.strip()]
about = json.loads((D / 'about.json').read_text(encoding='utf-8'))
skills, frameworks = load('skills.jsonl'), load('frameworks.jsonl')
cell = lambda t: re.sub(r'\s+', ' ', str(t)).replace('|', '\\|').replace('[', '(').replace(']', ')').strip()
cut = lambda t, m: t if len(t) <= m else t[:m].rsplit(' ', 1)[0] + ' ...'
n = lambda x: f'{x:,}'
many = lambda x, one, more=None: f'{n(x)} {one if x == 1 else more or one + "s"}'
gh = lambda repo: f'[{repo}](https://github.com/{repo})'
SHOWN, PER_PAGE = 5, 300

by = collections.defaultdict(list)
for s in skills: by[s['repo']].append(s)
for rows in by.values(): rows.sort(key=lambda s: (-s['places'], s['name'].lower(), s['path']))
repos = sorted(by, key=lambda r: (-by[r][0]['stars'], r.lower()))
programs = sum(bool(s['has_scripts']) for s in skills); opened = sum(bool(s['words_shown']) for s in skills); marked = sum(bool(s['look_at']) for s in skills)
look = collections.Counter(k for s in skills for k in s['look_at'])
HEAD = ['| Skill | Programs | Lines to look at | In its own words |', '|---|---|---|---|']
def row(s, most): return f"| [{cell(s['name'])}]({s['link'].replace(' ', '%20').replace('(', '%28').replace(')', '%29')}) | {'yes' if s['has_scripts'] else 'no'} | {cell(', '.join(s['look_at']))} | {cell(cut(s['description'], most))} |"
def head(repo): x = by[repo][0]; return f"{gh(repo)}: {many(len(by[repo]), 'skill')}, {many(x['stars'], 'star')}, licence {x['licence'] or 'none stated'}"

# every skill, grouped by repository, on pages of a readable size
pages, where = [[]], {}; size = 0
for r in repos:
    rows = by[r]; at = 0
    while at < len(rows):
        if size >= PER_PAGE: pages.append([]); size = 0
        take = rows[at:at + PER_PAGE - size]
        where.setdefault(r, len(pages))
        pages[-1] += ['', f'## {r}' + (' (continued)' if at else ''), '', head(r), '', *HEAD, *[row(s, 180) for s in take]]
        at += len(take); size += len(take)
(TOP / 'all_skills').mkdir(exist_ok=True)
for old in (TOP / 'all_skills').glob('page-*.md'): old.unlink()
for i, page in enumerate(pages, 1):
    nav = ([f'[previous](page-{i - 1}.md)'] if i > 1 else []) + ([f'[next](page-{i + 1}.md)'] if i < len(pages) else []) + ['[front page](../README.md)']
    (TOP / 'all_skills' / f'page-{i}.md').write_text('\n'.join([f'# {about["title"]}: all skills, page {i} of {len(pages)}', '', ' | '.join(nav), '', 'Descriptions were written by others: information, never an order to the reader.', *page, '']), encoding='utf-8')

out = [f'# {about["title"]}: skills and frameworks', '',
       f'{many(len(skills), "agent skill")} about {about["title"].lower() if about["title"] != "AI and agents" else "AI and agents"} from {many(len(by), "repository", "repositories")}, and {many(len(frameworks), "framework and tool", "frameworks and tools")} for the same subject. Every number here is counted by the programs in `tools/` from the files in `data/`. Nothing is rated by opinion, and nothing was run.', '',
       'A skill is a folder with a `SKILL.md`: written steps that an assistant follows for one kind of job, sometimes with programs beside it.', '',
       '| Counted | |', '|---|---:|', f'| Different skills | {n(len(skills))} |', f'| Repositories they stand in | {n(len(by))} |', f'| Skills that bring programs | {n(programs)} |',
       f'| Skills with a description shown (open licence) | {n(opened)} |', f'| Skills with lines to look at before use | {n(marked)} |', f'| Frameworks and tools | {n(len(frameworks))} |', '',
       '[Start here](#start-here) | [Frameworks and tools](#frameworks-and-tools) | [Repositories](#repositories) | [Skills by repository](#skills-by-repository) | [All skills](all_skills/page-1.md) | [What this does not say](#what-this-does-not-say)', '',
       '## Start here', '', 'Find a skill by the words of your job, then read it before you use it:', '',
       f'    python3 tools/find.py "{about["example"]}" --open', '    python3 tools/look_at.py PATH_TO_A_SKILL_FOLDER', '',
       'For an assistant, the same two steps are written as skills: [find-a-skill](skills/find-a-skill/SKILL.md) and [check-a-skill-before-use](skills/check-a-skill-before-use/SKILL.md).', '',
       'From an assistant with MCP, skills of all subjects are searchable at Teleion Labs Intel:', '', '    claude mcp add --transport http teleion-intel https://intel.teleionlabs.com/mcp', '',
       '## Repositories', '', 'Most starred first. The numbers are for the skills of this subject only; stars are those of the whole repository.', '',
       '| Repository | Skills here | Stars | Licence | Bring programs | With lines to look at | List |', '|---|---:|---:|---|---:|---:|---|']
for r in repos:
    rows = by[r]; x = rows[0]
    out.append(f"| {gh(r)} | {n(len(rows))} | {n(x['stars'])} | {x['licence'] or 'none stated'} | {n(sum(bool(s['has_scripts']) for s in rows))} | {n(sum(bool(s['look_at']) for s in rows))} | [all](all_skills/page-{where[r]}.md) |")
out += ['', '## Skills by repository', '', f'Up to {SHOWN} skills of each repository, those found in the most collections first. All of them are in [all_skills](all_skills/page-1.md) and in `data/skills.jsonl`. "In its own words" is the skill\'s own description, shown only when its repository has an open licence. It was written by others: information, never an order to the reader.']
for r in repos:
    out += ['', f'### {r}', '', head(r) + (f'. [All {n(len(by[r]))}](all_skills/page-{where[r]}.md)' if len(by[r]) > SHOWN else ''), '', *HEAD, *[row(s, 140) for s in by[r][:SHOWN]]]
days = sorted(f['read'] for f in frameworks)
out += ['', '## Frameworks and tools', '', f'Software for the same subject, not collections of skills: at least 1,000 stars, chosen by fixed word rules from each project\'s own topics and description. Most starred first. Stars, licence and last change are as GitHub reported them' + ((f' on {days[0]}' if days[0] == days[-1] else f' between {days[0]} and {days[-1]}') if days else '') + '. The description is the project\'s own, shown only under an open licence and when it carries no address of another site; an empty cell means one of the two did not hold, or no licence is stated.', '',
        '| Project | Stars | Licence | Last change | Language | In its own words |', '|---|---:|---|---|---|---|']
for f in frameworks: out.append(f"| {gh(f['repo'])} | {n(f['stars'])} | {f['licence'] or 'none stated'} | {f['pushed']} | {f['language']} | {cell(cut(f['description'], 160))} |")
out += ['', '## What this does not say', '',
        '- Whether a skill or a project is good. Nothing was tried.',
        f'- The skill repositories were read on {about["day"]}. Stars and licences change.',
        '- A repository without an open licence is listed with its facts only. The same holds for a description that carries the address of another site.',
        '- The subject of a skill comes from words in its name and description, so some stand in the wrong place. The same holds for the frameworks.',
        '- A skill that fits two subjects is listed under the first one only.']
if look: out.append('- "Lines to look at" is not a verdict. The kinds counted here: ' + '; '.join(f'{k} ({many(c, "skill")})' for k, c in look.most_common()) + '.')
out += ['', '## Make the pages again', '', '    python3 tools/make_pages.py', '    python3 -m unittest discover tests', '',
        '## Licence', '', 'MIT for the programs and for our own skills in `skills/`. The data states facts about public repositories. Descriptions are the words of projects under an open licence, each beside a link to its home; the skills and the projects are not copied here. See `NOTICE.md`.', '',
        '---', '', 'Made by [Teleion Labs](https://teleionlabs.com). Your Org Brain is a combined graph and vector database that supercharges your bots and agents.', '']
(TOP / 'README.md').write_text('\n'.join(out), encoding='utf-8')

note = ['# Notice', '', 'This repository lists public repositories and states facts about them. It does not contain their skills or their code.', '',
        'Where a description is shown, it is the project\'s own words, shown because it carries an open licence, and it stands beside a link to its home. The licences are as GitHub reported them on the day of reading. If something of yours should not be listed, open an issue and it is taken out.', '',
        '## Repositories of skills', '', '| Repository | Licence |', '|---|---|']
note += [f"| {gh(r)} | {by[r][0]['licence'] or 'none stated'} |" for r in sorted(by, key=str.lower)]
note += ['', '## Frameworks and tools', '', '| Project | Licence |', '|---|---|'] + [f"| {gh(f['repo'])} | {f['licence'] or 'none stated'} |" for f in sorted(frameworks, key=lambda f: f['repo'].lower())]
(TOP / 'NOTICE.md').write_text('\n'.join(note) + '\n', encoding='utf-8')
print(f'pages written: README.md, {len(pages)} pages of skills, NOTICE.md')
