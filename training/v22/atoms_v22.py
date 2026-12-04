"""Artha v2.2 atoms: structural symbols added to TinyLlama's vocab as whole tokens.
Held-out values (lang:it/ko/ru, code:rb/kt/php) are deliberately NOT atoms."""
ACTIONS = ["sum","gen","fix","xpl","cmp","tns","rev","doc","ext","cls","rank","anl","pln","test","opt","cut","ref",
           "cnv","pro","est","sec","scr","val","rfct","brk","prd","dbg","mig","api","arg","cnt","bio","thr","tag","mrg","fil","exp"]
TAGS = {
 "fmt":  ["bullets","list","table","json","md","html","csv","steps","tldr","qa","dialog","code","outline","draft"],
 "tone": ["formal","casual","professional","friendly","assertive","empathetic","humorous","academic","persuasive","neutral"],
 "lvl":  ["eli5","simple","mid","expert","beginner","advanced"],
 "lang": ["en","fr","es","de","hi","zh","ar","pt","ja"],
 "code": ["py","js","ts","rs","go","java","cpp","sql","sh"],
}
AUDIENCES = ["@dev","@mgr","@client","@student","@exec","@public","@expert"]
CONSTRAINTS = ["+facts","+data","+perf","+examples","+security","+clarity","+risks","+numbers","+costs","+takeaways","+deadlines",
               "-opinions","-jargon","-fluff","-passive","-style","-formatting","-emojis","-history"]
OUTPUTS = ["{diff}","{diff+explain}","{report}","{md}","{bullets}","{list}","{table}","{json}","{steps}","{outline}",
           "{code}","{summary}","{score}","{bool}","{json+summary}"]
PREFIXES = ["lang:","code:","tone:","fmt:","lvl:"]   # v2.2: lets rare values be written prefix + value
STRUCT = ["](", "](#", " -> ", " >> ", " ? ", " : ", "tns(", "agg(by:"]

def artha_atoms():
    a  = [f"{x}[" for x in ACTIONS]
    a += [f"{k}:{v}" for k, vs in TAGS.items() for v in vs]
    a += PREFIXES + AUDIENCES + CONSTRAINTS + OUTPUTS + STRUCT
    return a
