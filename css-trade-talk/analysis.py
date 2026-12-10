"""
Final analysis for "Do Countries Practice What They Preach?" (protocol sections 5-7).

Run AFTER: behavior_side.py, trade_content_check.py, talk_volume.py, and the
labeling of trade sentences.

Usage:
    python analysis.py                                   # uses outputs/trade_labeling_REVIEW.xlsx
    python analysis.py outputs/my_reviewed_file.xlsx     # any labeled copy

Inputs (all in outputs/ unless noted):
    behavior_countryyear.csv, talk_volume_by_speech.csv, trade_sentence_key.csv,
    the labeled workbook, and interventions.csv (project folder, for the border-only score)

Outputs (outputs/results/):
    results.json             every number reported in the paper
    results_macros.tex       the same numbers as LaTeX macros (copy into the Overleaf project)
    country_table.csv        country-level talk, stance, openness and divergence
    label_counts.csv, themes_by_year.csv, robustness.csv
    fig_stance_openness.png, fig_themes.png
"""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

OUT = "outputs"
RES = os.path.join(OUT, "results")
os.makedirs(RES, exist_ok=True)
LABEL_FILE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(OUT, "trade_labeling_REVIEW.xlsx")
GTA_CSV = "interventions.csv"

COUNTRIES = {
    "USA": "United States of America", "CHN": "China", "IND": "India", "JPN": "Japan",
    "BRA": "Brazil", "CAN": "Canada", "RUS": "Russia", "GBR": "United Kingdom",
    "KOR": "Republic of Korea", "MEX": "Mexico", "IDN": "Indonesia", "TUR": "Turkiye",
    "SAU": "Saudi Arabia", "ZAF": "South Africa", "AUS": "Australia", "ARG": "Argentina",
}
FLAG_2020 = ["GBR", "AUS", "KOR", "USA"]          # protocol section 4
BORDER_TYPES = [                                  # protocol Appendix A
    "Import tariff", "Import tariff quota", "Minimum import price (tariff-based)",
    "Minimum import price (absolute floor)", "Import licensing requirement",
    "Export licensing requirement", "Export tax", "Export ban", "Export quota",
    "Export tariff quota", "Import ban", "Import quota", "Internal taxation of imports",
    "Anti-dumping", "Anti-subsidy", "Anti-circumvention", "Safeguard", "Special safeguard",
    "Other import charges", "Import-related non-tariff measure, nes",
    "Export-related non-tariff measure, nes", "Import monitoring", "Port restriction",
    "Selective import channel restriction", "Export price benchmark",
]
R = {}   # every reported number goes here


def rz(s):
    """Rank-based z-score (protocol section 6): average ranks, then mean 0, sd 1."""
    r = s.rank(method="average")
    return (r - r.mean()) / r.std(ddof=0)


def spear(x, y, name):
    m = pd.concat([x, y], axis=1).dropna()
    rho, p = spearmanr(m.iloc[:, 0], m.iloc[:, 1])
    n = len(m)
    # 95% interval via Fisher z with the Fieller et al. (1957) standard error for Spearman
    z, se = np.arctanh(np.clip(rho, -0.999, 0.999)), 1.06 / np.sqrt(max(n - 3, 1))
    lo, hi = np.tanh(z - 1.96 * se), np.tanh(z + 1.96 * se)
    R[name] = {"rho": round(float(rho), 2), "p": round(float(p), 3), "n": int(n),
               "ci_low": round(float(lo), 2), "ci_high": round(float(hi), 2)}
    return R[name]


# ============================================================ 1. LOAD
beh = pd.read_csv(os.path.join(OUT, "behavior_countryyear.csv"))
talk = pd.read_csv(os.path.join(OUT, "talk_volume_by_speech.csv"))
key = pd.read_csv(os.path.join(OUT, "trade_sentence_key.csv"))

lab = pd.read_excel(LABEL_FILE, sheet_name="Label")
lab.columns = [c.split(" (")[0] for c in lab.columns]           # 'reviewed (type y)' -> 'reviewed'
lab = lab.merge(key[["id", "iso", "year"]], on="id", how="left")
assert len(lab) == 369 and lab.iso.notna().all(), "Labeling file does not match the sentence key"
lab["label"] = lab["label"].astype(str).str.strip().str.lower()
assert lab.label.isin(["open", "restrictive", "neutral", "not-trade"]).all(), \
    f"Unlabeled or invalid rows: {lab.loc[~lab.label.isin(['open','restrictive','neutral','not-trade']), 'id'].tolist()[:10]}"

