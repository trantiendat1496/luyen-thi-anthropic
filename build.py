#!/usr/bin/env python3
"""Validate data/<cert>/d*.json (+ d*.<part>.json extra question files) and bundle data-<cert>.js + certs.js."""
import json, glob, os, sys, collections, hashlib, re

HERE = os.path.dirname(os.path.abspath(__file__))
CERTS = json.load(open(os.path.join(HERE, 'data', 'certs.json'), encoding='utf-8'))
ALL_PROBLEMS = []


def bil(o, where):
    if not isinstance(o, dict) or not str(o.get('en', '')).strip() or not str(o.get('vi', '')).strip():
        problems.append(f'{where}: missing en/vi')


def qnum(q):
    try:
        return int(q['id'].split('-q')[1])
    except Exception:
        return 10 ** 6


def build_cert(cert):
  global problems
  problems, domains, cards = [], [], []
  base = os.path.join(HERE, 'data', cert['id'])
  for path in sorted(glob.glob(os.path.join(base, 'd[0-9].json'))):
      try:
          d = json.load(open(path, encoding='utf-8'))
      except Exception as e:
          problems.append(f'{os.path.basename(path)}: JSON error {e}')
          continue
      did = d.get('id')
      for extra in sorted(glob.glob(os.path.join(base, f'{did}.*.json'))):
          if extra.endswith('.theory.json'):
              continue
          try:
              x = json.load(open(extra, encoding='utf-8'))
              d.setdefault('questions', []).extend(x.get('questions', []))
              for s in d.get('skills', []):
                  s.setdefault('theory', []).extend(x.get('theory', {}).get(s['id'], []))
          except Exception as e:
              problems.append(f'{os.path.basename(extra)}: JSON error {e}')
      d['questions'] = sorted(d.get('questions', []), key=qnum)
      tp = os.path.join(base, f'{did}.theory.json')   # course-based study material; the older material moves to "extended"
      if os.path.exists(tp):
          t = json.load(open(tp, encoding='utf-8'))
          d['extRules'] = d.get('hook', {}).get('goldenRules', [])
          d['tagline'], d['hook'] = t['tagline'], t['hook']
          for s in d.get('skills', []):
              n = t['skills'][s['id']]
              old = {c['term']['en'] for c in s.get('theory', [])}
              for z in n.get('superseded', []):
                  if z not in old:
                      problems.append(f"{s['id']}: superseded card not found: {z}")
              s['ext'] = {'theory': [c for c in s.get('theory', []) if c['term']['en'] not in n.get('superseded', [])], 'traps': s.get('traps', []), 'compare': s.get('compare')}
              s['theory'], s['mindmap'], s['traps'], s['compare'] = n['theory'], n['mindmap'], n['traps'], n.get('compare')
              cards.extend((s['id'], c) for c in n['theory'])
      else:
          cards.extend((s['id'], c) for s in d.get('skills', []) for c in s.get('theory', []) if c.get('lesson'))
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
          lens = [len(re.sub(r'<[^>]+>', '', o.get('en', ''))) for o in q['options']]
          a0 = q['answer'][0]
          if lens[a0] == max(lens) and lens.count(max(lens)) == 1:
              longest += 1
      if singles and longest / len(singles) > 0.45:
          problems.append(f'{did}: correct option is the longest in {longest}/{len(singles)} single-answer items (answer gives itself away)')
      print(f"{did}: {len(d.get('skills', []))} skills, {len(d.get('questions', []))} questions, {multi} multi, longest-correct {longest}/{len(singles)}, positions {dict(sorted(pos.items()))}")
      domains.append(d)

  lp = os.path.join(base, 'lessons.json')   # prep-course lessons + which question each one grounds; only grounded questions enter exams
  les = json.load(open(lp, encoding='utf-8')) if os.path.exists(lp) else {}
  for d in domains:
      for q in d.get('questions', []):
          if not q.get('lesson') and q['id'] in les.get('map', {}):
              q['lesson'] = les['map'][q['id']]
          if q.get('lesson') and q['lesson'] not in les.get('lessons', {}):
              problems.append(f"{q['id']}: unknown lesson {q['lesson']}")
  for sid, c in cards:
      if c.get('lesson') not in les.get('lessons', {}):
          problems.append(f"{sid} card '{c['term']['en']}': unknown lesson {c.get('lesson')}")
  fp = os.path.join(base, 'forms.json')   # hand-balanced fixed forms (lists of question ids), written by make_forms.py
  forms = json.load(open(fp, encoding='utf-8')) if os.path.exists(fp) else []
  byid = {q['id']: q for d in domains for q in d.get('questions', [])}
  used = [i for f in forms for i in f]
  if len(used) != len(set(used)):
      problems.append('forms.json: a question appears twice')
  for i in used:
      if i not in byid:
          problems.append(f'forms.json: unknown question {i}')
      elif les and not byid[i].get('lesson'):
          problems.append(f'forms.json: {i} has no course lesson')
  rp = os.path.join(base, 'removed.json')   # retired question ids: never reuse them, learners' saved history still refers to them
  gone = json.load(open(rp, encoding='utf-8')) if os.path.exists(rp) else []
  for d in domains:
      for q in d.get('questions', []):
          if q.get('id') in gone:
              problems.append(f"{q['id']}: id was retired in removed.json")
  if problems:
      print(f'\n{cert["id"]}: {len(problems)} problem(s):')
      for p in problems[:80]:
          print(' -', p)
  ALL_PROBLEMS.extend(problems)
  total = sum(len(d.get('questions', [])) for d in domains)
  print(f'{cert["id"]} total: {len(domains)} domains, {total} questions\n')
  if not domains:
      return None
  payload = json.dumps({'domains': domains, **({'forms': forms} if forms else {}), **({'lessons': {k: {'t': t, 'u': s if s.endswith('.pdf') else (s if s.startswith('http') else les['base'] + s) + '/' + k.split('-')[0]} for k, (s, t) in les['lessons'].items()}} if les else {})}, ensure_ascii=False, separators=(',', ':'))
  ver = hashlib.md5(payload.encode()).hexdigest()[:8]
  with open(os.path.join(HERE, f'data-{cert["id"]}.js'), 'w', encoding='utf-8') as f:
      f.write(f'(window.CERT_DATA=window.CERT_DATA||{{}})["{cert["id"]}"]=')
      f.write(payload)
      f.write(';\n')
  return dict(cert, **({'gone': gone} if gone else {}), ver=ver, nq=total, nd=len(domains), ns=sum(len(d.get('skills', [])) for d in domains))


manifest = [m for m in (build_cert(c) for c in CERTS) if m]
mjs = 'window.CERTS=' + json.dumps(manifest, ensure_ascii=False, separators=(',', ':')) + ';\n'
open(os.path.join(HERE, 'certs.js'), 'w', encoding='utf-8').write(mjs)
mver = hashlib.md5(mjs.encode()).hexdigest()[:8]
ip = os.path.join(HERE, 'index.html')
html = open(ip, encoding='utf-8').read()
html = re.sub(r'certs\.js\?v=[0-9a-z]*', f'certs.js?v={mver}', html)
open(ip, 'w', encoding='utf-8').write(html)
print('certs:', ', '.join(f"{m['id']}={m['nq']}q" for m in manifest), '| certs.js v', mver)
sys.exit(1 if ALL_PROBLEMS else 0)
