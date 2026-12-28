#!/usr/bin/env python3
"""Split a cert's lesson-grounded questions into N fixed forms -> data/<cert>/forms.json.
Keeps the blueprint quota per domain, never puts related questions (data/<cert>/related.json) in one form,
and spreads lessons, skills and multi-answer items evenly. Usage: python3 make_forms.py ccdvp 5"""
import json, glob, os, random, sys, collections
cert, N = sys.argv[1], int(sys.argv[2])
base = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', cert)
load = lambda p, dflt: json.load(open(p, encoding='utf-8')) if os.path.exists(p) else dflt
les = load(os.path.join(base, 'lessons.json'), {'map': {}})['map']
reserve = load(os.path.join(base, 'reserve.json'), [])   # same idea as a question already in a form: practice only
Q = {}
for p in sorted(glob.glob(os.path.join(base, 'd[0-9]*.json'))):
    for q in load(p, {}).get('questions', []):
        l = q.get('lesson') or les.get(q['id'])
        if l and q['id'] not in reserve:
            Q[q['id']] = (q['id'][:2], l, q['skill'], len(q['answer']) > 1)
groups = [set(g) & set(Q) for g in load(os.path.join(base, 'related.json'), [])]
rel = collections.defaultdict(set)
for g in groups:
    for a in g:
        rel[a] |= g - {a}
rnd = random.Random(7)
form = {}
for d in sorted({v[0] for v in Q.values()}):
    ids = sorted(i for i in Q if Q[i][0] == d)
    if len(ids) % N:
        sys.exit(f'{d}: {len(ids)} questions do not split into {N} forms')
    rnd.shuffle(ids)
    for k, i in enumerate(ids):
        form[i] = k % N
cnt = [collections.Counter() for _ in range(N)]
for i, f in form.items():
    _, l, s, m = Q[i]
    cnt[f][l] += 1; cnt[f][s] += 1; cnt[f]['m'] += m
W = lambda k: 1 if k[0].isdigit() or k.startswith('eg-') else 3 if k[0] == 'd' else 2
def local(i, f):  # clash count
    return sum(form[j] == f for j in rel[i])
def move(i, a, b):
    d = 0
    _, l, s, m = Q[i]
    for k in [l, s] + (['m'] if m else []):
        d += W(k) * ((cnt[a][k] - 1) ** 2 - cnt[a][k] ** 2 + (cnt[b][k] + 1) ** 2 - cnt[b][k] ** 2)
        cnt[a][k] -= 1; cnt[b][k] += 1
    return d
bydom = collections.defaultdict(list)
for i in sorted(Q):
    bydom[Q[i][0]].append(i)
ids = sorted(Q)
for step in range(300000):
    T = max(0.02, 8 * (1 - step / 260000))
    i = rnd.choice(ids); j = rnd.choice(bydom[Q[i][0]])
    a, b = form[i], form[j]
    if a == b:
        continue
    c0 = local(i, a) + local(j, b)
    d = move(i, a, b) + move(j, b, a)
    form[i], form[j] = b, a
    d += 200 * (local(i, b) + local(j, a) - c0)
    if d > 0 and rnd.random() >= 2.718 ** (-d / T):
        form[i], form[j] = a, b
        move(i, b, a); move(j, a, b)
clash = sorted({tuple(sorted((i, j))) for i in ids for j in rel[i] if form[i] == form[j]})
out = []
for f in range(N):
    x = [i for i in ids if form[i] == f]
    rnd.shuffle(x); out.append(x)
json.dump(out, open(os.path.join(base, 'forms.json'), 'w'), indent=0)
for f, x in enumerate(out):
    c = collections.Counter(Q[i][1] for i in x)
    print(f'form {f + 1}: {len(x)} questions, {len(c)} lessons, max {max(c.values())} from one lesson, {sum(Q[i][3] for i in x)} multi')
print('related pairs in one form:', clash or 'none')
