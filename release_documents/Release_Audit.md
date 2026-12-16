# Release audit, version 10.1
16 December 2026. **Status: ready for author approval of the final wording, then for submission.** The files are consistent. The optional human checks below were not done; the paper says which decisions rest on AI alone.

## Check A: scientific and editorial
| Check | Result |
|---|---|
| Argument, research questions and evidence base unchanged | Pass. No study added, removed or recoded in this audit |
| PRISMA: 3204 - 459 = 2745; 2745 - 1995 = 750; 750 - 69 = 681; 681 + 64 + 141 + 18 = 904 | Pass, recomputed from record files |
| Mechanisms 113 + 220 + 295 + 23 + 30 = 681; 76% and 20% | Pass |
| Kappa values | Pass, recomputed with separate code |
| Number checks in the paper | 43 of 43 pass (`qa_checks.py`, kept by the authors) |
| Old numbers (571, 810, 3054, 2625) | Only where the main search is described as such |
| Placeholders, TODO, FIXME | None in the manuscript |
| Approval sentence | Added in version 10.1 because the first author reported the approval of all five authors. No written record was seen |
| Claims of validation for TLDO | None; described as unvalidated each time |
| Comparison with existing reviews | Extended from 24 to 36; novelty claims narrowed |
| Abstract and keywords | Within 150 to 250 words; 6 keywords |
| Tables and figures | Numbered and cited in order; 16 tables and 1 appendix table, 6 figures |

## Check B: technical
| Check | Result |
|---|---|
| LaTeX build | 92 pages, 0 errors, 0 undefined references; two lines too wide, by at most 11.6 pt (4 mm) |
| References | 419 cited = 419 listed; each has a DOI or URL; 93 marked as preprints |
| PDF and Word text | 1751 sentences compared. 12 did not match automatically; all 12 are author superscripts or line breaks in table cells |
| Word file | Built from the same LaTeX files; opens in Microsoft Word (71 pages) |
| Reproduction in a new folder and environment | 30 of 30 match, see `Reproduction_Log.txt` |
| Anonymity of the repository | No author names, initials, e-mail addresses, affiliation, local paths or keys found in text files, PDFs or the Word file |
| Online Resource 1 | Same data and code as the repository; leaves out the manuscript copy, other supplements and release documents |

## Workbook audit
`Human_Verification_Workbook_v2.xlsx` holds 371 rows. **Every initial reads "AI"; sheet 6 has no second reviewer.** It is therefore not human verification, and no kappa may be computed from it. The answers were not changed.

| Sheet | Rows | Answers as supplied |
|---|---|---|
| 1 Added studies | 18 | 16 agree, 2 disagree |
| 2 Excluded candidates | 57 | 55 agree, 1 disagree (322), 1 unsure (2318) |
| 3 Title exclusions | 100 | 88 no, 9 unsure, 3 yes (1121, 1346, 2330) |
| 4 Merged duplicates | 3 | 3 agree |
| 5 Full-text check | 56 | 16 agree, 40 unsure; no full text was opened |
| 6 Blind coding | 60 | Reviewer 1 only |
| 7 Other code changes | 49 | 49 agree |
| 8 New references | 18 | 18 agree |
| 9 Reject-inference methods | 10 | 8 agree, 1 unsure (489), 1 disagree (1838) |

The reported agreement values come from a different, earlier check (100 screening and 50 coding decisions, seed 20261211).

## Unresolved, openly stated in the paper
1. Most screening and coding decisions were made by an AI assistant; the 110 studies of the supplementary search were checked by no person.
2. One database; 10 of 28 known works found by the search.
3. Eligible studies may be missing: 3 of 100 sampled exclusions look eligible to the AI assistant.
4. No registered protocol; some rules changed during the work.
5. Agreement on assumptions and methods is moderate, so these codes are not used for findings.
6. TLDO is untested.

## Possible problems for the authors to settle
- The notes on all 150 records in the second reviewer's file are labelled "AI-Assisted Preliminary Assessment". The first author reports that the reviewer decided first and used AI only afterwards for the notes, without seeing the first-pass answers. The file cannot show the order, and the paper now says so.
- Keep written records of the five approvals and of the second reviewer's account.
