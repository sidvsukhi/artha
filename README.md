# ⟁ Artha
[![HuggingFace](https://img.shields.io/badge/🤗%20HuggingFace-siddsukh/artha--1.1b-yellow)](https://huggingface.co/siddsukh/artha-1.1b)
[![Demo](https://img.shields.io/badge/Live%20Demo-artha--demo-brightgreen)](https://huggingface.co/spaces/siddsukh/artha-demo)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![GitHub Stars](https://img.shields.io/github/stars/sidvsukhi/artha?style=social)](https://github.com/sidvsukhi/artha)

> Artha (Sanskrit: अर्थ) — meaning "essence", "purpose", "meaning"
> A token-efficient, math-based language for human-AI communication.

---

## The Idea

Why are we talking to AI in English?

There are 7,000 languages in the world. We picked English to talk 
to AI almost by accident — because that's what the training data 
was in. But what's truly universal across every language, every 
culture, every human mind?

**Mathematics and Logic.**

Artha is a compressed language built on mathematical notation where 
every token carries maximum meaning and nothing else survives.

---

## The Problem

Every token you send to an LLM costs money and time. But most 
prompts are full of waste:
"Please could you kindly summarise this article in bullet points"

Words like "please", "could you", "kindly" carry zero meaning 
for a machine. You're paying for every single one.

Artha asks: what if the instruction itself were written in a compact,
unambiguous notation — and the model's vocabulary were built for it?

> **Honest caveat:** the instruction is usually a small part of a real
> request. With a 500-token document attached, even a large saving on
> the instruction is well under 1% of the total. Earlier versions of this
> README quoted a yearly dollar saving; that figure was based on a
> word count, not tokens, and has been removed.

---

## How Artha Works
"Please summarise this article in 3 bullet points,
focus on key facts, ignore opinions"
→ sum[article](#3, fmt:bullets) +facts -opinions
"Fix the bug in this Python code and explain what was wrong"
→ fix[code](code:py) → {diff+explain}
"Write a formal email to a client, under 150 words"
→ gen[eml](@client, tone:formal, ~150w)
"Compare React and Vue for a beginner, format as table"
→ cmp[React, Vue] → {table}

---

## Results

### Current model — `siddsukh/artha-1.1b-v2.2`

Evaluated on prompts written by hand, not generated from the training
templates, with token counts from the model's own output:

| Test | Prompts | Exact match | Valid Artha | Right action | Tokens saved |
|---|---|---|---|---|---|
| Test A (hand-written) | 73 | **82%** | 99% | 99% | 29% |
| Test B (fresh, written after the generator) | 40 | **72.5%** | 100% | 100% | 36.5% |
| Held-out values (Italian, Korean, Russian, Ruby, Kotlin, PHP…) | 10 | **80%** | 100% | 100% | 7.5%* |

\*Held-out values are written as prefix + value (`lang:` `it`), so they save
fewer tokens than common tags, which are single tokens (`lang:fr`).

How it got here, on the same tests:

| Version | What changed | Test A exact | Test B exact | Held-out values |
|---|---|---|---|---|
| v2 | Artha symbols as real tokens | 36% | — | — |
| v2.1 | 37 actions, many phrasings, full spec values, multi-step | 82% | 70% | 10% |
| v2.2 | `lang:` / `code:` / … prefixes as tokens, long-tail values | 82% | 72.5% | 80% |

The training data is decontaminated against both test sets (no test prompt,
no test-only topic, nothing with ≥0.6 word overlap). Test sets and scorer are
in [`eval/`](eval/); training notebook:
[`examples/artha_v22_colab.ipynb`](examples/artha_v22_colab.ipynb).

> **Correction (November 2026):** v1 originally reported **73% compression**.
> That number counted *words* (`str.split()`), not tokens. Measured in real
> tokens, v1 does not compress — see below. v2 fixes the tokenizer.
> Reproduce with `python audit_offline.py`.

### v1 — `siddsukh/artha-1.1b` (published)

v1 uses TinyLlama's stock tokenizer (32,000 tokens + 3 special tokens), so
Artha symbols split into several pieces (`fmt:bullets` → `▁fmt` `:` `bul` `lets`).

| Prompt | English tokens | Artha tokens | Saving |
|---|---|---|---|
| Summarisation | 15 | 14 | 6.7% |
| Code fix | 12 | 15 | −25.0% |
| Email generation | 18 | 19 | −5.6% |
| Comparison | 12 | 12 | 0.0% |
| Explanation | 14 | 17 | −21.4% |
| **Total** | **71** | **77** | **−8.5%** |

Across the whole corpus, v1's Artha is about 8–10% *longer* than the English
in tokens. What v1 does do well is translate English into valid Artha.

### v2 — Artha atoms as real tokens

v2 adds 67 Artha symbols (`sum[`, `fmt:bullets`, `tone:formal`, `+facts`,
`{diff+explain}`, ` -> ` …) to TinyLlama's vocabulary as whole tokens, keeping
the original 32k vocab so the model still understands English.

**Measured on 1,000 held-out pairs** (never seen in training), counting
tokens of the model's *actual output*:

| Metric | Result |
|---|---|
| Exact match with reference Artha | **100%** (1,000 / 1,000) |
| Token saving, v2 tokenizer | **35.4%** |
| Same outputs, stock TinyLlama tokenizer | −2.5% |

The last row confirms the saving comes from the tokenizer, not from the text
looking shorter.

**Caveat:** the held-out pairs come from the same templates as the training
data, so 100% exact match shows the model learned the templates — not that it
handles free-form English. An out-of-distribution test set is the next step.

Per-prompt breakdown with the v2 tokenizer (reference Artha):

| Prompt | English tokens | Artha tokens | Saving |
|---|---|---|---|
| Summarisation | 15 | 8 | 46.7% |
| Code fix | 12 | 7 | 41.7% |
| Email generation | 18 | 14 | 22.2% |
| Comparison | 12 | 8 | 33.3% |
| Explanation | 14 | 8 | 42.9% |
| **Total (5 prompts)** | **71** | **45** | **36.6%** |
| **50k corpus average** | **15.7** | **10.5** | **33.2%** |

Training notebook: [`examples/artha_v2_colab.ipynb`](examples/artha_v2_colab.ipynb).

---

## Key Insight

Compression only exists if the model's **tokenizer** knows the language.
Shorter-looking text is not fewer tokens:

```
Stock TinyLlama tokenizer:  "fmt:bullets" = 4 tokens
Artha v2 tokenizer:         "fmt:bullets" = 1 token
```

This also means the savings apply only to a model that uses the Artha
tokenizer. Sending Artha text to a hosted model (GPT, Claude, …) uses *that*
model's tokenizer, where Artha is typically no shorter than English.

---

## Quick Start

```bash
git clone https://github.com/sidvsukhi/artha.git
cd artha
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install -e .
```

Run the encoder:
```bash
python3 -c "
from artha.encoder import encode, compression_stats
prompt = 'Please summarise this in 3 bullet points, focus on facts'
compressed = encode(prompt)
stats = compression_stats(prompt, compressed)
print(f'Original : {prompt}')
print(f'Artha    : {compressed}')
print(f'Saving   : {stats[\"reduction_pct\"]}%')
"
```

Use the trained model:
```python
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import PeftModel
import torch

base = AutoModelForCausalLM.from_pretrained(
    "TinyLlama/TinyLlama-1.1B-Chat-v1.0",
    torch_dtype=torch.bfloat16,
    device_map="auto"
)
tokenizer = AutoTokenizer.from_pretrained("siddsukh/artha-1.1b")
base.resize_token_embeddings(len(tokenizer), mean_resizing=False)
model = PeftModel.from_pretrained(base, "siddsukh/artha-1.1b")
model.eval()

def compress(prompt):
    input_text = f"<|artha|>\n{prompt}\n<|compress|>\n"
    inputs = tokenizer(input_text, return_tensors="pt").to(
        next(model.parameters()).device
    )
    with torch.no_grad():
        outputs = model.generate(
            **inputs, max_new_tokens=64,
            do_sample=False,
            pad_token_id=tokenizer.eos_token_id,
        )
    decoded = tokenizer.decode(outputs[0], skip_special_tokens=False)
    return decoded.split("<|compress|>")[-1].split("<|end|>")[0].strip()

print(compress("Please summarise this in 3 bullet points, focus on facts"))
# → sum[this](#3, fmt:bullets) +facts
```

---

## What We Built

### 1. Language Spec (`SPEC.md`)
The constitution of Artha. 60+ actions, modifiers, constraints, 
data types and control flow. Designed from first principles like 
a math notation system.

### 2. Corpus Generator (`artha/corpus.py`)
Generates English↔Artha training pairs at scale. 50,000 pairs 
across 13 action types.

### 3. Custom BPE Tokenizer (`artha/tokenizer.py`)
An experimental from-scratch BPE trained on the 10k corpus (1,121 tokens).
It saves about 20% on Artha vs English, but it does not make `fmt:bullets`
a single token and it was **not** used by the published model. v2 replaces
this approach with atoms added to TinyLlama's vocabulary.

### 4. Fine-tuned Model (`artha/finetune.py`)
**v1:** TinyLlama 1.1B + LoRA (q/v projections) on 50,000 pairs in Colab,
using TinyLlama's stock tokenizer. Available on HuggingFace.
**v2:** extended tokenizer, LoRA on all attention projections, trainable
embeddings, loss on Artha output only, held-out evaluation.

### 5. Gateway (`artha/gateway.py`)
Drop-in middleware. Sits between your app and any LLM.
Compresses prompts automatically.

```python
from artha import Artha

artha = Artha(model="llama3.2:latest")
result = artha.chat("Please summarise this in 3 bullet points")
print(result["response"])
print(result["artha"]["stats"])
```

---

## Project Structure
artha/
├── SPEC.md              ← language specification
├── artha/
│   ├── encoder.py       ← English → Artha compiler
│   ├── decoder.py       ← Artha → English
│   ├── gateway.py       ← drop-in LLM middleware
│   ├── corpus.py        ← training data generator
│   ├── tokenizer.py     ← custom BPE tokenizer
│   └── finetune.py      ← LoRA fine-tuning pipeline
├── examples/
│   ├── basic.py
│   ├── generate_corpus.py
│   ├── train_tokenizer.py
│   ├── finetune.py
│   ├── inference.py
│   ├── artha_colab.ipynb        ← v1 Colab notebook
│   ├── artha_v2_colab.ipynb     ← v2 retraining notebook
│   ├── artha_v2_ood_eval.ipynb  ← v2 hand-written prompt test
│   ├── artha_v21_colab.ipynb    ← v2.1 training + evaluation
│   └── artha_v22_colab.ipynb    ← v2.2 training + evaluation (current)
├── training/v21, training/v22   ← data generators, token lists, decontamination
├── eval/                ← hand-written test sets A and B, scorer
├── audit_offline.py     ← measures real token counts
└── data/                ← generated, not committed
├── corpus.jsonl
├── artha-tokenizer.json
└── artha-model/

---

## Roadmap

- [x] Language specification (v0.1.0)
- [x] Rule-based encoder
- [x] Corpus generator (50k pairs)
- [x] Custom BPE tokenizer
- [x] LoRA fine-tuning pipeline
- [x] Trained model on HuggingFace (v1)
- [x] Token-level audit of v1 (`audit_offline.py`)
- [x] v2 tokenizer with Artha atoms
- [x] v2 model trained — 35.4% real token saving, 100% exact match on held-out templates
- [x] v2 published on HuggingFace (`siddsukh/artha-1.1b-v2`)
- [x] Out-of-distribution evaluation (hand-written test sets A and B)
- [x] v2.1 — 37 actions, multi-step; 36% → 82% exact on hand-written prompts
- [x] v2.2 — rule-based tags; held-out values 10% → 80%, published
- [ ] Larger, human-written test set
- [ ] arXiv paper
- [ ] pip package (`pip install artha`)
- [ ] OpenAI-compatible API gateway
- [ ] Browser extension
- [ ] Larger model (7B)
- [ ] 500k training pairs

---

## The Deeper Question

Is English actually the right substrate for human-AI communication?

We didn't choose it deliberately. We inherited it. Artha is an 
attempt to question that assumption — to ask what a language 
designed from scratch for AI communication would look like.

The answer, it turns out, looks a lot like mathematics.

---

## License

MIT — use it, build on it, make it better.

## Contributing

The language spec is the most important thing to get right.
Open an issue if you have ideas for improving the grammar.
This should be a community standard, not a personal project.

## Model

🤗 [siddsukh/artha-1.1b-v2.2](https://huggingface.co/siddsukh/artha-1.1b-v2.2) (current)
· [v2](https://huggingface.co/siddsukh/artha-1.1b-v2)
· [v1](https://huggingface.co/siddsukh/artha-1.1b)