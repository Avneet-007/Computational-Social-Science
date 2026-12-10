# Analysis Protocol: "Do Countries Practice What They Preach?"

**Author:** Avneet Kaur Sandhu
**Draft date:** 26 October 2026
**Status:** PART A FROZEN on 30 November 2026. Part B frozen 5 December 2026 with the amendments logged below.

- **Part A (frozen):** sections 1, 2, 3, 4, 4b, 7 and Appendix A, plus the pairing and standardization rules in section 6.
- **Part B (open):** section 5 (how speeches are scored) and which speech score(s) enter the comparison in section 6. Frozen before any speech is scored and before any speech score is compared with behavior.

**Rule after freezing:** Part A is not changed. If a change becomes unavoidable, it is added to the amendment log at the end with the date and the reason, and the original rule stays visible. Results under both versions are reported.

Section 9 lists which rules have literature support and which are design choices. Design choices are justified in the paper and checked with the robustness runs in section 7.

---

## 1. Data

- **Speeches:** UN General Debate Corpus v14 (doi:10.7910/DVN/0TJX8Y), 2015-2025. One speech per country-year.
- **Trade measures:** Global Trade Alert (GTA) interventions export, announced 2015-01-01 to 2026-10-12.
- **Panel:** 16 countries (USA, CHN, IND, JPN, BRA, CAN, RUS, GBR, KOR, MEX, IDN, TUR, SAU, ZAF, AUS, ARG), 2015-2025 = 176 country-years. 2026 is exploratory only.
- **Excluded countries:** EU members (the EU sets trade policy as a bloc and GTA lists EU measures under all 27 member names); countries missing from the GTA export; UAE (too few measures).

## 2. Behavior side: which GTA rows are used (PART A)

1. Implementation Level = "National" only.
2. Single-country rows only (Implementing Jurisdictions cell has no comma). Multi-country, Subnational, NFI and IFI rows are excluded.
3. Date = Date Announced. Year = announcement year.
4. GTA Evaluation mapping:
   - **Restrictive** = Red + Amber
   - **Liberalising** = Green + rows labelled "Liberalising"
5. Count only the countries in the panel, using a fixed GTA-name to ISO-code mapping table.

## 3. Behavior side: scores (PART A)

**Main score (all measure types)**
Openness = 1 − restrictive ÷ (restrictive + liberalising), per country-year.
Country-years with fewer than 5 measures are excluded.

**Border-measures-only score (robustness)**
Same formula, but only measures of the "border" types listed in Appendix A are counted, on both the restrictive and the liberalising side. Support-type and other regulatory measures are left out.
Same rule: country-years with fewer than 5 border measures are excluded.
Check run on 26 Oct 2026: 156 of 176 country-years meet the rule. The 20 that fail are GBR (4), SAU (10) and ZAF (6), so Saudi Arabia has almost no usable years in this version and is reported as "insufficient data" there.

**Other robustness versions**
- Red-only (Amber counted as neither restrictive nor liberalising).
- Log count of restrictive measures (it captures volume, which the share does not).

**Known limits (state in the paper):** the score is a share, so it ignores volume. Every measure counts equally (no trade-value weights). It depends on GTA's coverage of liberalising versus restrictive measures. It measures announcements, not actual trade barriers. About half or more of restrictive measures are state-support types, which is why the border-only version is run.

## 4. Data flags (PART A)

- **2020 jump flag:** a country is flagged if its 2020 measure count is at least 4 times its 2015-2019 average. Applied on 26 Oct 2026 to all in-scope measures, this flags **GBR, AUS, KOR and USA**. The cause of the jump is unknown (COVID measures or a GTA coverage change are both possible and unchecked). The 4× cut-off is my own choice.
- **China 2025 flag:** restrictive measures fall from 640 (2024) to 157 (2025). Cause unknown, possibly a reporting artifact. China 2025 is kept in the main analysis and flagged.
- Flagged country-years are marked in every figure and table. Time-trend results for flagged countries are described as "interpret with caution."

