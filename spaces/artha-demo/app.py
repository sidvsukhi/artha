"""Artha v2.2 live demo.

Type an English request; the fine-tuned model (siddsukh/artha-1.1b-v2.2)
writes it as Artha, and the page shows REAL token counts from the model's own
tokenizer, plus what the same Artha costs with a standard tokenizer.
"""
import html
import os
from functools import lru_cache

import gradio as gr
import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

REPO = os.environ.get("ARTHA_REPO", "siddsukh/artha-1.1b-v2.2")
BASE = os.environ.get("ARTHA_BASE", "TinyLlama/TinyLlama-1.1B-Chat-v1.0")
MAX_CHARS = 400

torch.set_num_threads(max(1, os.cpu_count() or 1))

# ---------------------------------------------------------------- model
tok = AutoTokenizer.from_pretrained(REPO)
std_tok = AutoTokenizer.from_pretrained(BASE)           # standard TinyLlama tokenizer, for comparison
base = AutoModelForCausalLM.from_pretrained(BASE, dtype=torch.float32)
base.resize_token_embeddings(len(tok), mean_resizing=False)
model = PeftModel.from_pretrained(base, REPO).merge_and_unload().eval()
END_ID = tok.convert_tokens_to_ids("<|end|>")


def ids(t, s):
    return t(s, add_special_tokens=False)["input_ids"]


@lru_cache(maxsize=512)
def to_artha(prompt: str) -> str:
    enc = tok(f"<|artha|>\n{prompt}\n<|compress|>\n", return_tensors="pt")
    with torch.no_grad():
        out = model.generate(**enc, max_new_tokens=64, do_sample=False,
                             eos_token_id=END_ID, pad_token_id=tok.eos_token_id)
    return tok.decode(out[0, enc["input_ids"].shape[1]:], skip_special_tokens=True).strip()


# ---------------------------------------------------------------- rendering
def chips(t, s):
    pieces = [t.decode([i]) for i in ids(t, s)]
    return "".join(f'<span class="chip">{html.escape(p.replace(" ", "·")) or "·"}</span>' for p in pieces)


def stat(num, label, cls=""):
    return f'<div class="stat"><span class="num {cls}">{num}</span><span class="lbl">{label}</span></div>'


def run(prompt):
    prompt = (prompt or "").strip()[:MAX_CHARS]
    if not prompt:
        return "", '<div class="hint">Type a request, or pick an example below.</div>'
    artha = to_artha(prompt)
    en, ar, ar_std = len(ids(tok, prompt)), len(ids(tok, artha)), len(ids(std_tok, artha))
    saved = round(100 * (en - ar) / en) if en else 0
    sign = "" if saved >= 0 else "−"
    stats = (
        '<div class="stats">'
        + stat(en, "ENGLISH TOKENS")
        + stat(ar, "ARTHA TOKENS", "green")
        + stat(f"{sign}{abs(saved)}%", "FEWER TOKENS" if saved >= 0 else "MORE TOKENS", "green" if saved > 0 else "red")
        + stat(ar_std, "SAME ARTHA, STANDARD TOKENIZER", "dim")
        + "</div>"
        '<div class="split"><span class="lbl">ARTHA, v2.2 TOKENIZER</span>'
        f'<div class="chips">{chips(tok, artha)}</div>'
        '<span class="lbl">SAME ARTHA, STANDARD TINYLLAMA TOKENIZER</span>'
        f'<div class="chips">{chips(std_tok, artha)}</div></div>'
    )
    return artha, stats


EXAMPLES = [
    "Could I get a quick rundown of this podcast episode? Three bullets is plenty",
    "Squash this bug in my TypeScript and say what went wrong",
    "Which one should I pick, Vim or Emacs? Lay it out in a table",
    "Need an email to the dev team, friendly tone, under 100 words",
    "Audit this Go service for security holes and then fix what you find",
    "If the config is broken, repair it; if not, document it",
    "Translate this into Korean, friendly tone, under 100 words",
    "explian tcp handshakes to a 5 yr old",
    "Fish out every invoice number from this email chain as a list",
    "Summarise this doc in 3 bullets and then translate it to Italian",
]

ABOUT = """
### How it works
A 1.1B model (TinyLlama + LoRA) translates English requests into **Artha**, a compact
notation for prompts: `sum[report](#3, fmt:bullets) +facts`. Its tokenizer has Artha's
symbols as single tokens (`fmt:bullets`, `sum[`, `+facts`), which is where the saving comes from.
The second row of chips shows the same Artha through a standard tokenizer, where it is
no shorter than English.

### Measured results (v2.2)
| Test | Prompts | Exact match | Tokens saved |
|---|---|---|---|
| Hand-written prompts (Test A) | 73 | 82% | 29% |
| Fresh prompts written after training (Test B) | 40 | 72.5% | 36.5% |
| Languages / code languages never seen in training | 10 | 80% | 7.5% |

Token counts are real tokenizer counts on the model's own output.

### Honest limits
- The saving only applies to a model that uses the Artha tokenizer. Sending Artha to GPT,
  Claude or another hosted model uses *their* tokenizer, where it typically saves nothing.
- It saves tokens on the **instruction**. With a long document attached, the share of
  total tokens saved is small.
- Trained on synthetic data: unusual phrasings can still come out wrong.
- An earlier version of this project reported "73% compression"; that was a word count,
  not tokens, and has been corrected.

[Model](https://huggingface.co/siddsukh/artha-1.1b-v2.2) ·
[GitHub](https://github.com/sidvsukhi/artha) ·
[Language spec](https://github.com/sidvsukhi/artha/blob/main/SPEC.md)
"""

