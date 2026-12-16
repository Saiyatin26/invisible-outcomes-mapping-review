# Reviewer questions and evidence-based answers
Version 10.1, 16 December 2026. An internal simulation written with an AI assistant from the manuscript and its data. **These are not real reviews, and the answers are not statements by the authors.** Section numbers refer to the manuscript (MS); OR = Online Resource.

Severity: critical, major, moderate, minor. Status: **answered** (the manuscript or data answer it), **partly** (a real weakness remains), **open** (needs an author).

## Reviewer 1: systematic-review method
| # | Question and why it is asked | Where | Evidence-based answer | Change in v10 | Left for authors | Severity / status |
|---|---|---|---|---|---|---|
| 1.1 | Is the search reproducible? Databases change. | MS 3.1; OR1 `search_log.csv`, `vocab_check_log_v9.csv` | 33 queries with filters, times and hit counts, plus the retrieved records, are archived. Rerunning will return different counts, and the MS says so. | `reproduce.py` now reads the supplementary hits from the log instead of a typed number | None | Moderate / answered |
| 1.2 | Why only OpenAlex? A single index can miss work. | MS 3.1, 12.3 | It is open and reproducible; Scopus and Web of Science were not available to the authors. Citation searching added 205 studies and foundational works 18. | None | Run Scopus or Web of Science if access is found | Major / partly |
| 1.3 | The search found 10 of 28 known works (36%). Why trust it? | MS 3.1, 12.3 | The 28 works are a purposive list, so this is a diagnostic, not an estimate of sensitivity. Most misses are vocabulary: 17 of 18 were in OpenAlex, but only 3 used a search term. Claims are limited to "this corpus". | None | None | Major / partly |
| 1.4 | Was the search extended after the results were known? | MS 3.1, 7.4 | Yes, and the MS says so. Shares are given with and without the 110 added studies (A2+A3: 76% and 72%). | None | None | Moderate / answered |
| 1.5 | Were criteria fixed before screening? | MS 3.2, 3.3, 12.3 | No. The review was not registered, and rule E3, the re-screening rules and the B1 rule changed. Every change is logged. | None | None (cannot be repaired afterwards) | Major / partly |
| 1.6 | How many eligible studies may be missing after title screening? | MS 3.3, 12.3 | The second reviewer disagreed with 4 of 40 title exclusions; 3 were overturned at adjudication. An AI-assisted re-reading of 100 random exclusions marked 3 as possibly eligible and 9 as unclear. Scaled up, that is about 60 studies (12 to 165). | **Added to 3.3 and 12.3; it was not reported before** | A person should decide sid 1121, 1346, 2330 and the 9 unclear rows | Major / partly |
| 1.7 | How were duplicates found? | MS 3.1, 3.3 | DOI, then normalised title, then versions under other titles. 459 removed: 3204 - 2745. | None | None | Minor / answered |
| 1.8 | How were citation searches run, and why a threshold of five? | MS 3.1 | Backward: cited by at least 3 included studies (187 assessed). Forward: citing at least 5 (308 assessed; a threshold of 3 gives 895). Not repeated for later additions. | None | None | Moderate / answered |
| 1.9 | Why PRISMA 2020 for a mapping review without full texts? | MS 3, Fig. 2; OR2 | PRISMA is used for reporting the search and flow. Boxes for full-text retrieval are left out and the reason is given. Items on effect sizes are marked not applicable. | None | None | Moderate / answered |
| 1.10 | How were inaccessible full texts handled? | MS 3.6 | Eligibility never depended on full texts. In the 40-text check, 79 studies were drawn to reach 40 accessible ones, so that sample favours open papers. | None | None | Moderate / answered |

