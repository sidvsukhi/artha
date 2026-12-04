"""Artha v2.2 corpus generator (v2.1 + long-tail values written as prefix + value).

Fixes the four failure modes found in the out-of-distribution test of v2:
  1. Action tied to one verb      -> many verb phrasings per action
  2. Values memorised, not ruled  -> full SPEC.md value lists (languages, code, tones, levels, audiences, formats)
  3. Spec actions never trained   -> generators for ~40 actions
  4. Multi-step broken            -> composed sequences (>>) and conditionals (? :)
Plus casual noise (lowercase, typos, "pls"), and optional slots so the model
learns to omit what the English doesn't ask for.

Held out on purpose (never generated), to test rule generalisation:
  languages Italian / Korean / Russian, code Ruby / Kotlin / PHP,
  and every topic / document noun used in eval/ood_testset.json.
"""
import random, re

# ---------------------------------------------------------------- values
LANGS = [("English","en"),("French","fr"),("Spanish","es"),("German","de"),("Hindi","hi"),
         ("Chinese","zh"),("Mandarin","zh"),("Arabic","ar"),("Portuguese","pt"),("Japanese","ja")]
# v2.2: long-tail languages. Their tags are NOT single tokens, so the model must
# learn 'lang:' + ISO code as a rule. Italian/Korean/Russian stay held out.
LANGS_TAIL = [("Swedish","sv"),("Turkish","tr"),("Dutch","nl"),("Polish","pl"),("Vietnamese","vi"),("Thai","th"),
              ("Greek","el"),("Hebrew","he"),("Indonesian","id"),("Ukrainian","uk"),("Czech","cs"),("Danish","da"),
              ("Finnish","fi"),("Norwegian","no"),("Romanian","ro"),("Hungarian","hu"),("Malay","ms"),("Bengali","bn"),
              ("Tamil","ta"),("Urdu","ur"),("Persian","fa"),("Swahili","sw"),("Tagalog","tl"),("Catalan","ca"),("Punjabi","pa")]
LANGS = LANGS * 3 + LANGS_TAIL          # common values ~55%, long tail ~45%
CODE = [("Python","py"),("python","py"),("JavaScript","js"),("JS","js"),("TypeScript","ts"),("Rust","rs"),
        ("Go","go"),("Golang","go"),("Java","java"),("C++","cpp"),("cpp","cpp"),("SQL","sql"),
        ("Bash","sh"),("shell","sh")]
# v2.2: long-tail code languages (file-extension convention, not single tokens).
# Ruby/Kotlin/PHP stay held out; Swift is left out because Test B mentions it.
CODE_TAIL = [("C#","cs"),("Scala","scala"),("Perl","pl"),("R","r"),("Dart","dart"),("Elixir","ex"),("Haskell","hs"),
             ("Lua","lua"),("Julia","jl"),("Clojure","clj"),("Zig","zig"),("OCaml","ml"),("MATLAB","m"),
             ("Objective-C","m"),("Groovy","groovy"),("F#","fs"),("Erlang","erl"),("Fortran","f90"),("COBOL","cbl"),
             ("PowerShell","ps1"),("Solidity","sol"),("Nim","nim"),("Crystal","cr")]
CODE = CODE * 3 + CODE_TAIL
CODE_NOUNS = ["code","script","function","program","snippet","module","class"]
TONES = [("formal","formal"),("casual","casual"),("relaxed","casual"),("professional","professional"),
         ("friendly","friendly"),("warm","friendly"),("assertive","assertive"),("firm","assertive"),
         ("empathetic","empathetic"),("compassionate","empathetic"),("humorous","humorous"),("funny","humorous"),
         ("academic","academic"),("scholarly","academic"),("persuasive","persuasive"),("convincing","persuasive"),
         ("neutral","neutral"),("objective","neutral")]
LEVELS = [("a 5 year old","eli5"),("a five year old","eli5"),("a kid","eli5"),("a child","eli5"),
          ("a beginner","beginner"),("a complete newbie","beginner"),("someone new to it","beginner"),
          ("an intermediate","mid"),("someone with some background","mid"),
          ("an expert","expert"),("a specialist","expert"),("an advanced reader","advanced"),
          ("a layperson","simple"),("someone non-technical","simple")]
AGE_LEVELS = [6,7,8,9,11,12,13,14,15,16]          # "a N year old" -> lvl:Nyr   (10 is held out)
AUD = [("developers","dev"),("the dev team","dev"),("engineers","dev"),("managers","mgr"),("my manager","mgr"),
       ("leadership","exec"),("executives","exec"),("the board","exec"),("the CEO","exec"),
       ("clients","client"),("a client","client"),("our customers","client"),
       ("students","student"),("my class","student"),("the general public","public"),("everyone","public"),
       ("a non-technical audience","public"),("domain experts","expert"),("researchers","expert")]
