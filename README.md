# Data and code: Learning from Decisions with Invisible Outcomes

Anonymised repository for the systematic mapping review *"Learning from Decisions with Invisible Outcomes: A Systematic Mapping Review of Selective Feedback, Missing Labels and Counterfactual Evaluation in AI Systems"*.

It contains the search queries and logs, screening decisions and exclusion codes, the coded dataset of the 681 database-identified studies, the bibliography of all 904 included studies, the second-reviewer verification and adjudication records, the full-text validation records and the Python scripts.

## Reproduce the reported results

Requires Python 3.10 or later.

```
pip install -r requirements.txt
python scripts/reproduce.py
```

No internet connection or API key is needed. The script recomputes the agreement statistics, association tests and sensitivity analyses, writes the LaTeX tables and data figures to `output/`, and compares the headline numbers with the recorded values. It prints `MATCH` or `DIFF` for each.

The article reports quantitative findings only for the observation mechanism, which two coders classified reliably. The assumption, method, evaluation-evidence, domain and fairness codes, and the analyses built on them (association tests, sensitivity analyses, Figs. 5–9 of earlier versions), are released here for transparency; because agreement on these codes was moderate or untested, the article does not interpret them as findings.

## Contents

| File (in `review_data/`) | Content |
|---|---|
| `search_log.csv`, `search_counts.json` | Every executed query with filters, time and hit count; records retrieved per query in the main search (9-10 December 2026); the supplementary search is logged in `vocab_check_log_v9.csv` |
| `deduplicated_v2.json` | The 2,628 records of the main search after automatic deduplication; three more duplicates (sid 1042, 1052, 1348) were merged later, giving 2,625. The 129 records of the supplementary search follow (sid 2628-2756; 120 after merging nine further versions), giving 2,745 (`deduplicated.json`: the first execution, 1,918 records) |
| `title_screen_*.txt`, `title_rescreen_v5.txt`, `title_rescreen_v8.txt` | Records passed from title screening, by round |
| `abstract_screen_v5_exclusions.txt` | Final abstract-stage exclusions with codes E1-E5 (earlier rounds: `abstract_screen_*`, `screening_v3_corrections.txt`) |
| `rescreen_v8.txt` | Reasons for all 75 candidates considered when the remaining title-stage exclusions were re-read |
| `extraction_v8.csv` | **Final coded dataset, 681 studies** (earlier rounds: `extraction.csv`, `_v2`, `_v3`, `_v5`) |
| `coding_changes_v8.csv` | Every study added, merged or recoded between the v5 and v8 datasets, with the reason; the last row (study 155) was added on 16 December 2026 |
| `vocab_check_v9.csv`, `vocab_check_log_v9.csv` | Supplementary search of 16 December 2026 (four vocabularies): queries, hits, and the state of each record before it was screened |
| `supp_screen_v10.txt` | Screening decision, codes and reason for each of the 129 new records (AI assistant alone, not checked by a person) |
| `supp_bibliography_v10.csv` | Bibliographic source of each added study and studies moved from the citation route |
| `title_exclusion_reread_v10.csv` | AI-assisted re-reading of 100 random title-stage exclusions: 3 possibly eligible, 9 unclear; not resolved by a person |
| `fulltext_b1_v8.csv` | Targeted check of 56 full texts with weakly supported B1 codes |
| `included_studies.csv` | **All 904 included studies** and how each was identified |
| `human_verification/` | Second-reviewer decisions matched to the first pass, agreement statistics, and the resolution of every disagreement with its reason |
| `fulltext_validation_v5.csv` | Full-text check of 40 accessible studies |
| `evidence_claim_audit_v5*`, `fairness_v8*` | Evidence-to-claim keyword audit; fairness analysis |
| `snowball_*`, `forward_*` | Backward and forward citation searching |
| `seed_verification*.csv` | Verification of known foundational works |
| `refdb.json`, `cited_references.json` | Bibliographic metadata; entries with origin `excluded-v3`, `duplicate-*` or `background` are not included studies |

In the repository only (not in Online Resource 1):

| Folder | Content |
|---|---|
| `manuscript_anonymised/` | Version 10.1 of the manuscript (PDF, DOCX, LaTeX with bibliography and figures) without author names, affiliations and initials. The version for the journal carries a title page with names |
| `supplementary/` | PRISMA 2020 checklist and supplementary tables |
| `release_documents/` | Internal release audit, change log, version comparison, journal checklist, simulated reviewer questions, open author tasks, and the answers of an AI-filled check workbook (no abstracts). These are working documents. The simulated reviews are not real reviews, and the workbook answers are **not** human verification |

`codebook.pdf` defines all codes and columns. `SEARCH_NOTES.md` explains the two executions of the search. `QA/` holds the reference verification records (`reference_changes_v8.csv` lists the corrections) and the search diagnostics (`search_diagnostics_v8.txt`).

## Scripts

| Step | Scripts |
|---|---|
| Search and deduplication | `queries.py`, `fetch.py`, `update_search.py`, `dedup_v2.py`, `net.py` |
| Foundational works and citation searching | `verify_seeds.py`, `arxiv_check.py`, `snowball.py`, `fetch_meta.py`, `forward_snowball.py`, `forward_include.py` |
| Coding and corrections | `code_studies.py`, `_v2`, `_v3`, `_v5`, `revise_v8.py`, `vocab_check_v9.py`, `supplement_v10.py` |
| Verification and full-text check | `agreement_v5.py`, `fulltext_sample.py`, `fulltext_b1_fetch_v8.py`, `evidence_claim_audit_v5.py` |
| Analysis, tables and figures | `analysis_v8.py`, `fairness_v8.py`, `gen_tables_v8.py`, `make_figs.py` |
| Bibliography checks | `build_refdb.py`, `update_refdb_v2.py`, `update_refdb_v3.py`, `audit_refs.py`, `audit_refs_nodoi.py`, `ref_audit_v8.py`, `update_refs_v8.py` |

## What is not included

- **Abstracts** are omitted because their copyright may belong to publishers. `has_abstract` shows which records had one, and `scripts/fetch_abstracts.py` downloads them again from OpenAlex. OpenAlex has since withdrawn a few abstracts (18 of 2,253 on 12 December 2026). With re-downloaded abstracts, a few studies can therefore receive a different application domain. The supplied coded dataset gives the reported values.
- **Full texts** of the 40 and 56 checked studies are not redistributed; their arXiv identifiers or links are in `fulltext_validation_v5.csv` and `fulltext_b1_v8.csv`.
- Search, coding (`code_studies*`), `fairness_v8.py` and `evidence_claim_audit_v5.py` can therefore only be re-run after downloading these inputs. Live databases change, so a new search will not return exactly the same records.

## AI assistance

First-pass screening and coding, proposals for resolving disagreements, the full-text checks, the final re-reading of excluded titles and the code were produced with the help of a large language model, as described in Section 3.8 of the article.
