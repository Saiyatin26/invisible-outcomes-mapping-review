# Version comparison report
16 December 2026. Hashes are SHA-256, first 16 characters.

## Packages found
| Package | Size (bytes) | Files | SHA-256 | What it is |
|---|---|---|---|---|
| Final_Reconciled_Submission_Package_v9.zip | 5,505,642 | 45 | `9fe07a80a183737b` | First package with the corrected author name |
| Final_Updated_Research_Submission_Package_v9_1.zip | 6,143,506 | 49 | `d2c37a631619f80f` | Edited outside this project: workbook filled in, new notes |
| Final_Research_Submission_Package_v9_2.zip | 6,135,850 | 47 | `baa0e1b8bb6ec39d` | Manuscript identical to v9.1, only renamed |
| Final_Research_Submission_Package_v9_3.zip | 6,201,234 | 47 | `6100c3c89819037d` | Web 'terminology audit' added to Methods and Limitations |
| Final_Research_Submission_Package_v9_3 (1).zip | 6,201,234 | 47 | `6100c3c89819037d` | Byte-identical copy of v9.3 |
| Final_Research_Submission_Package_v9_3 (2).zip | 6,201,234 | 47 | `6100c3c89819037d` | Byte-identical copy of v9.3 |
| FInal_one.zip | 6,242,043 | 52 | `d08632e7c8282a48` | v9.3 with the author-approval paragraph removed |
| Final_Revised_Paper_Package.zip | 2,530,676 | 3 | `81f53c92a3e18082` | Word revision with its own audit note (14 December) |
| Version_9_Strong_Package.zip | 5,717,286 | 48 | `7dec660379e35489` | Merge of v9.3 with the supplementary search (681 coded, 904 in total) |

`Final_Research_Submission_Package_v9_3_author_approval_fixed.zip` was **not found** in the Downloads, Desktop and Documents folders. A search of the whole home folder was stopped because it blocked the other checks. `FInal_one.zip` has the change that this name describes (approval paragraph removed, PDF and Word rebuilt on 15 December at 13:10), so it was used as that version. If your file differs, compare its SHA-256 with the table. Versions 5 to 8 are earlier stages and were not compared file by file.

## What changed between the main versions
| Step | Change | Decision |
|---|---|---|
| v9 to v9.1 | Workbook filled in, all initials "AI" | Kept as received. Not used as human verification |
| v9.2 to v9.3 | Paragraph on a web-based terminology audit | Removed. Replaced by a real OpenAlex search with its own log |
| v9.3 | 40 of 40 (mechanism) separated from 18 of 40 (evaluation evidence) | Kept |
| v9.3 to FInal_one | Author-approval paragraph removed | Kept removed in version 10. Added again in 10.1, after the first author reported the approval of all five authors |
| FInal_one, Word file | Kappa values missing in one paragraph ("assumptions ()") | Not used. The Word file is rebuilt from LaTeX |
| FInal_one, ESM 1 | Contained output files, caches and package notes | Not used. Rebuilt clean |
| FInal_one, "no public randomised data for one-sided censoring" | Too strong | Corrected: one lending experiment has public data |
| v9.3 to 16 December | 571 to 681 coded, 810 to 904 included | Kept. AI-only decisions, stated openly |
| To versions 10 and 10.1 | 13 and 2 corrections | See `Scientific_Change_Log.md` |

## Old labels that remain on purpose
Script and data names such as `analysis_v8.py` and `extraction_v8.csv` show where the data came from, so they were not renamed.

## File by file
`Version_Comparison_Files.csv` lists 62 files with old and new hashes, the kind of change, whether it matters scientifically, and the decision. The table's own report files and the release audit are written last, so their hashes are not listed.
