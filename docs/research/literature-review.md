# Literature review

Inspected 2027-01-02 from arXiv HTML (v1 of each). These notes come from targeted
passages, not a cover-to-cover reading; check the paper before citing a number.

## UIClip (arXiv 2404.12500v1, CC BY 4.0)

CLIP B/32 fine-tuned to score UI design quality against a description. Over 2.3M
UI/text pairs, more than 99.9% synthetic (jittered defects), plus about 1.2K
designer ratings. Reported rater agreement alpha 0.37; best variant 75.12% average
pairwise accuracy; adding the human ratings slightly lowered it (73.88%). The
authors note the jitter heuristics may not match real defect distributions.
Released checkpoint biglab/uiclip_jitteredwebsites-2-224-paraphrased is tagged MIT.
Use for us: a baseline scorer to test against human votes, not ground truth.

## DesignPref (arXiv 2511.20513v1, CC BY 4.0)

12K pairwise comparisons of generated UIs by 20 professional designers, with
rationales. Binary-preference Krippendorff alpha 0.248. Personalized models
predicted individual preferences better than a pooled model trained on 20 times
more data. We did not find a public dataset download (no release link in the
searched passages; Hugging Face dataset search for "DesignPref" returned nothing).
Use for us: expect low agreement; model annotator identity; power the study accordingly.

## Design homogenization in web vibe coding (arXiv 2603.13036v1, CC BY 4.0)

Qualitative analysis: 63 sources (13 academic, 50 grey) and tool walkthroughs.
Argues homogenization comes partly from interaction design that favours speed, and
proposes "productive friction" (ask about assumptions, present alternatives). It
does not measure homogenization quantitatively and calls for empirical work.

## WebGen-R1 (arXiv 2604.20398v1, arXiv non-exclusive licence)

RL on a 7B code model for multi-page sites with cascaded structural and
VLM-judged aesthetic rewards. Reports valid render ratio 30.56% to 95.89% and
functional success 1.59% to 29.21%. Aesthetic scores come from model judges, so
they are not evidence of human preference.

## Visual font pairing (arXiv 1811.08015v1, arXiv non-exclusive licence)

Learns pairing from header/body pairs mined from PDFs, using DeepFont features,
with dual-space k-NN and asymmetric similarity metric learning. Measures retrieval
precision/recall against mined pairs. Print PDF conventions may not transfer to web UI.

## Pretrained encoders to test (not evaluated)

- facebook/dinov2-small @ ed25f3a31f01632728cabb09d1542f84ab7b0056, Apache-2.0
- google/siglip-base-patch16-224 @ 7fd15f0689c79d79e38b1c2e2e2370a7bf2761ed, Apache-2.0

Neither is known to suit font discrimination; compare with handcrafted metrics.

## Not yet covered

The broader search on computational typography, aesthetic ranking and design
personalization has not been done. UICrit and WebGen-Bench are known only through
citations in the papers above.
