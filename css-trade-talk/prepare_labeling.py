"""
Builds the hand-labeling workbook for the trade sentences (protocol Part B).

It finds the same trade sentences as trade_content_check.py (same splitting and
matching rules, copied exactly), adds the sentence before and after each one as
context, shuffles them with a fixed seed, and hides country and year so the
labeling is not influenced by what you know about each country.

Outputs (in OUT_DIR):
  trade_labeling.xlsx       the workbook you fill in
  trade_sentence_key.csv    maps each sentence id to country and year (do not open while labeling)

Run:  python prepare_labeling.py
Edit SPEECH_DIR and OUT_DIR below first.
"""
import glob
import os
import random
import re
import sys

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

SPEECH_DIR = "ungdc/TXT"
OUT_DIR = "outputs"
os.makedirs(OUT_DIR, exist_ok=True)
SEED = 20261130
N_PRACTICE = 30

# Safety: never overwrite a labeling file that may already contain your labels.
OUT_XLSX = os.path.join(OUT_DIR, "trade_labeling.xlsx")
if os.path.exists(OUT_XLSX) and "--overwrite" not in sys.argv:
    sys.exit(f"{OUT_XLSX} already exists and may contain your labels. Nothing was changed.\n"
             f"To rebuild it anyway, run: python prepare_labeling.py --overwrite")

COUNTRIES = ["USA", "CHN", "IND", "JPN", "BRA", "CAN", "RUS", "GBR",
             "KOR", "MEX", "IDN", "TUR", "SAU", "ZAF", "AUS", "ARG"]
YEARS = (2015, 2025)

# --- copied exactly from trade_content_check.py (protocol section 4b) ---
TRADE_TERMS = [
    r"trade", r"trading", r"traders?", r"tariffs?", r"protectionism", r"protectionist",
    r"wto", r"world trade organi[sz]ation", r"free trade", r"market access",
    r"supply chains?", r"economic coercion", r"unilateral sanctions",
    r"export controls?", r"imports?", r"exports?",
]
TRADE_RE = re.compile(r"\b(" + "|".join(TRADE_TERMS) + r")\b")
EXCLUDE = [r"arms trade", r"slave trade", r"illicit trade", r"illegal trade",
           r"drug trade", r"wildlife trade", r"world trade center", r"trade unions?",
           r"trade-offs?", r"trade offs?"]
EXCLUDE_RE = re.compile(r"\b(" + "|".join(EXCLUDE) + r")\b")


def is_trade_sentence(sentence):
    s = EXCLUDE_RE.sub(" ", sentence.lower())
    return bool(TRADE_RE.search(s))


def split_sentences(text):
    text = re.sub(r"\s+", " ", text)
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
# -------------------------------------------------------------------------

rows = []
for path in sorted(glob.glob(os.path.join(SPEECH_DIR, "*", "*.txt"))):
    fname = os.path.basename(path)
    if fname.startswith("._"):
        continue
    m = re.match(r"([A-Z]+)_(\d+)_(\d{4})\.txt", fname)
    if not m:
        continue
    iso, year = m.group(1), int(m.group(3))
    if iso not in COUNTRIES or not (YEARS[0] <= year <= YEARS[1]):
        continue
    sents = split_sentences(open(path, encoding="utf-8", errors="ignore").read())
    k = 0
    for i, s in enumerate(sents):
        if is_trade_sentence(s):
            k += 1
            rows.append({"iso": iso, "year": year, "n_in_speech": k,
                         "before": sents[i - 1] if i > 0 else "",
                         "sentence": s,
                         "after": sents[i + 1] if i + 1 < len(sents) else ""})

df = pd.DataFrame(rows).sort_values(["iso", "year", "n_in_speech"]).reset_index(drop=True)
assert len(df) == 369, f"Expected 369 trade sentences (protocol 4b), found {len(df)}"

order = list(range(len(df)))
random.Random(SEED).shuffle(order)
df = df.iloc[order].reset_index(drop=True)
df.insert(0, "id", [f"S{i:03d}" for i in range(1, len(df) + 1)])
df["set"] = ["practice" if i < N_PRACTICE else "main" for i in range(len(df))]

df[["id", "iso", "year", "n_in_speech", "set"]].to_csv(
    os.path.join(OUT_DIR, "trade_sentence_key.csv"), index=False)

# ---------------------------------------------------------------- workbook
FONT = "Arial"
wb = Workbook()

# Sheet 1: Read me
rd = wb.active
rd.title = "Read me"
fill_in = PatternFill("solid", fgColor="FFFF00")
lines = [
    ("Trade sentence labeling", True),
    ("", False),
    ("What to do", True),
    ("1. Go to the 'Label' sheet. Fill in only the yellow columns: label, theme and (optional) note.", False),
    ("2. Start with the 30 rows marked 'practice'. Stop after them and review the codebook before going on.", False),
    ("3. Read 'before' and 'after' only to understand the sentence. Label the middle sentence.", False),
    ("4. Pick label and theme from the dropdowns. Use 'note' for anything uncertain.", False),
    ("5. Do not open trade_sentence_key.csv until all labeling is finished.", False),
    ("", False),
    ("Example (not part of the data)", True),
    ("sentence: 'We must reject protectionism and keep markets open to all.'", False),
    ("label: open    theme: protectionism    note: (blank)", False),
    ("", False),
    ("Progress", True),
]
for r, (text, bold) in enumerate(lines, 1):
    c = rd.cell(row=r, column=1, value=text)
    c.font = Font(name=FONT, bold=bold, size=13 if r == 1 else 11)
