import json, glob, os
from tokenizers import Tokenizer
M=os.path.expanduser('~/mnt')
A=glob.glob(f'{M}/models--siddsukh--artha-1.1b/snapshots/*/')[0]
T=glob.glob(f'{M}/models--TinyLlama--TinyLlama-1.1B-Chat-v1.0/snapshots/*/')[0]
art=Tokenizer.from_file(A+'tokenizer.json'); base=Tokenizer.from_file(T+'tokenizer.json')
bpe=Tokenizer.from_file(f'{M}/artha/data/artha-tokenizer.json')
for _t in (art,base,bpe): _t.no_padding(); _t.no_truncation()
print('shipped artha vocab:',art.get_vocab_size(True),'| tinyllama:',base.get_vocab_size(True),'| local custom BPE:',bpe.get_vocab_size(True))
for s in ['<|artha|>','<|compress|>','<|end|>','fmt:bullets']: print(f'  {s!r} id in shipped:',art.token_to_id(s))
cfg=json.load(open(A+'adapter_config.json')); print('target_modules',cfg.get('target_modules'),'modules_to_save',cfg.get('modules_to_save'))
print('shipped tokenizer == tinyllama for normal text:', art.encode('sum[article](#3, fmt:bullets) +facts',add_special_tokens=False).ids==base.encode('sum[article](#3, fmt:bullets) +facts',add_special_tokens=False).ids)
P=[('Please summarise this article in 3 bullet points, focus on key facts','sum[article](#3, fmt:bullets) +facts'),
('Fix the bug in this Python code and explain what was wrong','fix[code](code:py) -> {diff+explain}'),
('Write a formal email to a client about the project delay, under 150 words','gen[eml](@client, tone:formal, ~150w)'),
('Compare React and Vue for a beginner, format as table','cmp[React, Vue] -> {table}'),
('Explain machine learning to a 10 year old in simple language','xpl[machine learning](lvl:eli5, fmt:draft)')]
n=lambda t,s: len(t.encode(s,add_special_tokens=False).ids)
print('\nwords_en words_ar | tok_en tok_ar saved')
E=R=WE=WA=0
for e,a in P:
  te,ta=n(art,e),n(art,a); E+=te;R+=ta;WE+=len(e.split());WA+=len(a.split())
  print(f'{len(e.split()):>4} {len(a.split()):>4} | {te:>4} {ta:>4} {100*(te-ta)/te:5.1f}%  {e[:40]}')
print(f'TOTAL words saved {100*(WE-WA)/WE:.1f}% | tokens saved {100*(E-R)/E:.1f}%')
print('example pieces:',art.encode(P[0][1],add_special_tokens=False).tokens)
# corpus-wide
c=[json.loads(l) for l in open(f'{M}/artha/data/corpus.jsonl')]
for name,t in [('shipped/TinyLlama',art),('custom BPE',bpe)]:
  e=sum(n(t,x['english']) for x in c); a=sum(n(t,x['artha']) for x in c)
  print(f'corpus 10k [{name}]: en {e/len(c):.1f} tok, artha {a/len(c):.1f} tok, saved {100*(e-a)/e:.1f}%')
print('\nwith document payload (instruction #1):')
te,ta=n(art,P[0][0]),n(art,P[0][1])
for d in (0,500,2000,8000): print(f'  doc={d:>5}  saved={100*(te-ta)/(te+d):5.2f}%')