## 4b. Trade-content check on the speeches (done 23 Nov 2026)

Purpose: check how much the speeches actually talk about trade, before choosing how to score them. Speech side only; no behavior data used.
Script: `trade_content_check.py`. Outputs: `trade_content_by_speech.csv`, `trade_sentences.csv`, `trade_content_check.png`.

- **Rule:** a sentence counts as trade-related if it contains a trade term (trade, tariffs, WTO, protectionism, market access, supply chains, imports/exports, unilateral sanctions, export controls, economic coercion), unless the only match is a non-economic use (arms trade, slave trade, illicit/illegal/drug/wildlife trade, trade unions, trade-offs).
- **Results (176 speeches):** 369 trade sentences in total. Median 1 per speech (mean 2.1, max 15). 62 speeches (35%) have none, and 121 (69%) have two or fewer. Trade sentences are a median 1.8% of a speech's words. Only 21 speeches say "free trade" and 23 mention protectionism.
- **Variation by country:** median trade sentences range from 0 (Saudi Arabia, Turkiye, South Korea) to 5 (USA).
- **Limits:** keyword matching. It misses trade talk that uses none of the terms, and a few matched sentences are only loosely about trade (these get the label "not-trade" during hand-coding).
- **Consequence:** a speech score built only from free-trade vocabulary would be zero or near zero for most speeches. The speech-side design in section 5 is being revised because of this (decision pending).

## 5. Speech side (PART B, DRAFT 30 Nov 2026: "trade-talk" design)

Chosen on 30 Nov 2026 instead of a word-list rhetoric score, because of the trade-content check in 4b. The research question becomes: **How much, and how, do countries talk about trade at the UN, and does it track what they do?** There are three parts.

**5.1 Talk volume (all 176 speeches; no hand labels needed)**
- Talk volume = trade sentences per 1,000 words of the speech, using the 4b rule.
- Robustness: raw count of trade sentences; and the count excluding sentences hand-labeled "not-trade".
- Compared with action volume = total GTA measures (restrictive + liberalising) per country-year, from Part A. Robustness: restrictive measures only.

**5.2 Trade stance (speeches with at least one coded trade sentence)**
- Each of the 369 trade sentences gets one label: open, restrictive, neutral or not-trade (codebook in Appendix B).
- Stance per speech = (open − restrictive) ÷ (open + restrictive + neutral). Range −1 to +1. Not defined for speeches with none of these labels; they are left out, not set to zero.
- Stance per country = the same formula pooled over all its years (main, because most single speeches have only 1-2 trade sentences).
- Compared with openness from Part A.
- Robustness: (a) leaving out sentences with theme "sanctions_coercion"; (b) speech level only for speeches with 2 or more coded sentences.

**5.3 Themes (descriptive only)**
- Each trade sentence also gets one theme (Appendix B). Report counts by theme, year and country. No statistical tests.

**5.4 Coding procedure**
1. Sentences are shuffled (fixed seed) and shown without country or year (`prepare_labeling.py`, `trade_labeling.xlsx`). The key file is not opened until coding is finished.
2. Practice round: code the first 30 sentences, then revise the codebook once if needed.
3. **Part B is frozen after the practice round**, before the remaining 339 sentences are coded. The 30 practice sentences are then re-coded under the frozen codebook.
4. Reliability (single coder): at least 3 days after finishing, re-code a random 50 sentences without looking at the first labels. Report percent agreement and Krippendorff's alpha for the label. If alpha is below 0.667, report this as a limitation and present stance results as tentative.
5. No speech score is compared with any behavior score until all coding and the reliability check are finished.

**5.5 Transcription check**
- Compare trade sentences per 1,000 words for 2024-2025 (machine-translated or transcribed) with 2015-2023. Descriptive only, reported as a data-quality check.

