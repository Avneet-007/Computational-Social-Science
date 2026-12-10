"""
Behavior side of "Do Countries Practice What They Preach?"
Builds the country-year openness table from the Global Trade Alert export,
indexes the UNGDC speech files, runs sanity checks, and draws a progress figure.

Protocol rules used (from the project handoff):
  1. Restrictive = GTA Red + Amber; liberalising = Green (+ rows labelled "Liberalising")
  2. Date = announcement date
  3. Rows = National level, single-country only
  5. Openness = 1 - restrictive / (restrictive + liberalising); country-years with < 5 measures excluded
     Robustness: Red-only version

Edit the three paths below, then run:  python behavior_side.py
"""
import glob
import os
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from scipy.stats import skew

# ---------------------------------------------------------------- paths
GTA_CSV = "interventions.csv"            # Global Trade Alert export
SPEECH_DIR = "ungdc/TXT"                 # folder where UNGDC_1946-2025.tar.gz was extracted
OUT_DIR = "outputs"
os.makedirs(OUT_DIR, exist_ok=True)

# ---------------------------------------------------------------- settings
YEARS = (2015, 2025)
MIN_MEASURES = 5

# ISO code -> name exactly as it appears in GTA "Implementing Jurisdictions"
COUNTRIES = {
    "USA": "United States of America", "CHN": "China", "IND": "India",
    "JPN": "Japan", "BRA": "Brazil", "CAN": "Canada", "RUS": "Russia",
    "GBR": "United Kingdom", "KOR": "Republic of Korea", "MEX": "Mexico",
    "IDN": "Indonesia", "TUR": "Turkiye", "SAU": "Saudi Arabia",
    "ZAF": "South Africa", "AUS": "Australia", "ARG": "Argentina",
}
NAME_TO_ISO = {v: k for k, v in COUNTRIES.items()}

# ================================================================ 1. SPEECH INDEX
rows = []
for path in glob.glob(os.path.join(SPEECH_DIR, "*", "*.txt")):
    fname = os.path.basename(path)
    if fname.startswith("._"):           # hidden macOS metadata files, not speeches
        continue
    m = re.match(r"([A-Z]+)_(\d+)_(\d{4})\.txt", fname)
    if m:
        rows.append((m.group(1), int(m.group(2)), int(m.group(3)), path))
speech = pd.DataFrame(rows, columns=["iso", "session", "year", "path"])
print("Speech files found:", len(speech))

sp = speech[speech.iso.isin(COUNTRIES) & speech.year.between(*YEARS)].copy()
sp["words"] = sp.path.apply(
    lambda p: len(open(p, encoding="utf-8", errors="ignore").read().split())
)
print("Speeches per country (should all be 11):", sp.groupby("iso").year.nunique().to_dict())
print("Duplicate country-years:", sp.duplicated(["iso", "year"]).sum())
print("Shortest speeches:\n", sp.sort_values("words").head(5)[["iso", "year", "words"]])
sp.drop(columns="path").to_csv(os.path.join(OUT_DIR, "speech_index.csv"), index=False)

# ================================================================ 2. GTA BEHAVIOR TABLE
g = pd.read_csv(
    GTA_CSV,
    usecols=["Intervention ID", "GTA Evaluation", "Implementing Jurisdictions",
             "Implementation Level", "Date Announced"],
)
g["year"] = pd.to_datetime(g["Date Announced"], errors="coerce").dt.year
print("\nGTA rows:", len(g), "| unparsable dates:", g.year.isna().sum())

# Rule 3: National level, single country (no comma = not a multi-country cell)
nat = g[(g["Implementation Level"] == "National")
        & (~g["Implementing Jurisdictions"].str.contains(",", na=False))].copy()

missing = [n for n in COUNTRIES.values() if n not in set(nat["Implementing Jurisdictions"])]
print("Country names not found in GTA:", missing)

nat = nat[nat["Implementing Jurisdictions"].isin(NAME_TO_ISO)].copy()
nat["iso"] = nat["Implementing Jurisdictions"].map(NAME_TO_ISO)
nat = nat[nat.year.between(*YEARS)]

# Rule 1: restrictive = Red + Amber; liberalising = Green (+ "Liberalising")
nat["restr"] = nat["GTA Evaluation"].isin(["Red", "Amber"])
nat["lib"] = nat["GTA Evaluation"].isin(["Green", "Liberalising"])
nat["red"] = nat["GTA Evaluation"] == "Red"

cy = (nat.groupby(["iso", "year"])
         .agg(restr=("restr", "sum"), lib=("lib", "sum"), red=("red", "sum"))
         .reset_index())
cy["total"] = cy.restr + cy.lib
cy["openness"] = 1 - cy.restr / cy.total              # Rule 5
cy["openness_red_only"] = 1 - cy.red / (cy.red + cy.lib)   # robustness version

excluded = cy[cy.total < MIN_MEASURES]
print("\nCountry-years:", len(cy), "| below", MIN_MEASURES, "measures:", len(excluded))
cy = cy[cy.total >= MIN_MEASURES]
cy.round(3).to_csv(os.path.join(OUT_DIR, "behavior_countryyear.csv"), index=False)

# ================================================================ 3. SANITY CHECKS
print("\nOpenness summary:", cy.openness.describe().round(2).to_dict())
print("Skew of openness:", round(skew(cy.openness), 2))
print("Corr(main, Red-only):", round(cy.openness.corr(cy.openness_red_only), 2))

totals = cy.pivot(index="year", columns="iso", values="total")
pre = totals.loc[2015:2019].mean()
print("\nMean measures 2020-25 / 2015-19, by country:")
print((totals.loc[2020:2025].mean() / pre).round(1).sort_values(ascending=False).to_dict())

excess_2020 = (totals.loc[2020] - pre).clip(lower=0)
print("Share of the 2020 increase by country (top 4):",
      (excess_2020 / excess_2020.sum()).round(2).sort_values(ascending=False).head(4).to_dict())

print("\nChina by year:")
print(cy[cy.iso == "CHN"][["year", "restr", "lib", "total"]].to_string(index=False))

# ================================================================ 4. FIGURE
fig, ax = plt.subplots(1, 2, figsize=(12, 4.5))

for iso in ["USA", "CHN", "AUS", "IND", "GBR"]:      # chosen to show the 2020 jump and China drop
    ax[0].plot(totals.index, totals[iso].values, marker="o", label=iso)
ax[0].set_title("GTA national measures per year (restrictive + liberalising)")
ax[0].set_xlabel("Year (announcement date)")
ax[0].legend()

heat = cy.pivot(index="iso", columns="year", values="openness")
heat = heat.reindex(cy.groupby("iso").openness.mean().sort_values().index)
im = ax[1].imshow(heat.values, aspect="auto", cmap="viridis", vmin=0, vmax=1)
ax[1].set_yticks(range(len(heat)))
ax[1].set_yticklabels(heat.index)
ax[1].set_xticks(range(len(heat.columns)))
ax[1].set_xticklabels(heat.columns, rotation=45)
ax[1].set_title("Openness score (1 - restrictive share)")
plt.colorbar(im, ax=ax[1])

plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, "behavior_side_progress.png"), dpi=150)
print("\nDone. Files written to:", OUT_DIR)