## Reviewer 2: machine learning and causal inference
| # | Question and why it is asked | Where | Evidence-based answer | Change in v10 | Left for authors | Severity / status |
|---|---|---|---|---|---|---|
| 2.1 | Is A4 not just A2 with two actions? | MS 2.1, 5.1 | They share a formal structure. They differ in the target: policy value (A2) or an individual's outcome under a stated treatment (A4). | **New paragraph on boundaries in 5.1** | None | Major / answered |
| 2.2 | Are the mechanisms mutually exclusive? | MS 5.1; OR3 | Only through a priority rule (A5, A4, A3, A1, A2). It was in the codebook but not in the article. | **Rule now in 5.1** | None | Major / answered |
| 2.3 | Why is some ranking work A2 and some A3? | MS 5.1, 7.4; OR3 | Value of a ranking policy from logged propensities: A2. Relevance recovered from clicks: A3. Moving all 31 A2 ranking studies to A3 changes the shares to 28% and 48%; the sum stays the same. | **Convention stated, effect computed, codebook made consistent** | None | Major / answered |
| 2.4 | Does the paper mix up generic missing data and selective labels? | MS 2.3 | No. Outcome, observation indicator, recorded and unrecorded variables are separated. A missing outcome is not automatically MNAR. | None | None | Moderate / answered |
| 2.5 | Does it present counterfactual estimation as identification? | MS 2.3, Tables 5 and 7 | Identification conditions come before estimators, with point and partial identification separated. | None | None | Moderate / answered |
| 2.6 | Does doubly robust estimation solve MNAR or hidden confounding? | MS 2.3, Table 7 | No. It protects against one wrong nuisance model, not against a violated assumption. | **Stated explicitly in 2.3** | None | Major / answered |
| 2.7 | Do domain adaptation or unlabelled data identify outcomes? | MS 2.3, 6.1, Table 7 | No. Table 7 gives "none formal" for adaptation; imputation needs B1 or a comparable condition. | None | None | Moderate / answered |
| 2.8 | Are positivity and deterministic logging treated? | MS 2.3, 9 (F1), 11 (C1) | Yes, including the case where weights do not exist below a cut-off. | None | None | Minor / answered |
| 2.9 | Why leave out sequential off-policy evaluation? | MS 3.2 (E5), 12.3 | It has its own review and would change the scope. 14 records were excluded under E5. | None | None | Moderate / answered |
| 2.10 | How is performative prediction handled? | MS 3.2 (E1), 12.3 | Only work on decision-dependent observation is included. Pure optimisation is out, so A5 (30) is not the size of that field. | None | None | Moderate / answered |
| 2.11 | Are the fairness statements correct? | MS 6.1.3, 11 (C4) | They concern outcome-conditioned metrics, which need missing outcomes. No fairness counts are presented as findings. | None | None | Minor / answered |

## Reviewer 3: statistics and reproducibility
| # | Question and why it is asked | Where | Evidence-based answer | Change in v10 | Left for authors | Severity / status |
|---|---|---|---|---|---|---|
| 3.1 | Are the kappa values right? | MS Table 3; OR1 `matched.json` | Recomputed from the 100 and 50 paired ratings with separate code: 0.68, 0.87, 0.41, 0.50. | None | None | Major / answered |
| 3.2 | Does the screening kappa describe the whole search? | MS 3.5 | No. The sample was stratified (40/20/40), so it describes a balanced sample. | **Stated in 3.5** | None | Major / answered |
| 3.3 | Is the mechanism kappa reliable for rare codes? | MS 3.5 | Less so. The sample had 6 A4 and 4 A5 studies; 2 and 1 of them were disputed. | **Counts and caveat in 3.5** | Optional: double-code all 53 A4 and A5 studies | Major / partly |
| 3.4 | Are 100 and 50 enough? | MS Table 3, 3.5 | The intervals are wide (mechanism 0.74 to 0.97) and reported. | None | Optional larger sample | Moderate / partly |
| 3.5 | What do the low kappas for assumptions and methods mean? | MS 3.4, 3.5, 7, 12.3 | Abstracts do not carry enough information. These codes are released but not used for findings. | None | None | Major / answered |
| 3.6 | Are denominators consistent? | MS 7, 12.3 | Shares use 681 only. 904 is used only for the qualitative synthesis. | Stale count in 5.2 corrected (205 to 206; two to five) | None | Major / answered |
| 3.7 | Can others reproduce the numbers? | Repository README | `reproduce.py` runs offline. See Release_Audit.md for the clean-environment run. It tests arithmetic, not the decisions. | Five new comparisons added | None | Moderate / answered |
| 3.8 | Are the 40 full texts representative? | MS 3.6 | No. 30 random and 10 A1 studies, only with open arXiv versions. | None | None | Moderate / answered |

