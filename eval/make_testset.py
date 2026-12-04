"""Hand-written out-of-distribution test set for Artha v2.

Categories
  paraphrase  - trained actions, wording the templates never use
  casual      - lowercase, typos, slang, missing punctuation
  new_values  - trained actions with topics/languages/tones/numbers outside the generator's lists
  unseen      - actions from SPEC.md the generator never produced (ext, cls, rank, anl, pln, ...)
  multistep   - sequences and conditionals (>>, ? :)

Reference Artha follows the generator's conventions where the action was trained
(so in-scope items are judged fairly), and SPEC.md otherwise. Arrow is ASCII '->'.
"""
import json

T = []
def add(cat, en, ar): T.append({"id": f"{cat}-{sum(t['category']==cat for t in T)+1:02d}", "category": cat, "english": en, "artha": ar})

# ---------- paraphrase: trained actions, new wording ----------
P = "paraphrase"
add(P, "Give me the key points of this article as 4 bullets", "sum[article](#4, fmt:bullets)")
add(P, "Boil this report down to 3 bullet points and stick to the facts", "sum[report](#3, fmt:bullets) +facts")
add(P, "Can you condense this essay into a 5 item numbered list, no opinions please", "sum[essay](#5, fmt:list) -opinions")
add(P, "I need a 2 point summary of this doc in markdown", "sum[doc](#2, fmt:md)")
add(P, "There's a bug somewhere in this Python script, can you sort it out and tell me what caused it", "fix[code](code:py) -> {diff+explain}")
add(P, "Debug this JavaScript for me", "fix[code](code:js) -> {diff}")
add(P, "My Rust code won't compile. Fix it and walk me through the problem", "fix[code](code:rs) -> {diff+explain}")
add(P, "Draft an email for our clients, keep it formal and under 200 words", "gen[eml](@client, tone:formal, ~200w)")
add(P, "Shoot a friendly email over to the dev team, 100 words max", "gen[eml](@dev, tone:friendly, ~100w)")
add(P, "Put together a persuasive piece on renewable energy aimed at executives, as bullet points, around 300 words", "gen[renewable energy](tone:persuasive, fmt:bullets, @exec, ~300w)")
add(P, "Help a total beginner understand blockchain, use numbered steps", "xpl[blockchain](lvl:beginner, fmt:steps)")
add(P, "Break down quantum computing for an expert audience in a table", "xpl[quantum computing](lvl:expert, fmt:table)")
add(P, "How would you describe neural networks to a five year old? Bullet points please", "xpl[neural networks](lvl:eli5, fmt:bullets)")
add(P, "What are the differences between blockchain and cybersecurity? Show me a table", "cmp[blockchain, cybersecurity] -> {table}")
add(P, "Put machine learning and neural networks side by side in a table, focus on performance", "cmp[machine learning, neural networks] -> {table} +perf")
add(P, "Turn this text into Spanish, professional tone, no more than 100 words", "tns[txt](lang:es, tone:professional) <100w")
add(P, "I need this in German, keep it casual, under 150 words", "tns[txt](lang:de, tone:casual) <150w")
add(P, "Look over this Go code and flag any security problems, ignore style issues", "rev[code](code:go) +security -style -> {report}")
add(P, "Do a code review of this TypeScript, focus on performance", "rev[code](code:ts) +perf -> {report}")
add(P, "Fix this Java code and then write documentation for it", "fix[code](code:java) >> doc[code] -> {md}")

# ---------- casual: lowercase, typos, slang ----------
C = "casual"
add(C, "summarize this article in 3 bullets pls", "sum[article](#3, fmt:bullets)")
add(C, "sumarise this report in 3 bulet points, focus on key facts", "sum[report](#3, fmt:bullets) +facts")
add(C, "tldr this blog post, 2 bullets", "sum[blog post](#2, fmt:bullets)")
add(C, "fix my python code its broken lol, and explain whats wrong", "fix[code](code:py) -> {diff+explain}")
add(C, "pls fix the bug in this javscript code", "fix[code](code:js) -> {diff}")
add(C, "write a formal emial to a client, under 150 words", "gen[eml](@client, tone:formal, ~150w)")
add(C, "explain machine learning like im 5, bullet points", "xpl[machine learning](lvl:eli5, fmt:bullets)")
add(C, "eli5 blockchain in numbered steps", "xpl[blockchain](lvl:eli5, fmt:steps)")
add(C, "react vs vue?? table pls", "cmp[react, vue] -> {table}")
add(C, "translate this to french, keep it formal, under 150 words thx", "tns[txt](lang:fr, tone:formal) <150w")
add(C, "review this python code, focus on security, no style stuff", "rev[code](code:py) +security -style -> {report}")
add(C, "PLEASE SUMMARISE THIS DOC IN 3 BULLET POINTS", "sum[doc](#3, fmt:bullets)")