FMTS = [("bullet points","bullets"),("bullets","bullets"),("a bulleted list","bullets"),
        ("a numbered list","list"),("a list","list"),("a table","table"),("a grid","table"),
        ("JSON","json"),("markdown","md"),("HTML","html"),("CSV","csv"),("numbered steps","steps"),
        ("step by step","steps"),("a one liner","tldr"),("a single sentence","tldr"),
        ("Q&A format","qa"),("a dialogue","dialog"),("a code block","code"),("an outline","outline")]
FMT_SHORT = [f for f in FMTS if f[1] in ("bullets","list","table","json","md","steps","outline")]
OUTS = {"bullets":"bullets","list":"list","table":"table","json":"json","md":"md","steps":"steps","outline":"outline"}

POS = [("focus on key facts","+facts"),("stick to the facts","+facts"),("focus on the data","+data"),
       ("focus on performance","+perf"),("with a focus on speed","+perf"),("include examples","+examples"),
       ("give examples","+examples"),("emphasise security","+security"),("prioritise clarity","+clarity"),
       ("highlight the risks","+risks"),("include the numbers","+numbers"),("mention the costs","+costs"),
       ("focus on the main takeaways","+takeaways"),("note the deadlines","+deadlines")]
NEG = [("ignore opinions","-opinions"),("no opinions","-opinions"),("avoid jargon","-jargon"),("no jargon","-jargon"),
       ("no fluff","-fluff"),("skip the fluff","-fluff"),("without passive voice","-passive"),
       ("ignore style issues","-style"),("don't worry about style","-style"),("skip formatting nits","-formatting"),
       ("no emojis","-emojis"),("leave out the history","-history")]

TOPICS = ["machine learning","climate change","quantum computing","blockchain","neural networks","the stock market",
          "renewable energy","cybersecurity","product roadmap","customer feedback","API design","cloud computing",
          "supply chains","electric vehicles","gene editing","the immune system","black holes","compound interest",
          "microservices","data privacy","social media marketing","the French Revolution","plate tectonics",
          "vaccines","large language models","container orchestration","agile methodology","nuclear fusion",
          "the water cycle","game theory","index funds","DNS","TCP/IP","encryption","version control",
          "load balancing","the Roman Empire","volcanoes","solar panels","mortgages","sleep science",
          "the housing market","open source licensing","edge computing","5G networks","CRISPR","dark matter",
          "behavioural economics","UX research","technical debt","the Cold War","coral reefs","jazz history"]
PAIRS = [("Java","Scala"),("AWS","Azure"),("Django","Flask"),("SQL","NoSQL"),("iOS","Android"),("Mac","Windows"),
         ("Angular","Svelte"),("TCP","UDP"),("REST","GraphQL"),("Docker","virtual machines"),("Excel","Google Sheets"),
         ("renting","buying"),("stocks","bonds"),("solar","wind power"),("Spotify","Apple Music"),
         ("monoliths","microservices"),("Redis","Memcached"),("Figma","Sketch"),("Slack","Teams"),
         ("unit tests","integration tests"),("Scrum","Kanban"),("MySQL","SQLite"),("Node.js","Deno"),
         ("Terraform","Pulumi"),("C","Assembly"),("Linux","FreeBSD"),("Zoom","Google Meet")]
DOCS = ["doc","document","article","report","essay","blog post","readme","white paper","news story",
        "chapter","lecture notes","email thread","press release","case study","podcast transcript",
        "product spec","memo","thesis","policy document","newsletter"]

# ---------------------------------------------------------------- helpers
r = random.choice
def maybe(p=0.5): return random.random() < p
FILL = ["", "", "", "Please ", "Could you ", "Can you ", "I want you to ", "Help me ", "Kindly ", "I'd like you to ",
        "Would you ", "I need you to ", "Quick one: ", "Hey, ", "Go ahead and "]
def fill(): return r(FILL)
def join_mods(*mods):
    mods = [m for m in mods if m]
    return f"({', '.join(mods)})" if mods else ""
def tail(*parts): return "".join(f" {p}" for p in parts if p)
def cap(s): return s[0].upper() + s[1:] if s else s

def constraints(pp=0.35, pn=0.3):
    en, ar = [], []
    if maybe(pp): e, a = r(POS); en.append(e); ar.append(a)
    if maybe(pn): e, a = r(NEG); en.append(e); ar.append(a)
    return en, ar

def level():
    if maybe(0.2):
        n = r(AGE_LEVELS); return f"a {n} year old", f"lvl:{n}yr"
    e, a = r(LEVELS); return e, f"lvl:{a}"

