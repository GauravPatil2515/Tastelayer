# Dataset register

| Asset | Source and revision | Licence | Status | Permitted use here |
|---|---|---|---|---|
| Font corpus | github.com/google/fonts @ d50d12f162efc7bde4ce60f64b03949c56c9f317 | per family; each record stores it | in use, local only (data/fonts, git-ignored) | render, subset per OFL/Apache terms; keep licence files |
| Development briefs (20) | written for this repo, benchmark/briefs/dev.jsonl | project | synthetic, businesses are fictional | development only, never held-out evaluation |
| Demo briefs (5) | examples/briefs | project | sample copy, not real claims | demonstration |
| anthropic-frontend-design.md | anthropics/skills @ 719bc4d | Apache-2.0 | baseline B2 prompt | include licence and attribution if committed |
| UIClip checkpoint | huggingface biglab/uiclip_jitteredwebsites-2-224-paraphrased | MIT tag | not downloaded | candidate scorer |
| UIClip training data | paper 2404.12500 | not checked | not downloaded | none until checked |
| DesignPref | paper 2511.20513 | paper CC BY 4.0; data terms unknown | download not found | none |
| webdev-arena-preference-10k | huggingface lmarena-ai | not checked | not downloaded | none until checked |
| Visual references | none collected | n/a | retrieval tool reports unavailable | none |
| Human preference votes | none collected | consent required | n/a | no training without permission |

The font licence recorded per family comes from METADATA.pb; families without the
matching licence file are skipped at ingestion.
