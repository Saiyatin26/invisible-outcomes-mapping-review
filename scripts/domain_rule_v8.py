# v8 correction of the keyword rule for application domains: word boundaries added, because the earlier patterns
# matched inside other words ("rating" in "generating", "lend" in "blend") or in another sense ("judge" for LLM judges).
import re
DOMAINS = [
    ("Credit and lending", r"\bcredit (?!assignment)|credit-|\bcredit[.,;:)]|\bloans?\b|\blend(ing|ers?)\b|reject inference|\bborrowers?\b|default predict|\bmortgages?\b|microfinanc|\bmicro-?(credit|loan|lending)|\bbanks?\b|\bbanking\b|\bscorecards?\b"),
    ("Criminal justice and policing", r"\bbail\b|\bpre-?trial\b|recidiv|\bcriminal|\bpolic(e|ing)\b|\bparole\b|\bhuman judges\b|\bjudges'? decisions|\bcourts?\b|incarcerat|\bcrimes?\b"),
    ("Healthcare and medicine", r"\bclinic|\bpatients?\b|\bmedic|\bhealth|\bhospital|\bdiseases?\b|\bdiagnos(is|es|ed|ing|tic tests?)\b|treatment polic|oncolog|\bstroke\b|\bHIV\b|obstetric"),
    ("Hiring, education and social services", r"\bhiring\b|\brecruit(ment|ing|ers?)\b|job applicant|\badmissions?\b|\bstudents?\b|\beducation|child welfare|homeless|social services?\b"),
    ("LLM and language technology", r"large language model|\bLLMs?\b|machine translation|chatbot|\bdialogu?e?\b|language model"),
    ("Advertising and e-commerce", r"\badvertis|\bads?\b|\bconversion|\bCVR\b|\bCTR\b|click-through|\be-?commerce\b|\bauctions?\b|\bbidding\b|\bmarketing\b|\bcoupons?\b"),
    ("Recommendation and search", r"recommend|\bratings?\b|collaborative filtering|learning[- ]to[- ]rank|\branking|search engine|\bretrieval\b|\bnews\b|implicit feedback|\bexposure (bias|fairness|model)"),
]
def domain(text):
    for lab, p in DOMAINS:
        m = re.search(p, text, re.I)
        if m: return lab, m.group(0)
    return "General / methodological (no domain)", ""