# ---------------------------------------------------------------- trained actions, many verbs
SUM_VERBS = ["summarise {d}", "summarize {d}", "sum up {d}", "give me the main points of {d}",
             "boil {d} down", "condense {d}", "tldr {d}", "recap {d}", "distill {d}",
             "what are the key takeaways from {d}", "pull together a summary of {d}", "digest {d} for me",
             "give me the gist of {d}", "break down the highlights of {d}"]
def gen_sum():
    d = r(DOCS); verb = r(SUM_VERBS).format(d=f"this {d}")
    n = r([2,3,4,5,6,8,10]); fe, fa = r(FMT_SHORT)
    mods, en = [], f"{fill()}{verb}"
    if maybe(0.8):
        en += r([f" in {n} {fe}" if fe in ("bullets","bullet points") else f" into {n} items as {fe}",
                 f" to {n} {fe}" if fe in ("bullets","bullet points") else f", {n} points, as {fe}"])
        mods = [f"#{n}", f"fmt:{fa}"]
    elif maybe(0.4):
        en += f" as {fe}"; mods = [f"fmt:{fa}"]
    ce, ca = constraints()
    for c in ce: en += f", {c}"
    return en, f"sum[{d}]{join_mods(*mods)}" + tail(*ca)

FIX_VERBS = ["fix the bug in this {l} {c}", "debug this {l} {c}", "fix this {l} {c}", "this {l} {c} is broken, fix it",
             "repair this {l} {c}", "correct the errors in this {l} {c}", "sort out the bug in this {l} {c}",
             "my {l} {c} throws an error, fix it", "find and fix the problem in this {l} {c}",
             "this {l} {c} doesn't work, can you fix it"]
EXPLAIN = [" and explain what was wrong", " and tell me what caused it", ", then explain the issue",
           " and walk me through the bug", " and explain the fix"]
def code_pick():
    """('Python', '(code:py)') or ('', '') when the prompt names no language."""
    if maybe(0.2): return "", ""
    le, la = r(CODE); return le, f"(code:{la})"
def cphrase(t, l, c): return re.sub(r"\s+", " ", t.format(l=l, c=c))

def gen_fix(explain_ok=True):
    le, lm = code_pick(); c = r(CODE_NOUNS); en = fill() + cphrase(r(FIX_VERBS), le, c)
    if explain_ok and maybe(0.55): en += r(EXPLAIN); out = "{diff+explain}"
    else: out = "{diff}"
    return en, f"fix[code]{lm} -> {out}"

GEN_VERBS = ["write a {t} piece about {x}", "draft a {t} article on {x}", "create {t} content about {x}",
             "put together a {t} write-up on {x}", "produce a {t} explainer about {x}", "compose a {t} post on {x}"]
def gen_gen():
    x = r(TOPICS); te, ta = r(TONES); en = fill() + r(GEN_VERBS).format(t=te, x=x)
    mods = [f"tone:{ta}"]
    if maybe(0.6): fe, fa = r(FMTS); en += f", format as {fe}"; mods.append(f"fmt:{fa}")
    if maybe(0.6): ae, aa = r(AUD); en += f" for {ae}"; mods.append(f"@{aa}")
    if maybe(0.6): w = r([80,100,150,200,250,300,400,500]); en += r([f", under {w} words", f", around {w} words", f", max {w} words"]); mods.append(f"~{w}w")
    return en, f"gen[{x}]{join_mods(*mods)}"

EML_VERBS = ["write a {t} email to {a}", "draft a {t} email for {a}", "send {a} a {t} email",
             "compose a {t} email to {a}", "shoot a {t} email over to {a}", "write {a} a {t} note by email"]
def gen_eml():
    ae, aa = r(AUD); te, ta = r(TONES); en = fill() + r(EML_VERBS).format(t=te, a=ae)
    mods = [f"@{aa}", f"tone:{ta}"]
    if maybe(0.4): en += r([" about the project delay"," about the launch"," about the new pricing"," about next week's meeting"])
    if maybe(0.7): w = r([50,80,100,120,150,200,250]); en += r([f", under {w} words", f", {w} words max", f", keep it under {w} words"]); mods.append(f"~{w}w")
    return en, f"gen[eml]{join_mods(*mods)}"

XPL_VERBS = ["explain {x} to {l}", "describe {x} for {l}", "help {l} understand {x}", "break down {x} for {l}",
             "teach {l} about {x}", "walk {l} through {x}", "how would you explain {x} to {l}"]
