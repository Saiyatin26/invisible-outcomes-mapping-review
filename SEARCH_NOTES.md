# Search notes

1. **First execution (9 December 2026).** Seven long Boolean queries exceeded the OpenAlex limit of five Boolean operators per query and were replaced by 29 atomic queries. Two stemmed queries (Q11, Q24) returned mostly off-topic records and were replaced by exact-match queries (Q29, Q31); Q30 was a query-design error and was not used. Some queries were run twice with identical counts after an interruption, so `search_log.csv` contains repeated rows.
2. **Reason for the re-execution.** A recall check against known foundational works showed that several had not been retrieved. The first execution had omitted the record type `conference-paper` and applied the filter `language:en`.
3. **Final execution (10 December 2026).** The complete search was repeated with conference papers and without the language filter: 3,054 records, 2,628 unique, of which 710 were new. These are the figures reported in the article.
4. **Other sources tried.** The Semantic Scholar bulk interface (rate limit) and DBLP (access check) could not be used for searching.
5. **Backward citation searching.** Crossref reference lists of 225 source records: 187 candidates with metadata that at least three included studies cited; 87 included, 67 of them new.
6. **Forward citation searching.** Works citing the 503 studies then included: 9,690 distinct. Candidates citing at least five included studies: 308; 171 included, 154 of them new. `forward_snowball.json` lists every candidate that cites at least three, with its count, so other thresholds can be recomputed.
7. **Foundational works.** 55 well-known works were checked against Crossref and arXiv (`seed_verification*.csv`); 28 were eligible and 18 of these had not been retrieved by the database search.
