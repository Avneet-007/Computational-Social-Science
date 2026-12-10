# Do Countries Practice What They Preach?
### Trade talk and trade policy at the United Nations, 2015–2025

Avneet Kaur Sandhu · Plaksha University · Computational Social Science course project (Dec 2026)

This project compares what 16 large economies say about trade in the UN General Debate with the trade measures their governments announce, as recorded by Global Trade Alert (GTA), for every year from 2015 to 2025.

**Research questions**
1. Do countries that act more on trade also talk more about it?
2. Does the stance of a country's trade talk match the openness of its trade measures?
3. Which countries show the largest gap between talk and action, and what do countries talk about when they talk about trade?

**Main findings**
- Trade is a small part of these speeches. The median speech gives it 1.8% of its words, and 35% of speeches never mention it.
- Countries that announce more measures also talk more about trade (Spearman ρ = 0.63 across countries), but not within a country over time (ρ = 0.07).
- 70% of coded trade sentences favour open trade, while 77% of announced measures are restrictive.
- Trade stance is unrelated to openness (ρ = −0.02, n = 16). This holds for border-only measures, with sanctions sentences removed, and speech by speech.
- China, Japan and South Korea show the widest gap between open talk and restrictive measures.

## Repository layout

```
.
├── behavior_side.py          # 1. GTA → openness score per country-year
├── trade_content_check.py    # 2. find trade sentences in the speeches
├── talk_volume.py            # 3. trade sentences per 1,000 words
├── prepare_labeling.py       # 4. blind, shuffled labelling workbook
├── analysis.py               # 6. all comparisons, robustness checks, figures, LaTeX numbers
├── diagrams.py               # 7. framework and pipeline diagrams (draw.io + PNG)
├── requirements.txt
├── outputs/                  # results produced by the scripts (included)
│   ├── trade_labeling_REVIEW.xlsx   # the 369 labelled trade sentences
│   └── results/                     # figures, results.json, LaTeX tables
├── diagrams/                 # .drawio files (open in draw.io) and PNGs
├── paper/                    # IEEE paper source (Overleaf-ready)
└── docs/                     # analysis protocol, codebook and amendment log
```

## Data

The raw data are not included because of their size. Download them from the original sources and put them here:

| File | Source | Put it at |
|---|---|---|
| `interventions.csv` | [Global Trade Alert](https://globaltradealert.org) export: interventions announced 1 Jan 2015 – 12 Oct 2026 | repository root |
| `UNGDC_1946-2025.tar.gz` | UN General Debate Corpus v14, Harvard Dataverse, [doi:10.7910/DVN/0TJX8Y](https://doi.org/10.7910/DVN/0TJX8Y) | extract to `ungdc/` (gives `ungdc/TXT/...`) |

## Setup

Python 3.9 or later.

```bash
pip install -r requirements.txt
mkdir ungdc
tar -xzf UNGDC_1946-2025.tar.gz -C ungdc
```

## Running the pipeline

Run the scripts from the repository root, in this order:

```bash
python behavior_side.py          # 1
python trade_content_check.py    # 2
python talk_volume.py            # 3
python prepare_labeling.py       # 4 (only to rebuild a blank labelling sheet; it will not overwrite)
                                 # 5 labelling (manual, see below)
python analysis.py               # 6 (uses outputs/trade_labeling_REVIEW.xlsx)
python diagrams.py diagrams      # 7
```

Step 6 can read another labelled copy: `python analysis.py outputs/your_file.xlsx`. It writes `outputs/results/results_macros.tex` and `country_table.tex`; copy these and the `fig_*.png` files into `paper/` to update the paper's numbers.

**Expected check numbers**
- Step 1: 176 country-years, mean openness 0.26, correlation with the Red-only version 0.99
- Step 2: 176 speeches, 369 trade sentences
- Step 3: median 0.62 trade sentences per 1,000 words

## Measures

- **Openness** = 1 − R / (R + L) = 1 / (1 + R/L), where R is the number of restrictive measures (GTA Red + Amber) and L the number of liberalising measures (Green) for a country-year. This is GTA's discriminatory-to-liberalising ratio rescaled to 0–1. The repository also reports Red-only and border-measures-only versions.
- **Talk volume** = trade sentences per 1,000 words of a speech.
- **Trade stance** = (O − X) / (O + X + N), pooled by country, where O, X and N are open, restrictive and neutral sentences. It has the same form as the Manifesto Project's left–right index.
- **Divergence** = rank-standardised stance − rank-standardised openness. Positive means a country talks more openly than it acts, relative to the others.

## Labelling

Each trade sentence was labelled open, restrictive, neutral or not-trade, with one theme, following the codebook in `docs/protocol.md` (Appendix B). Sentences were shown shuffled, with the sentence before and after as context. A language model (Claude) proposed first-pass labels with a one-line reason (`outputs/ai_suggestions.csv`), and the author reviewed all 369 against the codebook, changing none. Only one reviewer checked the labels, so no independent-coder reliability figure is reported.

## Protocol

`docs/protocol.md` sets out every analysis rule, the codebook and a dated amendment log. `docs/protocol_PartA_frozen_2026-11-30.md` is the frozen Part A copy, kept unchanged. The rules were frozen before any speech score was compared with any behaviour score.

## Data sources and citation

- Baturo, A., Dasandi, N. & Mikhaylov, S. (2017). Understanding state preferences with text as data: Introducing the UN General Debate corpus. *Research & Politics*.
- Jankin, S., Baturo, A. & Dasandi, N. United Nations General Debate Corpus (UNGDC), v14. Harvard Dataverse, doi:10.7910/DVN/0TJX8Y.
- Global Trade Alert, globaltradealert.org.

The full reference list is in `paper/references.bib`.