def gen_xpl():
    x = r(TOPICS); mods = []
    if maybe(0.8):
        le, la = level(); en = fill() + r(XPL_VERBS).format(x=x, l=le); mods.append(la)
    else:
        en = fill() + r(["explain {x}", "describe {x}", "what is {x}", "tell me about {x}"]).format(x=x)
    if maybe(0.65): fe, fa = r(FMTS); en += r([f" using {fe}", f", as {fe}", f" in {fe}"]); mods.append(f"fmt:{fa}")
    if maybe(0.15):
        # eli5 shorthand
        en = fill() + f"eli5 {x}"; mods = ["lvl:eli5"] + [m for m in mods if m.startswith("fmt")]
        if any(m.startswith("fmt") for m in mods): en += f" in {[f for f in FMTS if 'fmt:'+f[1] in mods][0][0]}"
    return en, f"xpl[{x}]{join_mods(*mods)}"

CMP_VERBS = ["compare {a} and {b}", "{a} vs {b}", "{a} versus {b}", "put {a} and {b} side by side",
             "what are the differences between {a} and {b}", "contrast {a} with {b}", "how does {a} stack up against {b}",
             "{a} or {b}, which is better", "weigh {a} against {b}"]
def gen_cmp():
    a, b = r(PAIRS) if maybe(0.7) else random.sample(TOPICS, 2)
    en = fill() + r(CMP_VERBS).format(a=a, b=b); ar = f"cmp[{a}, {b}]"
    if maybe(0.75): fe, fa = r(FMT_SHORT); en += r([f", format as {fe}", f" in {fe}", f", show me {fe}"]); ar += f" -> {{{OUTS[fa]}}}"
    ce, ca = constraints(0.35, 0.1)
    for c in ce: en += f", {c}"
    return en, ar + tail(*ca)

TNS_VERBS = ["translate this text to {l}", "translate this into {l}", "put this in {l}", "turn this text into {l}",
             "convert this to {l}", "I need this in {l}", "render this in {l}"]
def gen_tns():
    le, la = r(LANGS); en = fill() + r(TNS_VERBS).format(l=le); mods = [f"lang:{la}"]; ar_tail = ""
    if maybe(0.6): te, ta = r(TONES); en += r([f", keep it {te}", f", {te} tone", f" with a {te} tone"]); mods.append(f"tone:{ta}")
    if maybe(0.5): w = r([50,100,150,200,300]); en += r([f", under {w} words", f", no more than {w} words"]); ar_tail = f" <{w}w"
    return en, f"tns[txt]{join_mods(*mods)}{ar_tail}"

REV_VERBS = ["review this {l} {c}", "do a code review of this {l} {c}", "look over this {l} {c}",
             "check this {l} {c}", "critique this {l} {c}", "go through this {l} {c} and give feedback"]
def gen_rev():
    le, lm = code_pick(); c = r(CODE_NOUNS); en = fill() + cphrase(r(REV_VERBS), le, c)
    cons = []
    if maybe(0.8): e, a = r([p for p in POS if p[1] in ("+security","+perf","+clarity","+examples")]); en += f", {e}"; cons.append(a)
    if maybe(0.5): e, a = r([n for n in NEG if n[1] in ("-style","-formatting","-jargon")]); en += f", {e}"; cons.append(a)
    return en, f"rev[code]{lm}" + tail(*cons) + " -> {report}"

# ---------------------------------------------------------------- spec actions (new in v2.1)
TXT_NOUNS = ["text","paragraph","passage","comments","messages","transcript","notes","feedback","tweets","reviews"]
DATA_NOUNS = [("data","data"),("dataset","data"),("spreadsheet data","data"),("survey results","data"),
              ("CSV","csv"),("CSV file","csv"),("JSON","json"),("JSON file","json"),("log file","log"),("logs","log"),
              ("PDF","pdf"),("SQL query","sql")]
EXT_THINGS = [("names","names"),("phone numbers","phone_numbers"),("URLs","urls"),("action items","action_items"),
              ("company names","companies"),("prices","prices"),("addresses","addresses"),("keywords","keywords"),
              ("error codes","error_codes"),("deadlines","deadlines")]
def gen_ext():
    src = r([("this text","txt"),("this paragraph","txt"),("these notes","txt"),("this doc","doc"),("this PDF","pdf"),
             ("this log file","log"),("this webpage","url"),("this email","txt"),("this contract","doc")])
    te, ta = r(EXT_THINGS)
    en = fill() + r(["extract the {t} from {s}","pull out all {t} in {s}","find every {t} in {s}","get the {t} from {s}",
                     "list all the {t} mentioned in {s}","grab the {t} out of {s}"]).format(t=te, s=src[0])
    ar = f"ext[{src[1]}] +{ta}"
    if maybe(0.7): fe, fa = r([f for f in FMT_SHORT if f[1] in ("json","table","list","bullets")]); en += r([f" as {fe}", f", output {fe}", f" into {fe}"]); ar += f" -> {{{OUTS[fa]}}}"
    return en, ar