# ============================================================ 2. LABELS AND RELIABILITY
R["labels"] = lab.label.value_counts().to_dict()
lab.label.value_counts().rename_axis("label").reset_index(name="n").to_csv(
    os.path.join(RES, "label_counts.csv"), index=False)

if "reviewed" in lab.columns and "ai_label" in lab.columns:
    reviewed = lab["reviewed"].astype(str).str.strip().str.lower().eq("y")
    changed = lab["label"] != lab["ai_label"].astype(str).str.lower()
    # Cohen's kappa between AI suggestion and final label
    cats = ["open", "restrictive", "neutral", "not-trade"]
    a, b = lab["ai_label"].astype(str).str.lower(), lab["label"]
    po = (a == b).mean()
    pe = sum((a == c).mean() * (b == c).mean() for c in cats)
    kappa = (po - pe) / (1 - pe) if pe < 1 else 1.0
    R["review"] = {"reviewed": int(reviewed.sum()), "total": len(lab),
                   "labels_changed": int(changed.sum()),
                   "pct_changed": round(float(100 * changed.mean()), 1),
                   "themes_changed": int((lab["theme"] != lab["ai_theme"]).sum()),
                   "kappa_ai_vs_final": round(float(kappa), 2)}

# ============================================================ 3. TALK VOLUME vs ACTION VOLUME (5.1)
nontrade = lab[lab.label == "not-trade"].groupby(["iso", "year"]).size().rename("n_nontrade")
cy = beh.merge(talk, on=["iso", "year"], how="inner").merge(
    nontrade, on=["iso", "year"], how="left").fillna({"n_nontrade": 0})
cy["talk_excl_nontrade"] = (cy.trade_sentences - cy.n_nontrade) / cy.words * 1000
cy["flagged"] = (cy.iso.isin(FLAG_2020) & (cy.year >= 2020)) | ((cy.iso == "CHN") & (cy.year == 2025))
assert len(cy) == 176

spear(cy.talk_per_1000, cy.total, "talk_vs_measures_pooled")
cmean = cy.groupby("iso").agg(talk=("talk_per_1000", "mean"), measures=("total", "mean"),
                              restr=("restr", "mean"), openness=("openness", "mean"))
spear(cmean.talk, cmean.measures, "talk_vs_measures_country")
rob = []
rob.append(("Talk vs measures, pooled (main)", R["talk_vs_measures_pooled"]))
rob.append(("  raw trade-sentence count", spear(cy.trade_sentences, cy.total, "rob_talk_count")))
rob.append(("  excluding 'not-trade' sentences", spear(cy.talk_excl_nontrade, cy.total, "rob_talk_excl_nontrade")))
rob.append(("  restrictive measures only", spear(cy.talk_per_1000, cy.restr, "rob_talk_vs_restr")))
nf = cy[~cy.flagged]
rob.append(("  flagged country-years removed", spear(nf.talk_per_1000, nf.total, "rob_talk_unflagged")))
rob.append(("Talk vs measures, country means", R["talk_vs_measures_country"]))
# Within-country: rank both series within each country, then correlate (protocol 6, reporting b)
within = cy.groupby("iso")[["talk_per_1000", "total"]].rank()
rob.append(("  within-country ranks", spear(within.talk_per_1000, within.total, "talk_vs_measures_within")))

# ============================================================ 4. BORDER-ONLY OPENNESS (robustness 1)
g = pd.read_csv(GTA_CSV, usecols=["GTA Evaluation", "Implementing Jurisdictions",
                                  "Implementation Level", "Date Announced", "Intervention Type"])
g["year"] = pd.to_datetime(g["Date Announced"], errors="coerce").dt.year
inv = {v: k for k, v in COUNTRIES.items()}
g = g[(g["Implementation Level"] == "National")
      & (~g["Implementing Jurisdictions"].str.contains(",", na=False))
      & g["Implementing Jurisdictions"].isin(inv) & g.year.between(2015, 2025)
      & g["Intervention Type"].isin(BORDER_TYPES)].copy()
