"""Parse and score Artha strings.

Every statement is broken into features:
  act:<action>  in:<input>  mod:<modifier>  con:<+/-constraint>  out:<output>
prefixed with its step number in a sequence (>>) or conditional (? :).
Component F1 compares the gold and predicted feature sets, so a prediction
that gets the action and format right but misses one constraint still earns
partial credit.
"""
import re

ACTIONS = set("""gen sum xpl ref fmt ext cls rank cmp rev fix opt exp cut mrg spl tns cnv fil tag
anl inf val prd hyp dbg bch tst scr map qry agg srt idx jn trn nrm enc dec prs
impl rfct doc test sec perf mig dep api eml msg rpt pch bio pst thr
pln str brk est sim rsn arg cnt pro""".split())

STMT = re.compile(r'^(?P<act>[a-z]+)(?:\[(?P<inp>[^\]]*)\])?(?:\((?P<mod>[^)]*)\))?(?P<rest>.*)$')
REST_TOKEN = re.compile(r'\s*(->\s*\{(?P<out>[^}]*)\}|(?P<con>[+-][A-Za-z_][\w-]*)|(?P<qty>[~<>]\d+[wsp]?)|\^"[^"]*")')

def _norm(s): return re.sub(r'\s+', ' ', s.strip().lower())

def split_steps(s):
    s = s.replace('→', '->')
    parts = re.split(r'\s*(?:>>|\s\?\s|\s:\s)\s*', s.strip())
    return [p for p in parts if p]

def parse(s):
    """Return (features:set, valid:bool)."""
    feats, valid = set(), True
    steps = split_steps(s)
    if not steps: return feats, False
    for i, st in enumerate(steps):
        m = STMT.match(st.strip())
        if not m:
            valid = False; feats.add(f'{i}:raw:{_norm(st)}'); continue
        act = m['act']
        if act not in ACTIONS: valid = False
        feats.add(f'{i}:act:{act}')
        if m['inp']:
            for x in m['inp'].split(','): feats.add(f'{i}:in:{_norm(x)}')
        if m['mod']:
            for x in m['mod'].split(','):
                if x.strip(): feats.add(f'{i}:mod:{_norm(x)}')
        rest = m['rest']; pos = 0
        while pos < len(rest):
            t = REST_TOKEN.match(rest, pos)
            if not t or t.end() == pos:
                if rest[pos:].strip(): valid = False
                break
            if t['out']:
                for o in t['out'].split('+'): feats.add(f'{i}:out:{_norm(o)}')
            elif t['con']: feats.add(f'{i}:con:{_norm(t["con"])}')
            elif t['qty']: feats.add(f'{i}:mod:{_norm(t["qty"])}')
            pos = t.end()
    return feats, valid

def actions(s):
    return [f.split(':', 2)[2] for f in sorted(parse(s)[0]) if ':act:' in f]

def f1(gold, pred):
    g, _ = parse(gold); p, _ = parse(pred)
    if not g and not p: return 1.0
    tp = len(g & p)
    if tp == 0: return 0.0
    prec, rec = tp / len(p), tp / len(g)
    return 2 * prec * rec / (prec + rec)

def exact(gold, pred):
    return _norm(gold.replace('→', '->')) == _norm(pred.replace('→', '->'))

def score(gold, pred):
    return {
        'exact': exact(gold, pred),
        'valid': parse(pred)[1],
        'action_ok': actions(gold) == actions(pred),
        'f1': f1(gold, pred),
    }
