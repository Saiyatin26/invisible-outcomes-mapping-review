# Atomic OpenAlex queries (<=5 boolean operators each, per OpenAlex anonymous limits).
# Field: title_and_abstract.search (stemmed). A "group" is the union of its atomic queries.
def expand(group, terms, ctx):
    return [(group, t if not ctx else f'{t} AND ({ctx})') for t in terms]
Q = []
Q += expand("G1_selective_labels", ['"selective labels"','"selectively labeled"','"selective feedback"','"missing outcomes"','"unobserved outcomes"','"one-sided feedback"','"censored feedback"'],
            '"machine learning" OR algorithm OR classifier OR decision')
Q += expand("G2_reject_inference", ['"reject inference"','"rejected applicants"','"selection bias"'],
            '"credit scoring" OR lending OR loan OR "credit risk"')
Q += expand("G3_recsys_mnar", ['"missing not at random"','"selection bias"','"exposure bias"'],
            'recommender OR recommendation OR "implicit feedback" OR ratings')
Q += expand("G4_ope_bandit", ['"off-policy evaluation"','"counterfactual evaluation"','"off-policy learning"','"bandit feedback"'],
            '"contextual bandit" OR "logged data" OR "logging policy" OR recommendation OR ranking')
Q += expand("G4_ope_bandit", ['"counterfactual risk minimization"','"logged bandit feedback"'], '')
Q += expand("G5_clinical_masked", ['"treatment paradox"','"treatment-masked"','"label indeterminacy"','"confounding by indication"','"counterfactual prediction"'],
            '"machine learning" OR "prediction model" OR "risk prediction"')
Q += expand("G6_feedback_loops", ['"performative prediction"','"runaway feedback"'], '')
Q += expand("G6_feedback_loops", ['"feedback loop"'], '"selective labels" OR "predictive policing" OR "label bias" OR lending')
Q += expand("G7_fair_selective", ['fairness'], '"selective labels" OR "missing outcomes" OR "unobserved outcomes" OR "counterfactual risk assessment"')
Q += [("G7_fair_selective", 'fairness AND "selection bias" AND (classifier OR decision)')]
FILTER = "from_publication_date:2010-01-01,language:en,type:article|preprint|review|book-chapter"

# Refinements (2026-12-09): Q11 and Q24 returned >600 mostly off-topic records because stemming
# matched "performance prediction" / medical "recommendations". They are SUPERSEDED by Q29/Q30,
# which use the unstemmed exact-match field. Q11/Q24 raw files are excluded from deduplication.
SUPERSEDED = {"Q11", "Q24", "Q30"}  # Q30: "performativity" matched humanities literature (12,955 hits); replaced by Q31
Q += [("G3_recsys_mnar", '"selection bias" AND (recommender OR recommendation OR "collaborative filtering" OR "implicit feedback")'),
      ("G6_feedback_loops", '"performative prediction" OR performativity')]
FIELD = {29: "title_and_abstract.search.exact", 30: "title_and_abstract.search.exact"}
Q += [("G6_feedback_loops", '"performative prediction"')]
FIELD[31] = "title_and_abstract.search.exact"