## 6. Comparison (pairing and standardization frozen in PART A; speech score set in PART B)

- **Pairing (frozen):** speech year Y vs behavior year Y (primary). Speech Y vs behavior Y+1 is a stretch goal.
- **Standardization (frozen, rank-based):** convert each speech score and the openness score to ranks across all valid country-years (ties get the average rank), then standardize the ranks to mean 0 and standard deviation 1 (rz).
- **Divergence** = rz(speech score) − rz(openness). High = talks more openly than it acts. Which speech score(s) are used is decided in Part B.
- **Speech scores used (Part B):**
  - Talk volume vs action volume: Spearman rank correlation, pooled over country-years and at country level (country averages, n = 16).
  - Trade stance vs openness: Spearman rank correlation at country level (main) and at speech level (secondary).
  - Divergence ranking = rz(country stance) − rz(country mean openness), 16 countries.
- **Reporting:** (a) country-level results and the divergence ranking; (b) within-country change over time, only for talk volume, since stance is too sparse by year.
- **Feb 2026 test:** dropped. The 2026 speeches are not in the corpus. Mentioned as future work.

## 7. Robustness runs (kept to this list)

1. Main score vs border-only score.
2. Main score vs Red-only.
3. Time-trend and ranking results with the flagged countries' time trends and China 2025 removed.

If time is short, drop in this order: Y+1 pairing, theme section (5.3). Never drop: freezing this protocol, the reliability re-coding (5.4), the divergence ranking. *(Amended 30 Nov 2026, see amendment log.)*

## 8. What is not decided yet

- Part B is drafted (section 5, Appendix B) and is frozen after the 30-sentence practice round.
- The cause of the 2020 jump and the China 2025 drop (handled by flags; not required for the analysis).

Settled at the Part A freeze: the panel is fixed at the 16 countries in section 1. GTA will not be re-exported to add countries.

---

## 9. Literature grounding for each step (checked 25 Nov 2026)

"Supported" = a published source backs the step. "Partly" = a source backs the idea but not my exact rule. "Design choice" = no source; justify and robustness-check. Details marked (check) were not fully confirmed from a publisher page.

| Step | Status | Source(s) |
|---|---|---|
| Speeches as a measure of state positions | Supported | Baturo, Dasandi & Mikhaylov 2017; Jankin, Baturo & Dasandi 2025 |
| Comparing words with actions (core question) | Supported (theory) | Krasner 1999; Brunsson 1989; Fearon 1997; Hafner-Burton & Tsutsui 2005 |
| Closest precedent: trade pledges vs GTA-measured actions | Supported | Evenett 2013 (GTA 14th report on G20 standstill pledge) |
| Prior UNGD links to other behavior (gap statement) | Supported | Mitra 2024; Hosli & Kantorowicz 2024 |
| GTA as behavior data | Supported | GTA coverage/methodology page; Juhász, Lane, Oehlsen & Pérez 2022 |
| Red = "almost certainly discriminates", Amber = "likely discriminates", Green = "liberalises"; Amber + Red treated as restrictive | Supported | GTA coverage/methodology page (GTA itself groups Amber and Red as restrictive) |
| Subsidies dominate GTA counts; tariffs are a minor lever; so a border-only version | Partly | Juhász et al. 2022 (subsidies ~35% vs tariffs ~19% of GTA observations; tariffs "not the main policy lever" for industrial policy) |
| Openness = liberalising share of measures | Partly | GTA's own reports compare discriminatory with liberalising measures as a ratio (Evenett 2014: "more than three to one" for the G20). Openness = 1 ÷ (1 + that ratio), so it is the same comparison rescaled to 0-1; the rescaling and its per-country-year use are mine |
| External check on openness (optional) | Supported | Fraser Institute, Economic Freedom of the World, Area 4 "Freedom to trade internationally" (annual, to 2024); a widely used established index |
| 5-measure minimum, 4× flag rule | Design choice | None |
| 2020 jump may partly reflect COVID measures | Partly | Evenett, Fiorini, Fritz et al. 2022 (GTA recorded 645+ COVID-related trade measures in 2020 on medical and food products alone) |
| China 2025 drop may be a reporting lag | Partly | Evenett 2013 VoxEU summary adjusts counts "for reporting lags"; Juhász et al. 2022 note recent years may be backfilled |
| Counts are unweighted; richer countries may be better covered | Supported (limitation) | Juhász et al. 2022 |
| Trade-content check via keyword search, and its limits | Supported | King, Lam & Roberts 2017 (keyword lists miss relevant text); Watanabe & Zhou 2020; Baturo & Gray 2024 (word-seeded measures of "global agenda" talk in UNGD) |
| Dictionary scoring of speeches | Supported | Grimmer & Stewart 2013; Young & Soroka 2012; Laver, Benoit & Garry 2003 (Wordscores, as an alternative) |
| Validating automated scores against human reading | Supported | Grimmer & Stewart 2013 ("validate, validate, validate") |
| Keyword extraction + hand-coding of stance on the economic order in UNGD speeches (closest methodological precedent) | Supported | Kentikelenis & Voeten 2021 (dictionary finds passages on GATT/WTO, IMF, World Bank, free trade; passages hand-coded from exit to endorsement; 1970-2018; openness enters only as a structural index, KOF) |
| Hand-coding trade sentences + re-coding a subsample | Supported | Krippendorff 2018; Mikhaylov, Laver & Benoit 2012 (human coding errors are real, so reliability must be reported) |
| Rank-based standardization for the gap | Partly | Conover & Iman 1981 (rank transformation) (check pages) |

