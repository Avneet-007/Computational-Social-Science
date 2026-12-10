"""
Trade-content check for "Do Countries Practice What They Preach?"

Question: how much do UN General Debate speeches actually talk about trade?
This is a descriptive check on the speech side only. It does not use the GTA
behavior data, so it can be run before the protocol is frozen.

What it does:
  1. Splits each of the 176 panel speeches (16 countries, 2015-2025) into sentences.
  2. Flags a sentence as trade-related if it contains a trade term (TRADE_TERMS),
     unless the only match is a non-economic use such as "arms trade" (EXCLUDE).
  3. Writes:
       trade_content_by_speech.csv   one row per speech, with counts
       trade_sentences.csv           every trade sentence, with an empty 'label'
                                     column for hand-coding (Measure 2)
       trade_content_check.png       two-panel figure
     and prints a short summary.

Run:  python trade_content_check.py
Edit SPEECH_DIR and OUT_DIR below first.
"""
import glob
import os
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

# ---------------------------------------------------------------- paths
SPEECH_DIR = "ungdc/TXT"      # folder where UNGDC_1946-2025.tar.gz was extracted
OUT_DIR = "outputs"
os.makedirs(OUT_DIR, exist_ok=True)

# ---------------------------------------------------------------- settings
COUNTRIES = ["USA", "CHN", "IND", "JPN", "BRA", "CAN", "RUS", "GBR",
             "KOR", "MEX", "IDN", "TUR", "SAU", "ZAF", "AUS", "ARG"]
YEARS = (2015, 2025)

# Terms that mark a sentence as being about trade (matched on lowercase text).
TRADE_TERMS = [
    r"trade", r"trading", r"traders?", r"tariffs?", r"protectionism", r"protectionist",
    r"wto", r"world trade organi[sz]ation", r"free trade", r"market access",
    r"supply chains?", r"economic coercion", r"unilateral sanctions",
    r"export controls?", r"imports?", r"exports?",
]
TRADE_RE = re.compile(r"\b(" + "|".join(TRADE_TERMS) + r")\b")

# Non-economic uses of "trade" that should not count on their own.
EXCLUDE = [r"arms trade", r"slave trade", r"illicit trade", r"illegal trade",
           r"drug trade", r"wildlife trade", r"world trade center", r"trade unions?",
           r"trade-offs?", r"trade offs?"]
EXCLUDE_RE = re.compile(r"\b(" + "|".join(EXCLUDE) + r")\b")


def is_trade_sentence(sentence: str) -> bool:
    """True if the sentence has a trade term left after removing excluded phrases."""
    s = sentence.lower()
    s = EXCLUDE_RE.sub(" ", s)
    return bool(TRADE_RE.search(s))


def split_sentences(text: str):
    text = re.sub(r"\s+", " ", text)
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]


# ================================================================ 1. COUNT PER SPEECH
speech_rows, sentence_rows = [], []
for path in glob.glob(os.path.join(SPEECH_DIR, "*", "*.txt")):
    fname = os.path.basename(path)
    if fname.startswith("._"):                      # macOS metadata files
        continue
    m = re.match(r"([A-Z]+)_(\d+)_(\d{4})\.txt", fname)
    if not m:
        continue
    iso, year = m.group(1), int(m.group(3))
    if iso not in COUNTRIES or not (YEARS[0] <= year <= YEARS[1]):
        continue

    text = open(path, encoding="utf-8", errors="ignore").read()
    sentences = split_sentences(text)
    trade = [s for s in sentences if is_trade_sentence(s)]

    speech_rows.append({
        "iso": iso, "year": year,
        "words": len(text.split()),
        "sentences": len(sentences),
        "trade_sentences": len(trade),
        "trade_words": sum(len(s.split()) for s in trade),
        "mentions_free_trade": bool(re.search(r"\bfree trade\b", text.lower())),
        "mentions_protectionism": bool(re.search(r"\bprotectionis", text.lower())),
    })
    for i, s in enumerate(trade, 1):
        sentence_rows.append({"iso": iso, "year": year, "n": i, "sentence": s,
                              "label": ""})   # fill in: pro-open / protectionist / neutral / not-trade

speech = pd.DataFrame(speech_rows).sort_values(["iso", "year"]).reset_index(drop=True)
speech["trade_share_pct"] = (speech.trade_words / speech.words * 100).round(2)
sents = pd.DataFrame(sentence_rows).sort_values(["iso", "year", "n"])

speech.to_csv(os.path.join(OUT_DIR, "trade_content_by_speech.csv"), index=False)
sents.to_csv(os.path.join(OUT_DIR, "trade_sentences.csv"), index=False)

# ================================================================ 2. SUMMARY
n = len(speech)
ts = speech.trade_sentences
print(f"Speeches checked: {n}")
print(f"Trade sentences in total: {ts.sum()}")
print(f"Trade sentences per speech: median {ts.median():.0f}, mean {ts.mean():.1f}, max {ts.max()}")
print(f"Speeches with 0 trade sentences: {(ts == 0).sum()} ({(ts == 0).mean():.0%})")
print(f"Speeches with 2 or fewer:        {(ts <= 2).sum()} ({(ts <= 2).mean():.0%})")
print(f"Trade sentences as % of a speech's words: median {speech.trade_share_pct.median():.1f}%")
print(f"Speeches that say 'free trade' at all: {speech.mentions_free_trade.sum()} of {n}")
print(f"Speeches that mention protectionism:   {speech.mentions_protectionism.sum()} of {n}")
print("\nMedian trade sentences by country:")
print(speech.groupby("iso").trade_sentences.median().sort_values().to_dict())
print("\nTotal trade sentences by year:")
print(speech.groupby("year").trade_sentences.sum().to_dict())

# ================================================================ 3. FIGURE
fig, ax = plt.subplots(1, 2, figsize=(12, 4.5))

counts = ts.clip(upper=10).value_counts().sort_index()
labels = [str(i) if i < 10 else "10+" for i in counts.index]
ax[0].bar(labels, counts.values, color="#4C72B0")
ax[0].set_title("Trade sentences per speech (176 speeches)")
ax[0].set_xlabel("Number of trade-related sentences")
ax[0].set_ylabel("Number of speeches")

order = speech.groupby("iso").trade_sentences.mean().sort_values().index
means = speech.groupby("iso").trade_sentences.mean().reindex(order)
ax[1].barh(order, means.values, color="#55A868")
ax[1].set_title("Average trade sentences per speech, by country")
ax[1].set_xlabel("Mean trade sentences per speech (2015-2025)")

plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, "trade_content_check.png"), dpi=150)
print("\nFiles written to:", OUT_DIR)
