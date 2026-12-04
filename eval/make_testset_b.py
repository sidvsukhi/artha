"""Test set B (fresh) + held-out-values set for Artha v2.1.

Written after the v2.1 generator, with wording deliberately unlike its templates,
so it measures generalisation beyond what the first OOD test (which guided v2.1's
design) can show. Held-out values use languages / code languages / ages that the
v2.1 generator never produces.
"""
import json
T = []
def add(cat, en, ar): T.append({"id": f"{cat}-{sum(t['category']==cat for t in T)+1:02d}", "category": cat, "english": en, "artha": ar})

B = "fresh"
add(B, "Could I get a quick rundown of this podcast episode? Three bullets is plenty", "sum[podcast episode](#3, fmt:bullets)")
add(B, "What's this whitepaper actually saying? Keep it to 4 points", "sum[whitepaper](#4)")
add(B, "I don't have time to read this thread, give me the short version as a numbered list", "sum[thread](fmt:list)")
add(B, "Squash this bug in my TypeScript and say what went wrong", "fix[code](code:ts) -> {diff+explain}")
add(B, "Something's off with this Go handler, patch it up", "fix[code](code:go) -> {diff}")
add(B, "Need an email to our investors, assertive tone, nothing longer than 120 words", "gen[eml](@exec, tone:assertive, ~120w)")
add(B, "Ping the engineers with a friendly heads up email", "gen[eml](@dev, tone:friendly)")
add(B, "Make sense of zero knowledge proofs for me like I'm a beginner", "xpl[zero knowledge proofs](lvl:beginner)")
add(B, "I'm a 12 year old, what's a stock split?", "xpl[stock split](lvl:12yr)")
add(B, "Which one should I pick, Vim or Emacs? Lay it out in a table", "cmp[Vim, Emacs] -> {table}")
add(B, "Pit Postgres against DynamoDB on cost, bullet points", "cmp[Postgres, DynamoDB] -> {bullets} +costs")
add(B, "Can this be in Japanese? Polite and professional please", "tns[txt](lang:ja, tone:professional)")
add(B, "Hindi version of this, casual, max 80 words", "tns[txt](lang:hi, tone:casual) <80w")
add(B, "Give my Java pull request a once-over for security, don't nitpick formatting", "rev[code](code:java) +security -formatting -> {report}")
add(B, "Fish out every invoice number from this email chain as a list", "ext[txt] +invoice_numbers -> {list}")
add(B, "Sort these bug reports into buckets by severity", "cls[txt] +severity -> {table}")
add(B, "Which of these marketing channels should we invest in first? Order them by ROI", "rank[channels] +roi -> {list}")
add(B, "Crunch the numbers in this spreadsheet and break it down per quarter", "anl[data] >> agg(by:quarter)")
add(B, "Map out a 2 week onboarding plan for new hires as numbered steps", "pln[onboarding plan](#2w, fmt:steps)")
add(B, "Write pytest cases for this Python function", "test[code](code:py) -> {code}")
add(B, "This query takes 30 seconds, make it faster", "opt[sql] +perf")
add(B, "This intro is way too long, get it under 40 words", "cut[txt] <40w")
add(B, "Make this cover letter sound less stiff, more friendly", "ref[txt](tone:friendly)")
add(B, "Turn this YAML into JSON", "cnv[data](fmt:json)")
add(B, "Good and bad sides of working at a startup, as bullets", "pro[working at a startup] -> {bullets}")
add(B, "Roughly how many hours will building this dashboard take?", "est[dashboard] -> {summary}")
add(B, "Is this PHP login form vulnerable to anything?", "sec[code](code:php) -> {report}")
add(B, "Out of 10, how good is this logo concept?", "scr[logo concept](#10) -> {score}")
add(B, "Does this payload match our OpenAPI spec?", "val[json, spec] -> {bool}")
add(B, "This Rust module is a mess, clean it up", "rfct[code](code:rs)")
add(B, "Recap this lecture in 3 bullets and then turn that into Spanish", "sum[lecture](#3, fmt:bullets) >> tns(lang:es)")
add(B, "Patch this Python script, then add tests", "fix[code](code:py) >> test[code] -> {code}")
add(B, "Audit this Go service for security holes and then fix what you find", "sec[code](code:go) >> fix[code]")
add(B, "If the config is broken, repair it; if not, document it", "val[data] ? fix[data] : doc[data]")
add(B, "summarize ths changelog in 2 bulet points", "sum[changelog](#2, fmt:bullets)")
add(B, "explian tcp handshakes to a 5 yr old", "xpl[tcp handshakes](lvl:eli5)")
add(B, "fix my sql its not working", "fix[code](code:sql) -> {diff}")
add(B, "write an email 2 the board, formal, short", "gen[eml](@exec, tone:formal)")
add(B, "kotlin vs swift for mobile?? bullets", "cmp[kotlin, swift] -> {bullets}")
add(B, "TRANSLATE THIS INTO FRENCH, FORMAL", "tns[txt](lang:fr, tone:formal)")

H = "held_out_values"
add(H, "Translate this text to Italian, keep it formal", "tns[txt](lang:it, tone:formal)")
add(H, "Translate this into Korean, friendly tone, under 100 words", "tns[txt](lang:ko, tone:friendly) <100w")
add(H, "Put this in Russian", "tns[txt](lang:ru)")
add(H, "Fix the bug in this Ruby code and explain what was wrong", "fix[code](code:rb) -> {diff+explain}")
add(H, "Review this Kotlin code, focus on performance", "rev[code](code:kt) +perf -> {report}")
add(H, "Write unit tests for this PHP code", "test[code](code:php) -> {code}")
add(H, "Refactor this Ruby class", "rfct[code](code:rb)")
add(H, "Explain gravity to a 10 year old", "xpl[gravity](lvl:10yr)")
add(H, "Debug this Kotlin function", "fix[code](code:kt) -> {diff}")
add(H, "Summarise this doc in 3 bullets and then translate it to Italian", "sum[doc](#3, fmt:bullets) >> tns(lang:it)")

json.dump(T, open("ood_testset_b.json", "w"), indent=1, ensure_ascii=False)
from collections import Counter
print(len(T), Counter(t["category"] for t in T))
