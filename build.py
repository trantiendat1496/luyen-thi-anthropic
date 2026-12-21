#!/usr/bin/env python3
"""Validate data/d*.json and bundle them into data.js for index.html."""
import json, glob, os, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
problems, domains = [], []


def bil(o, where):
    if not isinstance(o, dict) or not str(o.get('en', '')).strip() or not str(o.get('vi', '')).strip():
        problems.append(f'{where}: missing en/vi')


for path in sorted(glob.glob(os.path.join(HERE, 'data', 'd[0-9].json'))):
    try:
        d = json.load(open(path, encoding='utf-8'))
    except Exception as e:
        problems.append(f'{os.path.basename(path)}: JSON error {e}')
        continue
    did = d.get('id')
    for k in ('title', 'tagline'):
        bil(d.get(k), f'{did}.{k}')
    h = d.get('hook', {})
    bil(h.get('mnemonic'), f'{did}.hook.mnemonic'); bil(h.get('analogy'), f'{did}.hook.analogy')
    for i, r in enumerate(h.get('goldenRules', [])):
        bil(r, f'{did}.rule{i}')
    sids = set()
    for s in d.get('skills', []):
        sids.add(s['id'])
        bil(s.get('title'), f"{s['id']}.title"); bil(s.get('objective'), f"{s['id']}.objective")
        for i, c in enumerate(s.get('theory', [])):
            bil(c.get('term'), f"{s['id']}.theory{i}.term"); bil(c.get('body'), f"{s['id']}.theory{i}.body")
        for i, m in enumerate(s.get('mindmap', [])):
            bil(m, f"{s['id']}.mm{i}")
        for i, t in enumerate(s.get('traps', [])):
            bil(t, f"{s['id']}.trap{i}")
        cmp = s.get('compare')
        if cmp:
            n = len(cmp.get('cols', []))
            for r in cmp.get('rows', []):
                if len(r) != n:
                    problems.append(f"{s['id']}.compare: row has {len(r)} cells, expected {n}")
    pos = collections.Counter()
    ids = set()
    for q in d.get('questions', []):
        qid = q.get('id')
        if qid in ids:
            problems.append(f'{qid}: duplicate id')
        ids.add(qid)
        if q.get('skill') not in sids:
            problems.append(f"{qid}: unknown skill {q.get('skill')}")
        bil(q.get('stem'), f'{qid}.stem'); bil(q.get('explanation'), f'{qid}.explanation')
        opts = q.get('options', [])
        for i, o in enumerate(opts):
            bil(o, f'{qid}.opt{i}')
        ans = q.get('answer', [])
        if not ans or any((not isinstance(a, int)) or a < 0 or a >= len(opts) for a in ans):
            problems.append(f'{qid}: bad answer {ans}')
        if len(set(ans)) != len(ans):
            problems.append(f'{qid}: duplicate answer index')
        if q.get('type') == 'multi' and len(ans) < 2:
            problems.append(f'{qid}: multi with <2 answers')
        if q.get('type') == 'single' and len(ans) != 1:
            problems.append(f'{qid}: single with {len(ans)} answers')
        q['select'] = len(ans)
        for a in ans:
            pos['ABCDE'[a] if a < 5 else '?'] += 1
    multi = sum(1 for q in d.get('questions', []) if len(q.get('answer', [])) > 1)
    longest = 0
    singles = [q for q in d.get('questions', []) if len(q.get('answer', [])) == 1]
    for q in singles:
        lens = [len(o.get('en', '')) for o in q['options']]
        a0 = q['answer'][0]
        if lens[a0] == max(lens) and lens.count(max(lens)) == 1:
            longest += 1
    if singles and longest / len(singles) > 0.45:
        problems.append(f'{did}: correct option is the longest in {longest}/{len(singles)} single-answer items (answer gives itself away)')
    print(f"{did}: {len(d.get('skills', []))} skills, {len(d.get('questions', []))} questions, {multi} multi, longest-correct {longest}/{len(singles)}, positions {dict(sorted(pos.items()))}")
    domains.append(d)

if problems:
    print(f'\n{len(problems)} problem(s):')
    for p in problems[:80]:
        print(' -', p)
total = sum(len(d.get('questions', [])) for d in domains)
print(f'\nTotal: {len(domains)} domains, {total} questions')
with open(os.path.join(HERE, 'data.js'), 'w', encoding='utf-8') as f:
    f.write('window.CCDV_DATA = ')
    json.dump({'domains': domains}, f, ensure_ascii=False, separators=(',', ':'))
    f.write(';\n')
print('wrote data.js', os.path.getsize(os.path.join(HERE, 'data.js')) // 1024, 'KB')
sys.exit(1 if problems else 0)
