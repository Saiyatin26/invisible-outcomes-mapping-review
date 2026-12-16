# Scientific change log

## Version 10.1 (16 December 2026)
| # | Original issue | Correction | Location | Reason | Evidence | Author confirmation |
|---|---|---|---|---|---|---|
| 1 | The paper said the second reviewer used AI "to draft short notes" but not when, or how the notes are labelled | Order (decision first, note afterwards) given as reported by the reviewer; the label "AI-Assisted Preliminary Assessment" and the missing record of the order are stated | 3.5, 3.8 | The label could be read as AI judging first | The reviewer's file (private); account relayed by the first author | Reported |
| 2 | No approval sentence | "All authors read and approved the final manuscript." added; matching sentence in the cover letter | Declarations, cover letter | Approval of all five authors reported | Statement of the first author | Reported; keep a written record |

## Version 10 (16 December 2026), release audit
| # | Original issue | Correction | Location | Reason | Evidence | Author confirmation |
|---|---|---|---|---|---|---|
| 1 | The article said it compared "the 24 related reviews identified by our search", but 12 more reviews and tutorials were in its own corpus | Table 4 extended to 36 | 1, 4, cover letter | The old statement was incomplete | Included-study list; abstracts read on 16 December | Read the closest reviews |
| 2 | Novelty was claimed for a taxonomy by assumption and for coding evaluation evidence | Claims limited to the comparison across communities; "novel" removed; Huang and Li (2026) and Zhu et al. (2023) named as closest | 1, 4 | Prior work covers parts of both for recommenders | Their abstracts | Yes |
| 3 | The rule that makes A1 to A5 exclusive was only in the codebook | Rule and two boundaries (A2/A4, A2/A3 for ranking) explained | 5.1 | The counts depend on it | Codebook | No |
| 4 | The effect of the ranking boundary was unknown; the codebook's A2 row disagreed with its own example | Effect computed (28% and 48% if moved); codebook made consistent | 7.4, Online Resource 3 | The order of A2 and A3 is a reported result | Coded data, `reproduce.py` | No |
| 5 | "205 A2 studies" and "two A3 studies" were left over from the old dataset | 206 and five | 5.2 | Wrong after the supplementary search | Coded data | No |
| 6 | The screening kappa could be read as valid for all records | Stratified sample explained | 3.5 | Kappa depends on the sample composition | Sampling record | No |
| 7 | Few A4 and A5 studies in the agreement sample | Counts and disputes stated | 3.5 | The overall kappa hides weaker categories | `matched.json` | No |
| 8 | An AI re-reading of 100 title exclusions (3 possibly eligible, 9 unclear) existed but was not reported | Reported as AI-only, with a scaled range | 3.3, 12.3 | Evidence of possible omissions must not be withheld | Workbook v2, sheet 3 | **Yes: decide the 12 rows** |
| 9 | Nothing said directly that doubly robust estimation does not fix a violated assumption | Sentence added | 2.3 | Common misunderstanding | Standard result | No |
| 10 | Public dataset cited only by a DOI in the text | Added to the reference list | 7.2 | Journal advice on data citation | DataCite record | No |
| 11 | A section referred to itself; wrong section number in the codebook | Corrected | 7.5, Online Resource 3 | Accuracy | - | No |
| 12 | `reproduce.py` contained a typed number for the supplementary hits | Read from the log; five comparisons added | Repository | Better audit trail | - | No |
| 13 | "Three of 40 title exclusions were overturned by the second reviewer" did not match Table 3 (4 disagreements) | Four disagreements, three overturned at adjudication | 12.3 | Accuracy | `adjudication_v5.txt` | No |

## Earlier on 16 December 2026: supplementary search
A web-based "terminology audit" in packages 9.1 to 9.3 was replaced by a real OpenAlex search with four added vocabularies: 150 hits, 129 new titles, 110 studies included, 10 excluded, 9 merged. Coded studies 571 to 681; included studies 810 to 904. **Screened and coded by the AI assistant alone.**

## Version 9.4
The statement that no randomised data exist for one-sided censoring was corrected (Karlan and Zinman 2011). LLM flag of study 155 corrected.

## Not changed on purpose
- The kappa values, sample sizes and seeds.
- The evidence base in this audit: no study was added, removed or recoded in version 10.