def gen_cls():
    crit = r([("by topic","topic"),("by urgency","urgency"),("as spam or not spam","spam"),("by sentiment","sentiment"),
              ("as bug, feature or question","type"),("by department","department"),("by priority","priority")])
    src = r(["these support tickets","these emails","these messages","these comments","these survey answers","these tweets"])
    en = fill() + r(["classify {s} {c}","categorise {s} {c}","sort {s} {c}","label {s} {c}","bucket {s} {c}"]).format(s=src, c=crit[0])
    return en, f"cls[txt] +{crit[1]} -> {{table}}"

def gen_rank():
    items = r(["these ideas","these candidates","these options","these tasks","these bugs","these vendors","these projects","these tools"])
    crit = r([("by impact","impact"),("by cost","cost"),("by urgency","urgency"),("by effort","effort"),("from best to worst","quality"),("by risk","risk")])
    noun = items.split()[1]
    en = fill() + r(["rank {i} {c}","order {i} {c}","prioritise {i} {c}","sort {i} {c}","put {i} in order {c}"]).format(i=items, c=crit[0])
    return en, f"rank[{noun}] +{crit[1]} -> {{list}}"

def gen_anl():
    de, da = r([d for d in DATA_NOUNS if d[1] in ("data","csv","json","log")])
    en = fill() + r(["analyse this {d}","analyze this {d}","examine this {d}","dig into this {d}","look for patterns in this {d}"]).format(d=de)
    ar = f"anl[{da}]"
    if maybe(0.35):
        by = r(["region","month","product","customer","category","country","team"])
        en += r([f", group by {by}", f" and group it by {by}", f", broken down by {by}"]); ar += f" >> agg(by:{by})"
    if maybe(0.7):
        out = r([("a JSON summary","json+summary"),("JSON","json"),("a table","table"),("a short report","report"),("a summary","summary")])
        en += r([f", give me {out[0]}", f", output {out[0]}", f" and return {out[0]}"]); ar += f" -> {{{out[1]}}}"
    return en, ar

def gen_pln():
    thing = r(["launch plan","marketing plan","study plan","migration plan","hiring plan","sprint plan","release plan"])
    n, unit, ue = r([1,2,3,4,6,12]), *r([("m","month"),("w","week"),("q","quarter")])
    en = fill() + r(["plan a {n} {u} {t}","create a {n} {u} {t}","put together a {n} {u} {t}","outline a {n} {u} {t}"]).format(n=n, u=ue, t=thing)
    mods = [f"#{n}{unit}"]
    if maybe(0.6): ae, aa = r(AUD); en += f" for {ae}"; mods.append(f"@{aa}")
    if maybe(0.6): fe, fa = r([f for f in FMTS if f[1] in ("outline","table","steps","list","bullets")]); en += f", as {fe}"; mods.append(f"fmt:{fa}")
    return en, f"pln[{thing}]{join_mods(*mods)}"

def gen_test():
    le, lm = code_pick(); c = r(CODE_NOUNS)
    en = fill() + cphrase(r(["write unit tests for this {l} {c}","add tests to this {l} {c}","create test cases for this {l} {c}",
                     "generate tests for this {l} {c}","cover this {l} {c} with tests"]), le, c)
    return en, f"test[code]{lm} -> {{code}}"

def gen_opt():
    src = r([("this SQL query","sql"),("this function","code"),("this query","sql"),("this page load","code"),("this algorithm","code"),("this landing page copy","txt")])
    goal = r([("for performance","perf"),("for speed","perf"),("for readability","clarity"),("for memory use","memory"),("for conversions","conversions")])
    en = fill() + r(["optimise {s} {g}","optimize {s} {g}","improve {s} {g}","tune {s} {g}","speed up {s}"]).format(s=src[0], g=goal[0])
    if en.endswith(src[0]): goal = ("", "perf")
    return en, f"opt[{src[1]}] +{goal[1]}"

def gen_cut():
    src = r(["this paragraph","this text","this intro","this bio","this description","this message"])
    w = r([20,30,40,50,60,75,100,150])
    en = fill() + r(["shorten {s} to under {w} words","trim {s} down to {w} words","cut {s} to less than {w} words",
                     "condense {s} to under {w} words","make {s} shorter, under {w} words"]).format(s=src, w=w)
    return en, f"cut[txt] <{w}w"

def gen_ref():
    src = r(["this paragraph","this text","this sentence","this email","this intro","this bio"])
    te, ta = r(TONES)
    en = fill() + r(["rewrite {s} in a {t} tone","rephrase {s} to sound more {t}","reword {s} so it's {t}",
                     "make {s} sound {t}","redo {s} with a {t} voice"]).format(s=src, t=te)
    return en, f"ref[txt](tone:{ta})"

