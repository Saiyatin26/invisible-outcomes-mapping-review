# Data and code: Learning from Decisions with Invisible Outcomes

Anonymised repository for the systematic mapping review *"Learning from Decisions with Invisible Outcomes: A Systematic Mapping Review of Selective Feedback, Missing Labels and Counterfactual Evaluation in AI Systems"*.

It contains the search queries and logs, screening decisions and exclusion codes, the coded dataset of the 556 database-identified studies, the bibliography of all 795 included studies, the second-reviewer verification and adjudication records, the full-text validation records and the Python scripts.

## Reproduce the reported results

Requires Python 3.10 or later.

```
pip install -r requirements.txt
python scripts/reproduce.py
```

No internet connection or API key is needed. The script recomputes the agreement statistics, association tests and sensitivity analyses, writes the LaTeX tables and data figures to `output/`, and compares the headline numbers with those in the article. It prints `MATCH` or `DIFF` for each.

## Contents

| File (in `review_data/`) | Content |
|---|---|
| `search_log.csv`, `search_counts.json` | Every executed query with filters, time and hit count; records retrieved per query in the final search (9-10 December 2026) |
| `deduplicated_v2.json` | The 2,628 unique records screened (`deduplicated.json`: the first execution, 1,918 records) |
| `title_screen_*.txt`, `title_rescreen_v5.txt` | Records passed from title screening, by round |
| `abstract_screen_v5_exclusions.txt` | Final abstract-stage exclusions with codes E1-E5 (earlier rounds: `abstract_screen_*`, `screening_v3_corrections.txt`) |
| `extraction_v5.csv` | **Final coded dataset, 556 studies** (earlier rounds: `extraction.csv`, `_v2`, `_v3`) |
| `included_studies.csv` | **All 795 included studies** and how each was identified |
| `human_verification/` | Second-reviewer decisions matched to the first pass, agreement statistics, and the resolution of every disagreement with its reason |
| `fulltext_validation_v5.csv` | Full-text check of 40 accessible studies |
| `evidence_claim_audit_v5*`, `fairness_v5*` | Evidence-to-claim keyword audit; fairness analysis |
| `snowball_*`, `forward_*` | Backward and forward citation searching |
| `seed_verification*.csv` | Verification of known foundational works |
| `refdb.json`, `cited_references.json` | Bibliographic metadata; entries with origin `excluded-v3` or `background` are not included studies |

`codebook.pdf` defines all codes and columns. `SEARCH_NOTES.md` explains the two executions of the search. `QA/` holds the reference verification records.

## Scripts

| Step | Scripts |
|---|---|
| Search and deduplication | `queries.py`, `fetch.py`, `update_search.py`, `dedup_v2.py`, `net.py` |
| Foundational works and citation searching | `verify_seeds.py`, `arxiv_check.py`, `snowball.py`, `fetch_meta.py`, `forward_snowball.py`, `forward_include.py` |
| Coding and corrections | `code_studies.py`, `_v2`, `_v3`, `_v5` |
| Verification and full-text check | `agreement_v5.py`, `fulltext_sample.py`, `evidence_claim_audit_v5.py` |
| Analysis, tables and figures | `analysis_v5.py`, `fairness_v5.py`, `gen_tables_v5.py`, `make_figs.py` |
| Bibliography checks | `build_refdb.py`, `update_refdb_v2.py`, `update_refdb_v3.py`, `audit_refs.py`, `audit_refs_nodoi.py` |

## What is not included

- **Abstracts** are omitted because their copyright may belong to publishers. `has_abstract` shows which records had one, and `scripts/fetch_abstracts.py` downloads them again from OpenAlex. OpenAlex has since withdrawn a few abstracts (18 of 2,253 on 12 December 2026). With re-downloaded abstracts, two studies therefore receive a different application domain and one value of Cramer's V changes from 0.27 to 0.28. The supplied coded dataset gives the reported values.
- **Full texts** of the 40 checked studies are not redistributed; their arXiv identifiers are in `fulltext_validation_v5.csv`.
- Search, coding (`code_studies*`), `fairness_v5.py` and `evidence_claim_audit_v5.py` can therefore only be re-run after downloading these inputs. Live databases change, so a new search will not return exactly the same records.

## AI assistance

First-pass screening and coding, proposals for resolving disagreements, the full-text check and the code were produced with the help of a large language model, as described in Section 3.8 of the article.