g["iso"] = g["Implementing Jurisdictions"].map(inv)
g["restr"] = g["GTA Evaluation"].isin(["Red", "Amber"])
g["lib"] = g["GTA Evaluation"].isin(["Green", "Liberalising"])
bc = g.groupby(["iso", "year"]).agg(b_restr=("restr", "sum"), b_lib=("lib", "sum")).reset_index()
bc["b_total"] = bc.b_restr + bc.b_lib
bc = bc[bc.b_total >= 5]                                    # same 5-measure rule
R["border_valid_country_years"] = int(len(bc))
bc_country = bc.groupby("iso").apply(lambda d: 1 - d.b_restr.sum() / d.b_total.sum()).rename("openness_border")

# ============================================================ 5. TRADE STANCE vs OPENNESS (5.2)
coded = lab[lab.label.isin(["open", "restrictive", "neutral"])].copy()


def stance(d):
    return (d.eq("open").sum() - d.eq("restrictive").sum()) / len(d)


st = coded.groupby("iso").agg(stance=("label", stance), n_coded=("label", "size"),
                              n_open=("label", lambda d: d.eq("open").sum()),
                              n_restr=("label", lambda d: d.eq("restrictive").sum()))
st_nosanc = coded[coded.theme != "sanctions_coercion"].groupby("iso").label.apply(stance).rename("stance_nosanc")
ctry = cmean.join(st, how="left").join(st_nosanc).join(bc_country)
ctry["pooled_openness"] = beh.groupby("iso").apply(lambda d: 1 - d.restr.sum() / d.total.sum())
ctry = ctry.reindex(sorted(COUNTRIES))

spear(ctry.stance, ctry.openness, "stance_vs_openness_country")
rob.append(("Stance vs openness, country (main)", R["stance_vs_openness_country"]))
rob.append(("  border-only openness", spear(ctry.stance, ctry.openness_border, "rob_stance_border")))
rob.append(("  sanctions sentences removed", spear(ctry.stance_nosanc, ctry.openness, "rob_stance_nosanc")))
rob.append(("  pooled (not averaged) openness", spear(ctry.stance, ctry.pooled_openness, "rob_stance_pooledopen")))

sp = coded.groupby(["iso", "year"]).agg(stance=("label", stance), n=("label", "size")).reset_index()
sp = sp.merge(beh[["iso", "year", "openness"]], on=["iso", "year"])
R["speeches_with_stance"] = int(len(sp))
rob.append(("Stance vs openness, speech level", spear(sp.stance, sp.openness, "stance_vs_openness_speech")))
sp2 = sp[sp.n >= 2]
rob.append(("  speeches with 2+ coded sentences", spear(sp2.stance, sp2.openness, "rob_stance_speech_2plus")))

# Divergence ranking (protocol 6): rz(stance) - rz(openness), across the 16 countries
ctry["divergence"] = rz(ctry.stance) - rz(ctry.openness)
ctry["divergence_border"] = rz(ctry.stance) - rz(ctry.openness_border)
ctry = ctry.sort_values("divergence", ascending=False)
ctry["rank"] = ctry.divergence.round(6).rank(ascending=False, method="min").astype(int)   # ties share a rank
ctry["few_sentences"] = ctry.n_coded < 10                       # interpret with caution
ctry.round(3).to_csv(os.path.join(RES, "country_table.csv"))
R["divergence_rank_corr_border"] = round(float(spearmanr(ctry.divergence, ctry.divergence_border,
                                                         nan_policy="omit")[0]), 2)
R["top3_divergence"] = ctry.index[:3].tolist()
R["bottom3_divergence"] = ctry.index[-3:].tolist()
R["share_open_of_coded"] = round(float((coded.label == "open").mean()), 2)
R["countries_stance_above_half"] = int((ctry.stance > 0.5).sum())
R["countries_negative_stance"] = ctry.index[ctry.stance < 0].tolist()
R["countries_few_sentences"] = ctry.index[ctry.n_coded < 10].tolist()

pd.DataFrame([{"check": k, **v} for k, v in rob]).to_csv(os.path.join(RES, "robustness.csv"), index=False)

# ============================================================ 6. THEMES (5.3)
tt = lab[lab.label != "not-trade"]
themes_year = pd.crosstab(tt.year, tt.theme)
themes_year.to_csv(os.path.join(RES, "themes_by_year.csv"))
R["themes"] = tt.theme.value_counts().to_dict()
R["restrictive_by_country"] = coded[coded.label == "restrictive"].iso.value_counts().to_dict()

