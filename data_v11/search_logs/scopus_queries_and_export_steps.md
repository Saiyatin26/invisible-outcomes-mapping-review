# Scopus searches still to run

Scopus needs a subscription, so a person must run these (VIT library access). Only reject inference has been exported so far.

1. Open scopus.com from the university network, choose **Advanced document search**.
2. Paste one query, press Search, write the number of results next to it below.
3. Select **All**, then **Export > CSV**. Tick: citation information, bibliographical information, abstract and keywords. Above 2,500 results, export by year.
4. Name the file after the query, for example `scopus_G1c_2026-12-20.csv`. Do not open and save it in Excel; that damages characters.
5. Put all files in `search/scopus/`. `merge_databases.py` reads them in the same way as the first export.

## G1c (core)

```
TITLE-ABS-KEY("selective labels" OR "selectively labeled" OR "selective feedback" OR "missing outcomes" OR "unobserved outcomes" OR "one-sided feedback" OR "censored feedback") AND TITLE-ABS-KEY("machine learning" OR "algorithm" OR "classifier" OR "decision") AND PUBYEAR > 2009 AND PUBYEAR < 2027
```
Results: ____  Date: ____

## G2c (core)

```
TITLE-ABS-KEY("reject inference" OR "rejected applicants" OR "selection bias") AND TITLE-ABS-KEY("credit scoring" OR "lending" OR "loan" OR "credit risk") AND PUBYEAR > 2009 AND PUBYEAR < 2027
```
Results: ____  Date: ____

## G3c (core)

```
TITLE-ABS-KEY("missing not at random" OR "exposure bias") AND TITLE-ABS-KEY("recommender" OR "recommendation" OR "implicit feedback" OR "ratings") AND PUBYEAR > 2009 AND PUBYEAR < 2027
```
Results: ____  Date: ____

## G3d (core)

```
TITLE-ABS-KEY("selection bias") AND TITLE-ABS-KEY("recommender" OR "recommendation" OR "collaborative filtering" OR "implicit feedback") AND PUBYEAR > 2009 AND PUBYEAR < 2027
```
Results: ____  Date: ____

## G4c (core)

```
TITLE-ABS-KEY("off-policy evaluation" OR "counterfactual evaluation" OR "off-policy learning" OR "bandit feedback") AND TITLE-ABS-KEY("contextual bandit" OR "logged data" OR "logging policy" OR "recommendation" OR "ranking") AND PUBYEAR > 2009 AND PUBYEAR < 2027
```
Results: ____  Date: ____

## G4d (core)

```
TITLE-ABS-KEY("counterfactual risk minimization" OR "logged bandit feedback") AND PUBYEAR > 2009 AND PUBYEAR < 2027
```
Results: ____  Date: ____

## G5c (core)

```
TITLE-ABS-KEY("treatment paradox" OR "treatment-masked" OR "label indeterminacy" OR "confounding by indication" OR "counterfactual prediction") AND TITLE-ABS-KEY("machine learning" OR "prediction model" OR "risk prediction") AND PUBYEAR > 2009 AND PUBYEAR < 2027
```
Results: ____  Date: ____

## G6c (core)

```
TITLE-ABS-KEY("performative prediction") AND PUBYEAR > 2009 AND PUBYEAR < 2027
```
Results: ____  Date: ____

## G6d (core)

```
TITLE-ABS-KEY("runaway feedback") AND PUBYEAR > 2009 AND PUBYEAR < 2027
```
Results: ____  Date: ____

## G6e (core)

```
TITLE-ABS-KEY("feedback loop") AND TITLE-ABS-KEY("selective labels" OR "predictive policing" OR "label bias" OR "lending") AND PUBYEAR > 2009 AND PUBYEAR < 2027
```
Results: ____  Date: ____

## G7c (core)

```
TITLE-ABS-KEY("selective labels" OR "missing outcomes" OR "unobserved outcomes" OR "counterfactual risk assessment") AND TITLE-ABS-KEY("fairness") AND PUBYEAR > 2009 AND PUBYEAR < 2027
```
Results: ____  Date: ____

## G8a (supplementary)

```
TITLE-ABS-KEY("unbiased learning to rank" OR "counterfactual learning to rank") AND PUBYEAR > 2009 AND PUBYEAR < 2027
```
Results: ____  Date: ____

## G8b (supplementary)

```
TITLE-ABS-KEY("delayed feedback") AND TITLE-ABS-KEY("conversion rate") AND PUBYEAR > 2009 AND PUBYEAR < 2027
```
Results: ____  Date: ____