r0 = len(lines) + 1
rd.cell(row=r0, column=1, value="Labeled so far").font = Font(name=FONT)
rd.cell(row=r0, column=2, value=f"=COUNTA(Label!F2:F{len(df) + 1})").font = Font(name=FONT)
rd.cell(row=r0 + 1, column=1, value="Total sentences").font = Font(name=FONT)
rd.cell(row=r0 + 1, column=2, value=f"=COUNTA(Label!A2:A{len(df) + 1})").font = Font(name=FONT)
rd.cell(row=r0 + 2, column=1, value="Practice rows labeled").font = Font(name=FONT)
rd.cell(row=r0 + 2, column=2,
        value=f'=COUNTIFS(Label!B2:B{len(df) + 1},"practice",Label!F2:F{len(df) + 1},"<>")').font = Font(name=FONT)
rd.column_dimensions["A"].width = 100
rd.column_dimensions["B"].width = 12

# Sheet 2: Label
lb = wb.create_sheet("Label")
headers = ["id", "set", "before", "sentence", "after", "label", "theme", "note"]
widths = [7, 9, 40, 60, 40, 13, 18, 30]
for j, (h, w) in enumerate(zip(headers, widths), 1):
    c = lb.cell(row=1, column=j, value=h)
    c.font = Font(name=FONT, bold=True)
    lb.column_dimensions[c.column_letter].width = w
for i, row in df.iterrows():
    r = i + 2
    for j, key in enumerate(["id", "set", "before", "sentence", "after"], 1):
        c = lb.cell(row=r, column=j, value=row[key])
        c.font = Font(name=FONT, bold=(key == "sentence"), color=None if key == "sentence" else "555555")
        c.alignment = Alignment(wrap_text=True, vertical="top")
    for j in (6, 7, 8):
        c = lb.cell(row=r, column=j)
        c.fill = fill_in
        c.font = Font(name=FONT)
        c.alignment = Alignment(wrap_text=True, vertical="top")
last = len(df) + 1
dv_label = DataValidation(type="list", formula1='"open,restrictive,neutral,not-trade"', allow_blank=True)
dv_theme = DataValidation(type="list",
                          formula1='"wto_rules,protectionism,sanctions_coercion,supply_chains,development,agreements,other"',
                          allow_blank=True)
lb.add_data_validation(dv_label)
lb.add_data_validation(dv_theme)
dv_label.add(f"F2:F{last}")
dv_theme.add(f"G2:G{last}")
lb.freeze_panes = "D2"

# Sheet 3: Codebook
cb = wb.create_sheet("Codebook")
codebook = [
    ("LABEL (the stance of the speaker's own government in this sentence)", ""),
    ("open", "Supports open, free or rules-based trade, market access or lower barriers; or criticizes protectionism, tariffs, trade wars or unilateral trade restrictions (including calls to lift sanctions or blockades)."),
    ("restrictive", "Supports or defends tariffs, trade restrictions, self-reliance, import substitution, export controls or sanctions; or argues the trading system is unfair in order to justify protecting its own economy."),
    ("neutral", "Mentions trade without taking a side (facts, descriptions, lists of topics), or the position is unclear even with the context."),
    ("not-trade", "The keyword matched, but the sentence is not about trade policy (e.g. 'export base' used only to describe an economy)."),
    ("", ""),
    ("RULES", ""),
    ("1", "Label the government's own position, not positions it reports or criticizes. 'Others' protectionism harms us' = open."),
    ("2", "Use 'before' and 'after' only for understanding. Label the middle sentence."),
    ("3", "If a sentence is both open and restrictive, pick the dominant one. If they are equal, use neutral and write 'mixed' in note."),
    ("4", "WTO reform: open if the aim is to strengthen or restore the trading system; restrictive if the aim is to escape rules to protect its own economy; neutral if unclear."),
    ("5", "Sanctions: calling to lift them = open; defending or imposing them = restrictive. Always give these theme 'sanctions_coercion' (they are analysed with and without this theme)."),
    ("6", "When unsure between two labels, pick the more cautious one (neutral) and write why in note."),
    ("", ""),
    ("THEME (pick the main one)", ""),
    ("wto_rules", "WTO, the multilateral trading system, trade rules or their reform"),
    ("protectionism", "Protectionism, unilateralism, tariffs or trade wars in general"),
    ("sanctions_coercion", "Sanctions, economic coercion, export controls, blockades"),
    ("supply_chains", "Supply chains, resilience, food, energy or medical trade flows"),
    ("development", "Trade for development, market access for developing countries, fair terms of trade"),
    ("agreements", "Trade agreements, partnerships, regional integration, the country's own trade ties"),
    ("other", "None of the above"),
]
for r, (a, b) in enumerate(codebook, 1):
    ca = cb.cell(row=r, column=1, value=a)
    cbb = cb.cell(row=r, column=2, value=b)
    is_head = a.isupper() or a.startswith(("LABEL", "RULES", "THEME"))
    ca.font = Font(name=FONT, bold=True)
    cbb.font = Font(name=FONT)
    cbb.alignment = Alignment(wrap_text=True, vertical="top")
    ca.alignment = Alignment(vertical="top")
cb.column_dimensions["A"].width = 22
cb.column_dimensions["B"].width = 110

wb.save(OUT_XLSX)
print(f"Wrote {len(df)} sentences ({N_PRACTICE} practice) to {OUT_DIR}/trade_labeling.xlsx")