**References (verified unless marked)**
- Baturo, A., Dasandi, N. & Mikhaylov, S. (2017). Understanding state preferences with text as data: Introducing the UN General Debate corpus. *Research & Politics*, 4(2). doi:10.1177/2053168017712821
- Baturo, A. & Gray, J. (2024). Leaders in the United Nations General Assembly: Revitalization or politicization? *Review of International Organizations*, 19(4), 721-752. doi:10.1007/s11558-023-09524-1
- Brunsson, N. (1989). *The Organization of Hypocrisy: Talk, Decisions and Actions in Organizations*. Wiley.
- Conover, W. J. & Iman, R. L. (1981). Rank transformations as a bridge between parametric and nonparametric statistics. *The American Statistician*, 35(3). (check pages)
- Evenett, S. J. (2013). *What Restraint? Five Years of G20 Pledges on Trade*. 14th Global Trade Alert Report. CEPR/GTA.
- Evenett, S. J. (2014). *The Global Trade Disorder: The 16th GTA Report*. CEPR Press.
- Evenett, S. J. & Fritz, J. (2015). *The Tide Turns? Trade, Protectionism, and Slowing Global Growth* (18th GTA Report). CEPR Press.
- Fraser Institute (2026). *Economic Freedom of the World: 2026 Annual Report* (data to 2024).
- Kee, H. L., Nicita, A. & Olarreaga, M. (2009). Estimating trade restrictiveness indices. *Economic Journal*, 119(534), 172-199.
- Evenett, S., Fiorini, M., Fritz, J., Hoekman, B., Lukaszuk, P., Rocha, N., Ruta, M., Santi, F. & Shingal, A. (2022). Trade policy responses to the COVID-19 pandemic crisis: Evidence from a new data set. *The World Economy*, 45(2), 342-364. doi:10.1111/twec.13119
- Fearon, J. D. (1997). Signaling foreign policy interests: Tying hands versus sinking costs. *Journal of Conflict Resolution*, 41(1), 68-90.
- Global Trade Alert. Coverage and methodology page, globaltradealert.org/coverage (accessed 25 Nov 2026).
- Grimmer, J. & Stewart, B. M. (2013). Text as data: The promise and pitfalls of automatic content analysis methods for political texts. *Political Analysis*, 21(3), 267-297. doi:10.1093/pan/mps028
- Hafner-Burton, E. M. & Tsutsui, K. (2005). Human rights in a globalizing world: The paradox of empty promises. *American Journal of Sociology*, 110(5), 1373-1411.
- Hosli, M. O. & Kantorowicz, J. (2024). The European Union in the annual United Nations General Assembly Debates. *Contemporary Politics*. doi:10.1080/13569775.2024.2387424 (check journal, volume, findings)
- Jankin, S., Baturo, A. & Dasandi, N. (2025). Words to unite nations: The complete United Nations General Debate Corpus, 1946-present. *Journal of Peace Research*, 62(4), 1339-1351. doi:10.1177/00223433241275335
- Juhász, R., Lane, N., Oehlsen, E. & Pérez, V. C. (2022). The who, what, when, and how of industrial policy: A text-based approach. Working paper (NBER conference version, Dec 2022). (check final venue)
- Kentikelenis, A. & Voeten, E. (2021). Legitimacy challenges to the liberal world order: Evidence from United Nations speeches, 1970-2018. *Review of International Organizations*, 16(4), 721-754. doi:10.1007/s11558-020-09404-y
- King, G., Lam, P. & Roberts, M. E. (2017). Computer-assisted keyword and document set discovery from unstructured text. *American Journal of Political Science*, 61(4), 971-988.
- Krasner, S. D. (1999). *Sovereignty: Organized Hypocrisy*. Princeton University Press.
- Krippendorff, K. (2018). *Content Analysis: An Introduction to Its Methodology* (4th ed.). SAGE.
- Laver, M., Benoit, K. & Garry, J. (2003). Extracting policy positions from political texts using words as data. *American Political Science Review*, 97(2), 311-331.
- Mikhaylov, S., Laver, M. & Benoit, K. R. (2012). Coder reliability and misclassification in the human coding of party manifestos. *Political Analysis*, 20(1), 78-91. doi:10.1093/pan/mpr047
- Mitra, A. (2024). Words that matter: A machine learning analysis of United Nations General Assembly speeches and their influence on aid allocation. *Research & Politics*. doi:10.1177/20531680241272626 (check volume)
- Watanabe, K. & Zhou, Y. (2020). Theory-driven analysis of large corpora: Semisupervised topic classification of the UN speeches. *Social Science Computer Review*. doi:10.1177/0894439320907027
- Young, L. & Soroka, S. (2012). Affective news: The automated coding of sentiment in political texts. *Political Communication*, 29(2), 205-231. doi:10.1080/10584609.2012.671234 (check pages)