def gen_cnv():
    src = r([("CSV","csv"),("JSON","json"),("this table","data"),("this XML","data"),("this YAML","data"),("this markdown","txt")])
    tgt = r([("JSON","json"),("CSV","csv"),("markdown","md"),("HTML","html"),("a table","table")])
    if src[1] == tgt[1] or tgt[0].split()[-1].lower() in src[0].lower(): tgt = ("HTML","html") if "html" not in src[0].lower() else ("JSON","json")
    en = fill() + r(["convert {s} to {t}","turn {s} into {t}","change {s} to {t}","transform {s} into {t}"]).format(s=src[0] if src[0].startswith("this") else f"this {src[0]}", t=tgt[0])
    return en, f"cnv[{src[1]}](fmt:{tgt[1]})"

def gen_pro():
    x = r(TOPICS + [p[0] for p in PAIRS])
    en = fill() + r(["list the pros and cons of {x}","what are the pros and cons of {x}","give me the advantages and disadvantages of {x}",
                     "weigh up the upsides and downsides of {x}"]).format(x=x)
    ar = f"pro[{x}]"
    if maybe(0.6): fe, fa = r([f for f in FMT_SHORT if f[1] in ("table","bullets","list")]); en += f" in {fe}"; ar += f" -> {{{OUTS[fa]}}}"
    return en, ar

def gen_est():
    x = r([("how long this migration will take","migration"),("the cost of this feature","feature"),("how much effort this task needs","task"),
           ("the timeline for this release","release"),("the budget for this campaign","campaign"),("how many users we'll have next year","users")])
    en = fill() + r(["estimate {x}","give me a rough estimate of {x}","approximate {x}","ballpark {x}"]).format(x=x[0])
    return en, f"est[{x[1]}] -> {{summary}}"

def gen_sec():
    le, lm = code_pick(); c = r(CODE_NOUNS)
    en = fill() + cphrase(r(["check this {l} {c} for security vulnerabilities","audit this {l} {c} for security holes",
                     "find security issues in this {l} {c}","is this {l} {c} secure? find vulnerabilities","scan this {l} {c} for exploits"]), le, c)
    return en, f"sec[code]{lm} -> {{report}}"

def gen_scr():
    x = r(["cover letter","pitch","resume","design","answer","blog post","headline","proposal","story"])
    n = r([5,10,100])
    en = fill() + r(["score this {x} out of {n}","rate this {x} from 1 to {n}","grade this {x} out of {n}","give this {x} a score out of {n}"]).format(x=x, n=n)
    return en, f"scr[{x}](#{n}) -> {{score}}"

def gen_val():
    pair = r([("this YAML", "data", "the config spec", "spec"), ("this API response", "json", "the contract", "contract"),
              ("this form input", "txt", "the rules", "rules"), ("this XML", "data", "the schema", "schema"), ("this CSV", "csv", "the template", "template")])
    en = fill() + r(["validate {a} against {b}","check {a} against {b}","verify {a} matches {b}","does {a} conform to {b}?"]).format(a=pair[0], b=pair[2])
    return en, f"val[{pair[1]}, {pair[3]}] -> {{bool}}"

def gen_rfct():
    le, lm = code_pick(); c = r(CODE_NOUNS)
    en = fill() + cphrase(r(["refactor this {l} {c}","clean up this {l} {c}","restructure this {l} {c}","tidy up this {l} {c}"]), le, c)
    return en, f"rfct[code]{lm}"

def gen_doc():
    le, lm = code_pick(); c = r(CODE_NOUNS)
    en = fill() + cphrase(r(["document this {l} {c}","add comments to this {l} {c}","write docs for this {l} {c}","add docstrings to this {l} {c}"]), le, c)
    return en, f"doc[code]{lm} -> {{md}}"

def gen_simple(action, verbs, inputs, out=None):
    def g():
        i = r(inputs); en = fill() + r(verbs).format(i=i[0]); ar = f"{action}[{i[1]}]"
        if out: ar += f" -> {{{out}}}"
        return en, ar
    return g

gen_brk = gen_simple("brk", ["break {i} into steps","split {i} into smaller steps","decompose {i}","break down {i} step by step"],
                     [("this task","task"),("this project","project"),("this feature","feature"),("this problem","problem"),("this goal","goal")], "steps")
gen_prd = gen_simple("prd", ["predict {i}","forecast {i}","what will happen to {i}"],
                     [("next quarter's sales","sales"),("churn for next month","churn"),("traffic over the holidays","traffic"),("demand next year","demand")], "summary")
