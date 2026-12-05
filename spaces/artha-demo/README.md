---
title: Artha Demo
emoji: 🧮
colorFrom: green
colorTo: gray
sdk: gradio
sdk_version: 6.33.0
app_file: app.py
pinned: false
license: mit
short_description: English in, Artha out, with real token counts
models:
- siddsukh/artha-1.1b-v2.2
- TinyLlama/TinyLlama-1.1B-Chat-v1.0
---

# Artha demo

Type an English request and [Artha v2.2](https://huggingface.co/siddsukh/artha-1.1b-v2.2)
writes it as Artha, a compact notation for prompts. The page shows real token
counts from the model's own tokenizer, and what the same Artha costs with a
standard tokenizer.

Runs on CPU; the first request after the Space wakes up takes longer.
Source: [github.com/sidvsukhi/artha](https://github.com/sidvsukhi/artha).