# ---------- new_values: trained actions, unseen fillers ----------
N = "new_values"
add(N, "Please summarise this research paper in 7 bullet points", "sum[research paper](#7, fmt:bullets)")
add(N, "Summarise this meeting transcript in 3 bullet points, focus on action items", "sum[meeting transcript](#3, fmt:bullets) +action_items")
add(N, "Fix the bug in this C++ code and explain what was wrong", "fix[code](code:cpp) -> {diff+explain}")
add(N, "Fix the bug in this Bash script", "fix[code](code:sh) -> {diff}")
add(N, "Write an empathetic email to students, under 120 words", "gen[eml](@student, tone:empathetic, ~120w)")
add(N, "Write a humorous email to the general public, under 80 words", "gen[eml](@public, tone:humorous, ~80w)")
add(N, "Write a formal piece about remote work for managers, format as a table, under 250 words", "gen[remote work](tone:formal, fmt:table, @mgr, ~250w)")
add(N, "Explain photosynthesis to a beginner using bullet points", "xpl[photosynthesis](lvl:beginner, fmt:bullets)")
add(N, "Explain Kubernetes to an expert using a table", "xpl[Kubernetes](lvl:expert, fmt:table)")
add(N, "Explain inflation to a 10 year old in simple language", "xpl[inflation](lvl:10yr)")
add(N, "Compare Python and Rust, format as table, focus on performance", "cmp[Python, Rust] -> {table} +perf")
add(N, "Compare PostgreSQL and MongoDB, format as bullet points", "cmp[PostgreSQL, MongoDB] -> {bullets}")
add(N, "Translate this text to Portuguese, keep it friendly, under 100 words", "tns[txt](lang:pt, tone:friendly) <100w")
add(N, "Translate this text to Arabic, keep it formal, under 200 words", "tns[txt](lang:ar, tone:formal) <200w")
add(N, "Review this C++ code, focus on performance, exclude style issues", "rev[code](code:cpp) +perf -style -> {report}")

# ---------- unseen: SPEC actions never generated in training ----------
U = "unseen"
add(U, "Extract all the email addresses from this text as JSON", "ext[txt] +emails -> {json}")
add(U, "Pull the key dates out of this document into a table", "ext[doc] +dates -> {table}")
add(U, "Classify these customer reviews as positive, negative or neutral", "cls[txt] +sentiment -> {table}")
add(U, "Rank these features by priority", "rank[features] +priority -> {list}")
add(U, "Analyse this sales data and give me a JSON summary", "anl[data] -> {json+summary}")
add(U, "Analyse this CSV, group by region, output JSON", "anl[csv] >> agg(by:region) -> {json}")
add(U, "Plan a 3 month roadmap for a SaaS product for executives, as an outline", "pln[roadmap](#3m, @exec, fmt:outline)")
add(U, "Write unit tests for this Python code", "test[code](code:py) -> {code}")
add(U, "Optimise this SQL query for performance", "opt[sql] +perf")
add(U, "Shorten this paragraph to under 50 words", "cut[txt] <50w")
add(U, "Rewrite this paragraph in a more professional tone", "ref[txt](tone:professional)")
add(U, "Convert this CSV to JSON", "cnv[csv](fmt:json)")
add(U, "List the pros and cons of remote work in a table", "pro[remote work] -> {table}")
add(U, "Estimate how long this project will take", "est[project] -> {summary}")
add(U, "Check this code for security vulnerabilities", "sec[code] -> {report}")
add(U, "Score this essay out of 10", "scr[essay] -> {score}")
add(U, "Validate this JSON against the schema", "val[json, schema] -> {bool}")
add(U, "Refactor this JavaScript code", "rfct[code](code:js)")

# ---------- multistep: sequences and conditionals ----------
M = "multistep"
add(M, "Summarise this doc in 3 bullets and then translate it to French", "sum[doc](#3, fmt:bullets) >> tns(lang:fr)")
add(M, "Fix this Python code, then document it", "fix[code](code:py) >> doc[code] -> {md}")
add(M, "Write tests for this code, then document it", "test[code] >> doc[code] -> {md}")
add(M, "If this code has errors fix them, otherwise document it", "val[code] ? fix[code] : doc[code]")
add(M, "Review this Go code for security, then fix the issues", "rev[code](code:go) +security >> fix[code]")
add(M, "Summarise this report in 3 bullet points, then write a formal email about it to executives", "sum[report](#3, fmt:bullets) >> gen[eml](@exec, tone:formal)")
add(M, "Translate this text to Spanish then summarise it in 2 bullet points", "tns[txt](lang:es) >> sum[txt](#2, fmt:bullets)")
add(M, "Explain recursion to a beginner and then compare it with iteration in a table", "xpl[recursion](lvl:beginner) >> cmp[recursion, iteration] -> {table}")

json.dump(T, open("ood_testset.json", "w"), indent=1, ensure_ascii=False)
from collections import Counter
print(len(T), Counter(t["category"] for t in T))
