# Data and code: Learning from Decisions with Invisible Outcomes (version 11)

Anonymised repository for *"Learning from Decisions with Invisible Outcomes: A Mapping Review of Selective Feedback, Missing Labels and Counterfactual Evaluation in AI Systems"*.

**State of the evidence.** 1,150 studies were found in databases and 123 through citations or known works (1,273 in total). 680 of the 1,150 come from the first search round, of which a second reviewer checked samples. The other 470 were screened and coded by an AI assistant and **have no validated human check**. Scopus was searched for one topic only.

## Check the reported numbers

Requires Python 3.10 or later. No internet connection or key is needed.

```
pip install -r requirements.txt
python scripts_v11/qa_v11.py      # recomputes the version 11 numbers and compares them with the manuscript text
python scripts/reproduce.py       # agreement statistics, first-round dataset, earlier tables
```

## Version 11 (`data_v11/`)

| File | Content |
|---|---|
| `studies_v11.csv` | Final coded dataset: 1,150 database studies (columns: `codebook.pdf`, section 6) |
| `all_studies_v11.csv` | All 1,273 studies and how each was found |
| `screening_v11.csv` | Decision and reason for each of the 3,016 works of the second round |
| `dedup_crosswalk.csv` | Each of the 10,868 database records, its query and the work it belongs to (Scopus rows: identifiers only) |
| `fuzzy_pairs_resolved.csv` | Near-identical titles and how each pair was decided |
| `search_logs/` | Executed queries with time and counts; Scopus queries that were not run |
| `analysis_v11.json`, `derived_v11.json`, `group_contribution_v11.json` | Database overlap, recall of known works, sensitivity analyses |
| `coder_agreement.json` | Agreement between classifier and assistant. This is consistency between two automatic procedures, not validity |
| `ref_check_v11.json` | Earlier check of 18 December, before the reference list was shortened |
| `ref_verify.json`, `published_versions.json` | Check of the reference list against the DOI registry; search for published versions of cited preprints |

`scripts_v11/` holds the search, merging, screening, analysis, figure and demonstration scripts. Scripts that need abstracts (`prescreen.py`, `screen_*.py`, `build_dataset.py`, `build_validation_package.py`) run only after the records have been downloaded again with the search scripts, which need a free API key in the environment. `demo_coat.py` needs the Coat dataset from its authors; its results are in `review_data/demo_coat_results.json`.

`human_validation/` describes the planned human check of the second round. Two completed files were returned, but they do not establish independent human decisions, so no agreement is reported from them. `scripts_v11/axis_association.py` is a diagnostic cross-table of mechanism by assumption code; the paper does not use it as a finding.

## First round (`review_data/`, `scripts/`)

These files document version 10.1 (681 coded studies; one was later merged as a duplicate). They include the second reviewer's decisions and the adjudication (`human_verification/`), the full-text checks (`fulltext_validation_v5.csv`, `fulltext_b1_v8.csv`), the citation searches (`snowball_*`, `forward_*`), the coded dataset `extraction_v8.csv` and `refdb.json`, the metadata of all references. Assumption, method, evaluation, domain and fairness codes are released for transparency and are not used as findings. `SEARCH_NOTES.md` explains all searches. The complete version 10.1 is in the Git history (tag `v10.1`).

## Not included

Abstracts, full texts, the Scopus export and the Coat data are omitted for copyright or licence reasons. Live databases change, so a new search will not return exactly the same records.