---

## Appendix A: measure-type classification (author to check)

Types are the GTA "Intervention Type" values found in the 16 countries, 2015-2025. This classification is mine and needs the author's review.

**Border measures (counted in the border-only score)**
Import tariff; Import tariff quota; Minimum import price (tariff-based); Minimum import price (absolute floor); Import licensing requirement; Export licensing requirement; Export tax; Export ban; Export quota; Export tariff quota; Import ban; Import quota; Internal taxation of imports; Anti-dumping; Anti-subsidy; Anti-circumvention; Safeguard; Special safeguard; Other import charges; Import-related non-tariff measure, nes; Export-related non-tariff measure, nes; Import monitoring; Port restriction; Selective import channel restriction; Export price benchmark.

**State support (counted only in the main score)**
Financial grant; State aid, unspecified; State aid, nes; Tax or social insurance relief; Production subsidy; State loan; Price stabilisation; Loan guarantee; Debt purchase; Equity stake; Tax-based export incentive; Other export incentive; Interest payment subsidy; Trade finance; Lending support; In-kind grant; FDI: Financial incentive; Export subsidy; Financial investment support; Financial assistance in foreign market; Local content incentive; Local value added incentive; Local operations incentive; Local labour incentive; Import incentive.

**Other regulatory measures (counted only in the main score)**
Public procurement localisation; Public procurement preference margin; Public procurement, nes; Public procurement access; Controls on commercial transactions and investment instruments; FDI: Entry and ownership rule; FDI: Treatment and operations, nes; Labour market access; Instrument unclear; Local content requirement; Localisation, nes; Local operations requirement; Local labour requirement; Foreign customer limit; Local supply requirement for exports; Corporate control order; Controls on credit operations; Post-migration treatment; Control on personal transactions; Intellectual property protection; Trade payment measure; Repatriation & surrender requirements; Distribution restriction; Local value added requirement.