CSS = """
html, body, gradio-app, .main, .wrap, .contain, .gradio-container {background:#080b0f !important;}
body, .gradio-container { font-family:'Share Tech Mono', ui-monospace, monospace !important;}
.gradio-container {max-width:980px !important; margin:0 auto !important;}
.gradio-container * {font-family:'Share Tech Mono', ui-monospace, monospace;}
#hdr {text-align:center; padding:18px 0 6px;}
#hdr h1 {font-family:'Orbitron', monospace; color:#4aff4a !important; letter-spacing:6px; font-size:28px; margin:0;}
#hdr p {color:#4a7a4a; font-size:13px; margin:6px 0 0; font-style:italic;}
#hdr .tag {color:#2e5a2e; font-size:11px; letter-spacing:3px;}
textarea, input {background:#0a0f0a !important; color:#a8ff78 !important; border:1px solid #1e3a1e !important;}
.block, .form {background:#0a0f0a !important; border-color:#1e3a1e !important;}
label span, .label-wrap span {color:#4a7a4a !important; letter-spacing:2px; font-size:11px !important;}
#go {background:#0a1a0a !important; color:#4aff4a !important; border:1px solid #2e5a2e !important; letter-spacing:2px;}
#go:hover {background:#1e3a1e !important;}
#artha textarea {color:#4aff4a !important; font-size:18px !important; border-left:3px solid #4aff4a !important;
                 field-sizing:content; min-height:2.2em; height:auto !important; overflow-wrap:anywhere;}
.stats {display:grid; grid-template-columns:repeat(4,1fr); gap:8px; margin:4px 0 12px;}
.stat {background:#0a0f0a; border:1px solid #1e3a1e; border-radius:4px; padding:10px 6px; text-align:center;}
.stat .num {display:block; font-family:'Orbitron', monospace !important; font-size:24px; color:#a8ff78 !important;}
.stat .num.green {color:#4aff4a !important;} .stat .num.red {color:#ff6a4a !important;} .stat .num.dim {color:#4a7a4a !important;}
#artha button {background:#0a1a0a !important; color:#4aff4a !important; border:1px solid #2e5a2e !important;}
.stat .lbl, .split .lbl {font-size:9px; color:#4a7a4a; letter-spacing:1.5px;}
.split {display:flex; flex-direction:column; gap:6px;}
.chips {display:flex; flex-wrap:wrap; gap:4px; margin-bottom:8px;}
.chip {background:#0a1a0a; border:1px solid #2e5a2e; color:#a8ff78; padding:2px 6px; border-radius:3px; font-size:13px;}
.hint {color:#4a7a4a; font-size:12px; padding:8px 0;}
.prose, .prose * {color:#8fbf8f !important;} .prose h3 {color:#4aff4a !important; letter-spacing:2px;}
.prose code {color:#a8ff78 !important; background:#0a1a0a !important;}
.prose table td, .prose table th {border-color:#1e3a1e !important; background:#0a0f0a !important;}
.prose a {color:#4aff4a !important;}
footer {display:none !important;}
.gallery-item, button.gallery-item, .gallery button, [data-testid="examples"] button {background:#0a1a0a !important; color:#a8ff78 !important; border:1px solid #2e5a2e !important;}
.gallery-item:hover, .gallery button:hover {background:#1e3a1e !important; color:#d8ffd0 !important;}
.gallery-item *, .gallery button * {color:inherit !important;}
@media (max-width:700px) {.stats {grid-template-columns:repeat(2,1fr);}}
"""

HEAD = '<link href="https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Orbitron:wght@400;700&display=swap" rel="stylesheet">'

with gr.Blocks(title="Artha — compact prompts with real token savings") as demo:
    gr.HTML('<div id="hdr"><span class="tag">⟁ ARTHA v2.2</span><h1>ARTHA</h1>'
            '<p>English in, Artha out, with real token counts.</p></div>')
    inp = gr.Textbox(label="YOUR REQUEST", placeholder="e.g. summarise this report in 3 bullets, stick to the facts",
                     lines=3, max_length=MAX_CHARS)
    go = gr.Button("❯ COMPRESS TO ARTHA", elem_id="go")
    out = gr.Textbox(label="ARTHA", elem_id="artha", interactive=False, buttons=["copy"], lines=2, max_lines=4)
    stats = gr.HTML()
    gr.Examples(EXAMPLES, inputs=inp, label="TRY ONE")
    with gr.Accordion("HOW IT WORKS · MEASURED RESULTS · LIMITS", open=False):
        gr.Markdown(ABOUT)
    go.click(run, inp, [out, stats])
    inp.submit(run, inp, [out, stats])

if __name__ == "__main__":
    to_artha("summarise this doc in 3 bullets")          # warm up so the first visitor isn't slow
    demo.queue(default_concurrency_limit=2).launch(css=CSS, head=HEAD)
