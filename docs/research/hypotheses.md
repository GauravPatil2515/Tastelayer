# Hypotheses

All untested. Register the analysis before collecting votes. Unit of analysis is
the brief; account for repeated annotators (clustered bootstrap or mixed model).
Ties count as half; "unsure" is reported separately and excluded.

| ID | Hypothesis | Comparison | Supported if |
|---|---|---|---|
| H1 | TasteLayer output is preferred overall | T vs B2, B3, B4, same model, content, budget | 95% CI of win rate above 0.5 against each, Holm-corrected |
| H2 | It is judged more suitable for the brand | brand aspect | as H1 |
| H3 | Contextual retrieval beats rules alone | T2 vs T1 | CI above 0.5 |
| H4 | Learned ranking beats deterministic ranking | T3 vs T2, held-out brand groups | better pairwise accuracy, CI of difference above 0 |
| H5 | Personalization helps | T4 vs T3 on held-out interactions | as H4 |
| H6 | Diversity penalty lowers cross-project similarity without loss | on vs off | similarity down; preference and audit failures not worse than a preset margin |

The main claim (H1) is dropped if it fails. Only T1 has any implementation today,
and it is not yet wired into the benchmark as a system.