# ============================================================ 7. FIGURES
INK, MUTED, ACCENT, GRID = "#1f2328", "#6e7781", "#2f6fb3", "#d0d7de"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": MUTED,
                     "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED})

fig, ax = plt.subplots(1, 2, figsize=(10, 4.2), gridspec_kw={"width_ratios": [1.25, 1]})
a = ax[0]
a.axhline(0, color=GRID, lw=1, zorder=0)
a.scatter(ctry.openness, ctry.stance, s=30 + ctry.n_coded * 2, color=ACCENT, alpha=.85,
          edgecolor="white", linewidth=1.5, zorder=2)
for iso, r in ctry.iterrows():
    a.annotate(iso, (r.openness, r.stance), xytext=(4, 3), textcoords="offset points", fontsize=8, color=INK)
a.set_xlabel("Mean openness score (share of measures that are liberalising)")
a.set_ylabel("Trade stance in UN speeches (−1 restrictive, +1 open)")
rho = R["stance_vs_openness_country"]
a.set_title(f"Stance vs openness by country (Spearman ρ = {rho['rho']}, n = {rho['n']})",
            fontsize=9, color=INK, loc="left")
a.grid(axis="both", color=GRID, lw=.5); a.set_axisbelow(True)
for s in ("top", "right"):
    a.spines[s].set_visible(False)
b = ax[1]
d = ctry.divergence.sort_values()
b.barh(d.index, d.values, color=[ACCENT if v > 0 else MUTED for v in d.values], height=.65)
b.axvline(0, color=INK, lw=.8)
b.set_xlabel("Divergence = rz(stance) − rz(openness)")
b.set_title("Talks more openly than it acts →", fontsize=9, color=INK, loc="left")
b.grid(axis="x", color=GRID, lw=.5); b.set_axisbelow(True)
for s in ("top", "right"):
    b.spines[s].set_visible(False)
plt.tight_layout()
plt.savefig(os.path.join(RES, "fig_stance_openness.png"), dpi=200)
plt.close()

order = ["wto_rules", "protectionism", "agreements", "development", "supply_chains",
         "sanctions_coercion", "other"]
shades = ["#0b3d6b", "#2f6fb3", "#5b95d0", "#8db8e3", "#bcd6ee", "#e0a458", "#c9ced4"]
ty = themes_year.reindex(columns=order, fill_value=0)
fig, a = plt.subplots(figsize=(10, 3.2))
bottom = np.zeros(len(ty))
for col, c in zip(order, shades):
    a.bar(ty.index.astype(str), ty[col], bottom=bottom, color=c, label=col.replace("_", " "),
          edgecolor="white", linewidth=1)
    bottom += ty[col].values
a.set_ylabel("Trade sentences")
a.set_title("Themes of trade sentences by year (not-trade sentences excluded)", fontsize=9, color=INK, loc="left")
a.legend(ncol=7, fontsize=7.5, frameon=False, loc="upper center", bbox_to_anchor=(.5, -.12))
for s in ("top", "right"):
    a.spines[s].set_visible(False)
a.grid(axis="y", color=GRID, lw=.5); a.set_axisbelow(True)
plt.tight_layout()
plt.savefig(os.path.join(RES, "fig_themes.png"), dpi=200)
plt.close()

# ============================================================ 8. SAVE NUMBERS
R["label_file"] = os.path.basename(LABEL_FILE)
with open(os.path.join(RES, "results.json"), "w") as f:
    json.dump(R, f, indent=2, default=str)


def mac(name, val):
    return f"\\newcommand{{\\{name}}}{{{val}}}\n"


def rho_txt(k):
    v = R[k]
    p = "<0.001" if v["p"] < 0.001 else f"={v['p']:.3f}".replace("=0.", "=0.")
    return f"$\\rho={v['rho']:.2f}$, $p{p}$, $n={v['n']}$"


NAMES = {"USA": "United States", "CHN": "China", "IND": "India", "JPN": "Japan", "BRA": "Brazil",
         "CAN": "Canada", "RUS": "Russia", "GBR": "United Kingdom", "KOR": "South Korea", "MEX": "Mexico",
         "IDN": "Indonesia", "TUR": "Turkiye", "SAU": "Saudi Arabia", "ZAF": "South Africa",
         "AUS": "Australia", "ARG": "Argentina"}


def nm(lst):
    lst = [("the " if i in ("USA", "GBR") else "") + NAMES[i] for i in lst]
    return lst[0] if len(lst) == 1 else ", ".join(lst[:-1]) + " and " + lst[-1]


