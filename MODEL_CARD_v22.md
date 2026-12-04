---
license: mit
base_model: TinyLlama/TinyLlama-1.1B-Chat-v1.0
library_name: peft
tags:
- lora
- prompt-compression
- artha
---

# ⟁ Artha-1.1B v2.2

> Artha (Sanskrit: अर्थ) — "essence", "purpose", "meaning"

A LoRA fine-tune of TinyLlama 1.1B that translates English instructions into
**Artha**, a compact, math-style notation for prompts, with a tokenizer that
knows Artha's symbols.

```
"Boil this report down to 3 bullet points and stick to the facts"
→ sum[report](#3, fmt:bullets) +facts

"Audit this Go service for security holes and then fix what you find"
→ sec[code](code:go) >> fix[code]

"Translate this into Korean, friendly tone, under 100 words"
→ tns[txt](lang:ko, tone:friendly) <100w
```

## Results

Evaluated on prompts written by hand, not generated from the training
templates. Token savings are measured on the model's own output with its own
tokenizer.

| Test | Prompts | Exact match | Valid Artha | Right action | Tokens saved |
|---|---|---|---|---|---|
| Test A (hand-written) | 73 | **82%** | 99% | 99% | 29% |
| Test B (fresh, written after the data generator) | 40 | **72.5%** | 100% | 100% | 36.5% |
| Held-out values (never in training) | 10 | **80%** | 100% | 100% | 7.5% |
| Generated pairs held out from training | 500 | 100% | 100% | 100% | 41% |

Progress on the same tests:

| Version | Test A exact | Test B exact | Held-out values exact |
|---|---|---|---|
| v2 | 36% | — | — |
| v2.1 | 82% | 70% | 10% |
| **v2.2** | **82%** | **72.5%** | **80%** |

The training data is decontaminated against both test sets: no test prompt,
no topic used only in the tests, and nothing with 60% or more word overlap
with a test prompt. `eval_v22.json` in this repo has every prediction.

## What it covers

- **37 actions** from the Artha spec: summarise, explain, generate, email,
  compare, translate, fix, review, test, document, refactor, security check,
  extract, classify, rank, analyse, plan, optimise, shorten, rewrite, convert,
  pros/cons, estimate, score, validate and more
- **Multi-step** requests (`>>`) and conditionals (`val[code] ? fix[code] : doc[code]`)
- Casual English: typos, lowercase, "pls", "vs", "tldr"
- **Values as rules:** common tags are single tokens (`lang:fr`, `code:py`);
  any other language or programming language is written as prefix + value
  (`lang:` `sv`, `code:` `scala`), which is how it handles values it never saw

## Limitations

- Training data is synthetic (templates with many phrasings). Free-form
  requests far from those patterns can still go wrong; on fresh hand-written
  prompts about 1 in 4 is not an exact match, though nearly all get the right
  action and valid syntax.
- It sometimes shortens or rewords the subject (`research paper` → `research`)
  or drops one modifier.
- Token savings apply only to models that use this tokenizer. Hosted LLMs
  (GPT, Claude, …) tokenize Artha with their own vocabularies, where it is
  typically no shorter than English.
- The saving is on the instruction only. With a document attached, the share
  of total tokens saved is small.

## Training

- Base model: TinyLlama/TinyLlama-1.1B-Chat-v1.0
- Tokenizer: TinyLlama vocab + 3 special tokens + 139 Artha tokens (actions,
  tags, tag prefixes, constraints, outputs, operators), non-legacy spacing
- New embeddings initialised from the mean of their original sub-pieces
- LoRA r=16, alpha=32, dropout 0.05 on q/k/v/o; `embed_tokens` and `lm_head` trained
- Loss on Artha output only; 1 epoch over 48,000 decontaminated synthetic pairs,
  learning rate 2e-4, cosine schedule
- Training notebook: `examples/artha_v22_colab.ipynb` in the GitHub repo

## Usage

```python
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import PeftModel
import torch

REPO = "siddsukh/artha-1.1b-v2.2"
tok = AutoTokenizer.from_pretrained(REPO)
base = AutoModelForCausalLM.from_pretrained(
    "TinyLlama/TinyLlama-1.1B-Chat-v1.0", dtype=torch.bfloat16, device_map="auto"
)
base.resize_token_embeddings(len(tok), mean_resizing=False)
model = PeftModel.from_pretrained(base, REPO).eval()
END_ID = tok.convert_tokens_to_ids("<|end|>")

def compress(prompt):
    enc = tok(f"<|artha|>\n{prompt}\n<|compress|>\n", return_tensors="pt").to(model.device)
    with torch.no_grad():
        out = model.generate(**enc, max_new_tokens=64, do_sample=False,
                             eos_token_id=END_ID, pad_token_id=tok.eos_token_id)
    return tok.decode(out[0, enc["input_ids"].shape[1]:], skip_special_tokens=True).strip()

print(compress("Summarise this doc in 3 bullets and then translate it to Italian"))
# → sum[doc](#3, fmt:bullets) >> tns(lang:it)
```

## Links

- GitHub: https://github.com/sidvsukhi/artha
- Earlier versions: [v2](https://huggingface.co/siddsukh/artha-1.1b-v2) ·
  [v1](https://huggingface.co/siddsukh/artha-1.1b) (v1 does not save tokens; see its card)