## Reviewer 4: novelty
| # | Question and why it is asked | Where | Evidence-based answer | Change in v10 | Left for authors | Severity / status |
|---|---|---|---|---|---|---|
| 4.1 | Which reviews were compared? Were others left out? | MS 4, Table 4 | Earlier versions listed 24, although the authors' own corpus contained 12 more reviews and tutorials. | **Table 4 now lists 36** | Read the closest ones in full | **Critical / answered** |
| 4.2 | Is a taxonomy by assumption new? | MS 1, 4 | Partly. Huang and Li (2026) classify recommender methods by confounder observability and time-variance. The contribution here is across communities. | **Claim narrowed, "novel" removed, closest work named** | Read Huang and Li (2026) | Critical / answered |
| 4.3 | Is evaluation practice new? | MS 4, 7.2 | Zhu et al. (2023) analyse evaluation strategies for causal recommenders. The contribution is the comparison across communities. | **Claim narrowed** | None | Major / answered |
| 4.4 | What does it add beyond putting topics together? | MS 4, 6.6, 7.5, 9 | Shared notation that keeps mechanisms separate, suitability and transfer tables with requirements, and failure conditions with detection and mitigation. | None | None | Major / answered |
| 4.5 | Is TLDO a contribution or a summary? | MS 10 | An untested ordering of questions with one invented worked example. No benefit is claimed. | None | Optional: an expert or case evaluation | Major / partly |
| 4.6 | Are the research gaps supported? | MS 7.2, Table 15 | Gaps are phrased as "we did not identify". The evidence and the proposals are in separate columns. | None | None | Moderate / answered |
| 4.7 | Is "a single A1 application" of doubly robust estimation true? | MS 7.5 | In the coded data, one A1 study has method M3 (Coston et al. 2020). It is worded as "we found". Codes come from abstracts. | None | None | Moderate / answered |

## Reviewer 5: research integrity
| # | Question and why it is asked | Where | Evidence-based answer | Change in v10 | Left for authors | Severity / status |
|---|---|---|---|---|---|---|
| 5.1 | What did the AI do and what did people do? | MS 3.5, 3.8 | AI: first-pass screening and coding, later re-screening, the supplementary search, full-text checks and drafting. People: a second reviewer decided 100 screening and 50 coding cases. | Supplementary search and audit use listed in 3.8 | Confirm that 3.5 to 3.8 are true | Critical / open |
| 5.2 | Is the second reviewer independent? | MS 3.5, 12.3; declarations | The second reviewer is an author, worked alone and did not see the first-pass answers. The notes in the file are labelled "AI-Assisted Preliminary Assessment"; the reviewer reports deciding first. The file does not show the order. | **Stated in 3.5 and 3.8 (version 10.1)** | Keep a written statement by the reviewer | Critical / partly |
| 5.3 | Were later decisions checked by people? | MS 3.3, 3.8 | No. First-pass decisions outside the two samples, the 18 studies of the third correction, the 110 supplementary studies and the 56-text check have no second person. The MS says so in 3.8. | None | Complete the two check workbooks | Critical / open |
| 5.4 | Is there any sign of unsupported verification claims? | Workbook v2 | Its initials all read "AI" and Reviewer 2 is empty in sheet 6. It is not cited as human verification anywhere. | Audit in Release_Audit.md | Fill in with real initials | Critical / answered in MS, open in fact |
| 5.5 | How were disagreements resolved? | MS 3.5; OR1 `adjudication_v5.txt` | AI-proposed resolutions with reasons, checked by the authors (confirmed by the first author). | None | All authors confirm | Major / open |
| 5.6 | Have all authors approved? | Declarations, cover letter | Yes, as reported by the first author on 16 December 2026. | Approval sentence added (version 10.1) | Show the last changes to all; keep written approvals | Critical / partly |

## Reviewer 6: editor
| # | Question and why it is asked | Where | Evidence-based answer | Change in v10 | Left for authors | Severity / status |
|---|---|---|---|---|---|---|
| 6.1 | Does it fit the journal? | Aims and scope page | The journal publishes refereed survey and tutorial articles. | None | None | Minor / answered |
| 6.2 | Is it too long? | Whole MS | More than 90 pages with line numbers and 1.5 spacing, 419 references. The journal page states no limit. | None | Decide whether to shorten 6 and 11 | Major / open |
| 6.3 | Is the AI use acceptable? | MS 3.8 | The journal asks for AI use to be documented in the Methods section. It is, with model and dates. The extent of use may still concern an editor. | None | Be ready to explain the human role | Critical / open |
| 6.4 | What could cause desk rejection? | - | Mostly AI-made decisions, a single database, length, or wrong declarations. | None | Human checks first | Critical / open |
| 6.5 | Are references current and all cited? | References | All 419 are cited in the text. 93 are preprints and are marked. The journal says lists should contain published or accepted works. | None | An editor may ask to cut preprints | Moderate / partly |
