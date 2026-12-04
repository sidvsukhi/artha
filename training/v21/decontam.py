"""Build the v2.1 corpus and remove anything too close to the test sets."""
import json, re, sys
from collections import Counter
from corpus_v21 import make_corpus

def toks(s): return set(re.findall(r"[a-z0-9+#]+", s.lower()))
def jacc(a, b): return len(a & b) / len(a | b) if a | b else 0

TESTS = json.load(open('../ood/ood_testset.json')) + json.load(open('ood_testset_b.json'))
TT = [(t['id'], toks(t['english']), t['english'].lower().strip()) for t in TESTS]

HELD_OUT = re.compile(r"\b(italian|korean|russian|ruby|kotlin|php|10 year|10yr|lang:(it|ko|ru)|code:(rb|kt|php))\b", re.I)
TEST_ONLY = re.compile(r"\b(inflation|photosynthesis|kubernetes|recursion|iteration|remote work|postgresql|mongodb|saas|"
                       r"zero knowledge|stock split|vim|emacs|dynamodb|startup|dashboard|logo concept|openapi|changelog|"
                       r"tcp handshake|onboarding|invoice|podcast episode|whitepaper|lecture|marketing channels|"
                       r"customer reviews|sales data|meeting transcript|research paper)\b", re.I)

def build(n=70000, seed=21, thresh=0.6):
    raw = make_corpus(n, seed)
    seen, uniq = set(), []
    for p in raw:
        k = (p['english'].lower(), p['artha'])
        if k not in seen: seen.add(k); uniq.append(p)
    keep, dropped = [], Counter()
    for p in uniq:
        en_l = p['english'].lower().strip()
        if HELD_OUT.search(p['english']) or HELD_OUT.search(p['artha']): dropped['held_out_value'] += 1; continue
        if TEST_ONLY.search(p['english']): dropped['test_only_topic'] += 1; continue
        t = toks(p['english'])
        if any(en_l == e for _, _, e in TT): dropped['exact_test_prompt'] += 1; continue
        if max(jacc(t, tt) for _, tt, _ in TT) >= thresh: dropped['near_duplicate'] += 1; continue
        keep.append(p)
    return raw, uniq, keep, dropped

if __name__ == "__main__":
    raw, uniq, keep, dropped = build()
    print(f"generated {len(raw)} | unique {len(uniq)} | kept {len(keep)} | dropped {dict(dropped)}")
    # nearest neighbour of each test prompt in the kept corpus
    kt = [(toks(p['english']), p['english']) for p in keep]
    sims = []
    for tid, tt, e in TT:
        s, best = max((jacc(tt, k), en) for k, en in kt)
        sims.append((s, tid, e, best))
    sims.sort(reverse=True)
    print("max similarity test->train:", round(sims[0][0], 2), "| mean:", round(sum(s[0] for s in sims)/len(sims), 2))
    for s, tid, e, best in sims[:6]: print(f"  {s:.2f} [{tid}] {e}\n        ~ {best}")
    from collections import Counter as C
    print(C(p['artha'].split('[')[0].split('(')[0] for p in keep).most_common(45))
    json.dump(keep, open('corpus_v21.json','w'))