gen_dbg = gen_simple("dbg", ["trace through {i}","step through {i}","help me debug {i}","figure out why {i} fails"],
                     [("this error","err"),("this stack trace","err"),("this exception","err"),("this crash log","log")], "steps")
gen_mig = gen_simple("mig", ["migrate {i}","port {i}","upgrade {i}"],
                     [("this app to Python 3","code"),("this database to Postgres","data"),("this repo to the new framework","repo"),("this service to the cloud","code")])
gen_api = gen_simple("api", ["design an API for {i}","create endpoints for {i}","sketch out a REST API for {i}"],
                     [("a todo app","todo app"),("user accounts","users"),("a booking system","booking system"),("a payments service","payments")], "json")
gen_arg = gen_simple("arg", ["make the case for {i}","argue for {i}","write an argument in favour of {i}"],
                     [("a four day week","four day week"),("open source","open source"),("public transport","public transport"),("pair programming","pair programming")])
gen_cnt = gen_simple("cnt", ["argue against {i}","make the counter argument to {i}","push back on {i}"],
                     [("a four day week","four day week"),("this proposal","proposal"),("this plan","plan"),("this claim","claim")])
gen_bio = gen_simple("bio", ["write a bio for {i}","draft a short profile of {i}","create a speaker bio for {i}"],
                     [("me","me"),("our CTO","CTO"),("the keynote speaker","speaker"),("my LinkedIn","linkedin")])
gen_thr = gen_simple("thr", ["write a thread about {i}","turn {i} into a thread","draft a Twitter thread on {i}"],
                     [("this article","article"),("our launch","launch"),("this research","research"),("this announcement","announcement")])
gen_tag = gen_simple("tag", ["tag {i}","add tags to {i}","annotate {i} with labels"],
                     [("these photos","img"),("these articles","doc"),("these tickets","txt"),("these images","img")], "json")
gen_mrg = gen_simple("mrg", ["merge {i}","combine {i} into one","consolidate {i}"],
                     [("these two documents","doc"),("these spreadsheets","data"),("these lists","list"),("these notes","txt")])
gen_fil = gen_simple("fil", ["filter {i}","clean {i}","remove the junk from {i}"],
                     [("this dataset","data"),("these logs","log"),("this list","list"),("these rows","data")])
gen_exp = gen_simple("exp", ["expand {i}","add more detail to {i}","flesh out {i}","elaborate on {i}"],
                     [("this outline","outline"),("this paragraph","txt"),("these notes","txt"),("this idea","idea")])

SINGLE = [(gen_sum,.11),(gen_fix,.07),(gen_gen,.06),(gen_eml,.06),(gen_xpl,.08),(gen_cmp,.07),(gen_tns,.06),(gen_rev,.05),
          (gen_ext,.03),(gen_cls,.025),(gen_rank,.025),(gen_anl,.03),(gen_pln,.025),(gen_test,.025),(gen_opt,.02),
          (gen_cut,.025),(gen_ref,.025),(gen_cnv,.025),(gen_pro,.02),(gen_est,.015),(gen_sec,.02),(gen_scr,.015),
          (gen_val,.015),(gen_rfct,.015),(gen_doc,.02),(gen_brk,.01),(gen_prd,.01),(gen_dbg,.01),(gen_mig,.01),
          (gen_api,.01),(gen_arg,.008),(gen_cnt,.008),(gen_bio,.008),(gen_thr,.008),(gen_tag,.008),(gen_mrg,.008),
          (gen_fil,.008),(gen_exp,.008)]

# ---------------------------------------------------------------- multi-step
THEN = [", then ", " and then ", ", and after that ", ". Then ", " then ", ", next "]
def followup(first_ar):
    """A second step that refers back to the first ('it')."""
    is_code = "[code]" in first_ar
    opts = []
    le, la = r(LANGS); opts.append((r(["translate it to {l}","translate the result into {l}","put it in {l}"]).format(l=le), f"tns(lang:{la})"))
    n = r([2,3,4,5]); fe, fa = r([f for f in FMT_SHORT if f[1] in ("bullets","list")])
    opts.append((r([f"summarise it in {n} {fe}", f"sum it up in {n} {fe}"]) if "bullet" in fe else f"summarise it as {fe} with {n} items", f"sum[txt](#{n}, fmt:{fa})"))
    ae, aa = r(AUD); te, ta = r(TONES)
    opts.append((r([f"write a {te} email about it to {ae}", f"turn it into a {te} email for {ae}"]), f"gen[eml](@{aa}, tone:{ta})"))
    w = r([50,100,150]); opts.append((f"shorten it to under {w} words", f"cut[txt] <{w}w"))
    fe, fa = r([("a table","table"),("JSON","json"),("markdown","md")]); opts.append((f"convert it to {fe}", f"cnv[txt](fmt:{fa})"))
    if is_code:
        opts += [(r(["document it","write docs for it","add documentation"]), "doc[code] -> {md}"),
                 (r(["fix the issues","fix what you find","fix any problems"]), "fix[code]"),
                 (r(["write tests for it","add unit tests"]), "test[code] -> {code}")]
        opts = opts[-3:] + opts[:1]
    return r(opts)