## G8c (supplementary)

```
TITLE-ABS-KEY("apple tasting") AND TITLE-ABS-KEY("learning" OR "feedback") AND PUBYEAR > 2009 AND PUBYEAR < 2027
```
Results: ____  Date: ____

## G1x (expansion)

```
TITLE-ABS-KEY("verification bias") AND TITLE-ABS-KEY("machine learning" OR "algorithm" OR "classifier" OR "prediction") AND PUBYEAR > 2009 AND PUBYEAR < 2027
```
Results: ____  Date: ____

## G1y (expansion)

```
TITLE-ABS-KEY("partial feedback") AND TITLE-ABS-KEY("classification" OR "learning") AND PUBYEAR > 2009 AND PUBYEAR < 2027
```
Results: ____  Date: ____

## G2x (expansion)

```
TITLE-ABS-KEY("sample selection" OR "rejected applications" OR "rejected loans") AND TITLE-ABS-KEY("credit scoring" OR "credit risk") AND PUBYEAR > 2009 AND PUBYEAR < 2027
```
Results: ____  Date: ____

## G3x (expansion)

```
TITLE-ABS-KEY("unbiased recommendation" OR "debiased recommendation" OR "inverse propensity" OR "debiasing") AND TITLE-ABS-KEY("recommender" OR "recommendation") AND PUBYEAR > 2009 AND PUBYEAR < 2027
```
Results: ____  Date: ____

## G3y (expansion)

```
TITLE-ABS-KEY("missing not at random") AND TITLE-ABS-KEY("matrix completion") AND PUBYEAR > 2009 AND PUBYEAR < 2027
```
Results: ____  Date: ____

## G3z (expansion)

```
TITLE-ABS-KEY("selection bias") AND TITLE-ABS-KEY("conversion rate" OR "click-through rate") AND PUBYEAR > 2009 AND PUBYEAR < 2027
```
Results: ____  Date: ____

## G3w (expansion)

```
TITLE-ABS-KEY("position bias") AND TITLE-ABS-KEY("click" OR "implicit feedback") AND PUBYEAR > 2009 AND PUBYEAR < 2027
```
Results: ____  Date: ____

## G4x (expansion)

```
TITLE-ABS-KEY("off-policy evaluation" OR "off-policy estimation" OR "offline policy evaluation" OR "off-policy learning") AND TITLE-ABS-KEY("bandit" OR "inverse propensity" OR "importance weighting" OR "doubly robust") AND PUBYEAR > 2009 AND PUBYEAR < 2027
```
Results: ____  Date: ____

## G4y (expansion)

```
TITLE-ABS-KEY("counterfactual learning" OR "offline evaluation") AND TITLE-ABS-KEY("bandit" OR "logged" OR "ranking") AND PUBYEAR > 2009 AND PUBYEAR < 2027
```
Results: ____  Date: ____

## G4z (expansion)

```
TITLE-ABS-KEY("offline contextual bandit" OR "offline contextual bandits" OR "empirical welfare maximization") AND PUBYEAR > 2009 AND PUBYEAR < 2027
```
Results: ____  Date: ____

## G4w (expansion)

```
TITLE-ABS-KEY("policy learning") AND TITLE-ABS-KEY("observational data") AND PUBYEAR > 2009 AND PUBYEAR < 2027
```
Results: ____  Date: ____

## G5x (expansion)

```
TITLE-ABS-KEY("prediction under intervention" OR "prediction under interventions" OR "predictions under interventions" OR "predictions under intervention" OR "treatment drop-in") AND PUBYEAR > 2009 AND PUBYEAR < 2027
```
Results: ____  Date: ____

## G6x (expansion)

```
TITLE-ABS-KEY("feedback loop" OR "feedback loops") AND TITLE-ABS-KEY("recommender systems" OR "recommender system") AND PUBYEAR > 2009 AND PUBYEAR < 2027
```
Results: ____  Date: ____

## G6y (expansion)

```
TITLE-ABS-KEY("outcome performativity" OR "algorithmic confounding") AND PUBYEAR > 2009 AND PUBYEAR < 2027
```
Results: ____  Date: ____

## G7x (expansion)

```
TITLE-ABS-KEY("label bias" OR "sample selection bias" OR "risk assessment instruments") AND TITLE-ABS-KEY("fairness") AND PUBYEAR > 2009 AND PUBYEAR < 2027
```
Results: ____  Date: ____