with open(os.path.join(RES, "results_macros.tex"), "w") as f:
    f.write("% Generated by analysis.py -- do not edit by hand. Rerun analysis.py and re-upload.\n")
    lc = R["labels"]
    f.write(mac("NOpen", lc.get("open", 0)) + mac("NRestr", lc.get("restrictive", 0))
            + mac("NNeutral", lc.get("neutral", 0)) + mac("NNotTrade", lc.get("not-trade", 0)))
    f.write(mac("NCoded", int(len(coded))) + mac("NSpeechStance", R["speeches_with_stance"]))
    for k, m in [("talk_vs_measures_pooled", "TalkPooled"), ("talk_vs_measures_country", "TalkCountry"),
                 ("talk_vs_measures_within", "TalkWithin"), ("rob_talk_unflagged", "TalkUnflagged"),
                 ("rob_talk_vs_restr", "TalkRestr"), ("stance_vs_openness_country", "StanceCountry"),
                 ("rob_stance_border", "StanceBorder"), ("rob_stance_nosanc", "StanceNoSanc"),
                 ("stance_vs_openness_speech", "StanceSpeech"), ("rob_stance_speech_2plus", "StanceSpeechTwo")]:
        f.write(mac(m, rho_txt(k)))
    for k, m in [("stance_vs_openness_country", "StanceCountryCI"), ("talk_vs_measures_country", "TalkCountryCI")]:
        f.write(mac(m, f"{R[k]['ci_low']:.2f} to {R[k]['ci_high']:.2f}"))
    if "review" in R:
        rv = R["review"]
        f.write(mac("NReviewed", rv["reviewed"]) + mac("NChanged", rv["labels_changed"])
                + mac("PctChanged", rv["pct_changed"]) + mac("KappaAI", f"{rv['kappa_ai_vs_final']:.2f}"))
    f.write(mac("DivTop", ", ".join(R["top3_divergence"])) + mac("DivBottom", ", ".join(R["bottom3_divergence"])))
    f.write(mac("DivBorderCorr", f"{R['divergence_rank_corr_border']:.2f}"))
    f.write(mac("NBorderCY", R["border_valid_country_years"]))
    f.write(mac("PctOpenCoded", int(round(100 * R["share_open_of_coded"]))) + mac("NStanceAboveHalf", R["countries_stance_above_half"]))
    f.write(mac("DivTopNames", nm(R["top3_divergence"])) + mac("DivBottomNames", nm(R["bottom3_divergence"]))
            + mac("NegStanceNames", nm(R["countries_negative_stance"]) if R["countries_negative_stance"] else "none")
            + mac("FewSentNames", nm(R["countries_few_sentences"]) if R["countries_few_sentences"] else "none"))
    f.write(mac("NRestrUSA", R["restrictive_by_country"].get("USA", 0)))
    f.write(mac("NegStance", ", ".join(R["countries_negative_stance"])) + mac("FewSent", ", ".join(R["countries_few_sentences"])))

# LaTeX country table for the paper appendix
with open(os.path.join(RES, "country_table.tex"), "w") as f:
    f.write("% Generated by analysis.py\n\\begin{tabular}{@{}rlrrrrr@{}}\n\\toprule\n")
    f.write("Rank & Country & Coded & Stance & Openness & Border & Divergence \\\\\n\\midrule\n")
    for iso, r in ctry.iterrows():
        star = "$^\\dagger$" if r.few_sentences else ""
        f.write(f"{r['rank']} & {NAMES[iso]}{star} & {int(r.n_coded)} & {r.stance:.2f} & {r.openness:.2f} & "
                f"{r.openness_border:.2f} & {r.divergence:+.2f} \\\\\n")
    f.write("\\bottomrule\n\\end{tabular}\n")

# ============================================================ 9. PRINT SUMMARY
print(f"Label file: {LABEL_FILE}")
print("Labels:", R["labels"])
if "review" in R:
    print("Review:", R["review"])
print("\nRobustness table:")
print(pd.read_csv(os.path.join(RES, "robustness.csv")).to_string(index=False))
print("\nCountry table:")
print(ctry[["n_coded", "stance", "openness", "openness_border", "talk", "measures", "divergence", "rank", "few_sentences"]]
      .round(2).to_string())
print("\nThemes:", R["themes"])
print("Results written to", RES)