---

**Freeze record**
Part A frozen on: 30 November 2026 (Avneet Kaur Sandhu)   Part B frozen on: 5 December 2026

**Amendment log**
- 30 Nov 2026, section 7, last paragraph. Original: "If time is short, drop in this order: Y+1 pairing, second scoring method, Feb 2026 test. Never drop: freezing this protocol, the 20-speech validation, the divergence ranking." New: "If time is short, drop in this order: Y+1 pairing, theme section (5.3). Never drop: freezing this protocol, the reliability re-coding (5.4), the divergence ranking." Reason: the Part B design chosen on the same day replaces the 20-speech word-list validation with hand-coding plus a re-coding check, has no second scoring method, and drops the Feb 2026 test. Robustness runs 1-3 are unchanged. Behavior-side results are unaffected.

- 5 Dec 2026, section 5.4 (coding procedure). Original: author hand-codes all sentences after a 30-sentence practice round; Part B frozen after the practice round; reliability by re-coding 50 sentences at least 3 days later (Krippendorff's alpha). New: an AI model (Claude) suggested a label, theme and one-line reason for every sentence using the Appendix B codebook; the author reviews each suggestion and changes it where she disagrees, marking reviewed rows. Reported reliability: number of rows reviewed, share of labels changed, and Cohen's kappa between suggestion and final label. Practice round and 3-day re-coding dropped. Reason: submission deadline. The codebook, the stance formula and all comparison rules are unchanged. Disclosed in the paper's Methodology and Limitations.
- 5 Dec 2026, section 5.2 and 6, clarification only: within-country association for talk volume is measured by ranking both series within each country and correlating the ranks; divergence ranks ties with the "min" method; countries with fewer than 10 coded sentences are marked.

---

## Appendix B: codebook for trade sentences (Part B)

**Label** (the stance of the speaker's own government in the sentence)
- **open:** supports open, free or rules-based trade, market access or lower barriers; or criticizes protectionism, tariffs, trade wars or unilateral trade restrictions (including calls to lift sanctions or blockades).
- **restrictive:** supports or defends tariffs, trade restrictions, self-reliance, import substitution, export controls or sanctions; or argues the trading system is unfair in order to justify protecting its own economy.
- **neutral:** mentions trade without taking a side, or the position is unclear even with context.
- **not-trade:** the keyword matched, but the sentence is not about trade policy.

**Rules**
1. Label the government's own position, not positions it reports or criticizes.
2. Use the sentences before and after only to understand; label the middle sentence.
3. Mixed sentences get the dominant label; if balanced, neutral with note "mixed".
4. WTO reform: open if the aim is to strengthen the trading system; restrictive if the aim is to escape rules to protect its own economy; neutral if unclear.
5. Sanctions: calling to lift them = open; defending or imposing them = restrictive; always theme "sanctions_coercion".
6. When unsure, choose neutral and write the reason in note.

**Theme** (one per sentence): wto_rules; protectionism; sanctions_coercion; supply_chains; development; agreements; other.
- 5 Dec 2026, section 5.4 (coding procedure), outcome. The author reviewed all 369 AI-suggested labels against the codebook and changed none. Only one person reviewed, so no independent-coder reliability figure is reported; the paper names independent human coding as the next step.
