---
license: mit
base_model: TinyLlama/TinyLlama-1.1B-Chat-v1.0
library_name: peft
tags:
- lora
- prompt-compression
- artha
---

# ⟁ Artha-1.1B (v1)

> Artha (Sanskrit: अर्थ) — "essence", "purpose", "meaning"

A LoRA fine-tune of TinyLlama 1.1B that translates English instructions into
**Artha**, a compact, math-style notation for prompts.

```
"Please summarise this article in 3 bullet points, focus on key facts"
→ sum[article](#3, fmt:bullets) +facts

"Fix the bug in this Python code and explain what was wrong"
→ fix[code](code:py) -> {diff+explain}
```

## ⚠️ Correction to earlier results

An earlier version of this card reported **73% compression**. That number
counted **words** (`str.split()`), not tokens. Measured with this model's own
tokenizer, v1's Artha output is **not** shorter than the English:

| Prompt | English tokens | Artha tokens | Saving |
|---|---|---|---|
| Summarisation | 15 | 14 | 6.7% |
| Code fix | 12 | 15 | −25.0% |
| Email generation | 18 | 19 | −5.6% |
| Comparison | 12 | 12 | 0.0% |
| Explanation | 14 | 17 | −21.4% |
| **Total** | **71** | **77** | **−8.5%** |

Why: this model uses TinyLlama's stock tokenizer (32,000 tokens + 3 special
tokens: `<|artha|>`, `<|compress|>`, `<|end|>`). The custom Artha tokenizer
described in earlier docs was not used in training, so symbols like
`fmt:bullets` split into 4 pieces.

**What v1 is good for:** reliably producing well-formed Artha from English
(final training loss 0.12). It is a translator into a structured notation,
not a token-saving tool.

**v2** adds Artha symbols to the vocabulary as whole tokens. On 1,000
held-out template pairs it reaches 100% exact match and a measured **35.4%**
token saving on its own output. It is published separately as
`siddsukh/artha-1.1b-v2`.

## Training

- Base model: TinyLlama/TinyLlama-1.1B-Chat-v1.0
- Method: LoRA (r=16, alpha=32, dropout 0.05, target: q_proj, v_proj)
- Data: 50,000 synthetic English↔Artha pairs from templates (13 action types)
- Epochs: 3, learning rate 2e-4, max length 128
- Tokenizer: TinyLlama stock + 3 special tokens (vocab 32,003)

## Limitations

- Trained on template-generated English, so it handles phrasings close to
  those templates best; free-form requests may produce partial or wrong Artha.
- No held-out exact-match evaluation was run for v1.
- Artha is only shorter in tokens for a model whose tokenizer knows Artha's
  symbols. Hosted LLMs (GPT, Claude, …) tokenize it with their own vocabularies.

## Usage

```python
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import PeftModel
import torch

base = AutoModelForCausalLM.from_pretrained(
    "TinyLlama/TinyLlama-1.1B-Chat-v1.0", dtype=torch.bfloat16, device_map="auto"
)
tokenizer = AutoTokenizer.from_pretrained("siddsukh/artha-1.1b")
base.resize_token_embeddings(len(tokenizer), mean_resizing=False)
model = PeftModel.from_pretrained(base, "siddsukh/artha-1.1b").eval()

def compress(prompt):
    text = f"<|artha|>\n{prompt}\n<|compress|>\n"
    inputs = tokenizer(text, return_tensors="pt").to(model.device)
    with torch.no_grad():
        out = model.generate(**inputs, max_new_tokens=64, do_sample=False,
                             pad_token_id=tokenizer.eos_token_id)
    decoded = tokenizer.decode(out[0], skip_special_tokens=False)
    return decoded.split("<|compress|>")[-1].split("<|end|>")[0].strip()

print(compress("Please summarise this in 3 bullet points, focus on facts"))
# → sum[this](#3, fmt:bullets) +facts
```

Note: the saved `tokenizer.json` has padding to 128 baked in. `transformers`
turns it off automatically, but if you load the file with the `tokenizers`
library directly, call `tok.no_padding()` before counting tokens.

## Links

- GitHub: https://github.com/sidvsukhi/artha
- Audit script: `audit_offline.py` in the repo
- Language spec: `SPEC.md` in the repo