def gen_seq():
    first = r([gen_sum, gen_fix, gen_rev, gen_tns, gen_xpl, gen_anl, gen_ext, gen_test, gen_sec, gen_rfct])
    e1, a1 = first(explain_ok=False) if first is gen_fix else first()
    if ">>" in a1: return gen_seq()               # keep to two steps
    a1 = re.sub(r" -> \{[^}]*\}$", "", a1)          # intermediate step: no output marker
    # sequences read better without a trailing 'explain'/arrow from fix; keep the first step as generated
    e2, a2 = followup(a1)
    sep = r(THEN)
    return e1 + sep + e2, f"{a1} >> {a2}"

def gen_cond():
    thing, ka = r([("this code","code"),("this script","code"),("this JSON","json"),("this config","data"),("this query","sql")])
    check = r([("has errors","val"),("has bugs","val"),("is invalid","val"),("fails validation","val")])
    a_then = r([("fix it","fix"),("fix them","fix"),("correct it","fix")])
    a_else = r([("document it","doc"),("summarise it","sum"),("optimise it","opt"),("write tests for it","test")])
    en = fill() + r(["if {t} {c}, {a}, otherwise {b}","if {t} {c} then {a}, else {b}","{a} if {t} {c}, otherwise {b}"]).format(
        t=thing, c=check[0], a=a_then[0], b=a_else[0])
    return en, f"val[{ka}] ? fix[{ka}] : {a_else[1]}[{ka}]"

ALL = SINGLE + [(gen_seq,.08),(gen_cond,.015)]

# ---------------------------------------------------------------- casual noise
def typo(word):
    if len(word) < 5 or not word.isalpha(): return word
    i = random.randrange(1, len(word) - 1); k = random.random()
    if k < .4: return word[:i] + word[i+1:]                       # drop
    if k < .8: return word[:i] + word[i+1] + word[i] + word[i+2:]  # swap
    return word[:i] + word[i] + word[i:]                           # double

def casualise(en):
    if maybe(0.12):
        words = en.split(); idx = [i for i, w in enumerate(words) if w.isalpha() and len(w) >= 5]
        if idx: j = r(idx); words[j] = typo(words[j]); en = " ".join(words)
    if maybe(0.25): en = en.lower()
    if maybe(0.10): en = en.rstrip(".?!") + r([" pls"," please"," thx"," thanks"," asap","??"," lol"])
    if maybe(0.03): en = en.upper()
    return en

IMPERATIVE = set("""summarise summarize sum give boil condense tldr recap distill pull digest break fix debug repair correct sort
find write draft create put produce compose send shoot explain describe help teach walk compare contrast weigh translate
turn convert render review do look check critique go extract get list grab classify categorise label bucket rank order
prioritise analyse analyze examine dig plan outline add generate cover optimise optimize improve tune speed shorten trim
cut make rewrite rephrase reword redo change transform estimate approximate ballpark audit scan score rate grade validate
verify refactor clean restructure tidy document predict forecast trace step figure migrate port upgrade design sketch argue
push merge combine consolidate filter remove expand flesh elaborate tag annotate split decompose eli5 tell""".split())
FILLER_RE = re.compile(r"^(please |could you |can you |i want you to |help me |kindly |i'd like you to |would you |i need you to |quick one: |hey, |go ahead and )", re.I)

def tidy(en):
    m = FILLER_RE.match(en)
    if m:
        rest = en[m.end():]
        first = re.split(r"[\s,]", rest.strip(), 1)[0].lower()
        if first not in IMPERATIVE and not m.group(1).lower().startswith(("quick one", "hey")):
            en = rest
    en = re.sub(r"\ba ((?!one\b|uni|use|eu)[aeiouAEIOU])", r"an \1", en)
    return en

def make_corpus(n, seed=21):
    random.seed(seed)
    gens, weights = zip(*ALL)
    out = []
    for _ in range(n):
        en, ar = random.choices(gens, weights=weights, k=1)[0]()
        en = tidy(re.sub(r"\s+", " ", en).strip())
        en = cap(en) if maybe(0.7) else en
        out.append({"english": casualise(en), "artha": ar})
    return out

if __name__ == "__main__":
    import json, sys
    c = make_corpus(int(sys.argv[1]) if len(sys.argv) > 1 else 20)
    for p in c[:40]: print(f"{p['english']}\n   -> {p['artha']}")
