"""
Talk volume and transcription check (protocol Part B, sections 5.1 and 5.5).

Speech side only. It does NOT use any behavior (GTA) data, so it is allowed
before labeling is finished. The comparison with behavior waits until all
labeling and the reliability check are done (protocol 5.4, step 5).

Input:  trade_content_by_speech.csv  (made by trade_content_check.py)
Output: talk_volume_by_speech.csv
        printed summary of the 2024-2025 transcription check

Run:  python talk_volume.py
"""
import os

import pandas as pd

IN_FILE = "outputs/trade_content_by_speech.csv"
OUT_FILE = "outputs/talk_volume_by_speech.csv"

d = pd.read_csv(IN_FILE)

# 5.1 Talk volume = trade sentences per 1,000 words of the speech
d["talk_per_1000"] = (d.trade_sentences / d.words * 1000).round(3)
d[["iso", "year", "words", "trade_sentences", "talk_per_1000"]].to_csv(OUT_FILE, index=False)

print(f"Speeches: {len(d)}")
print(f"Talk volume (trade sentences per 1,000 words): "
      f"median {d.talk_per_1000.median():.2f}, mean {d.talk_per_1000.mean():.2f}, "
      f"max {d.talk_per_1000.max():.2f}")

# 5.5 Transcription check: are 2024-2025 speeches (machine-translated or
# transcribed) different from 2015-2023 (official translations)?
d["period"] = d.year.apply(lambda y: "2024-2025" if y >= 2024 else "2015-2023")
summary = d.groupby("period").agg(
    speeches=("talk_per_1000", "size"),
    median_words=("words", "median"),
    median_talk_per_1000=("talk_per_1000", "median"),
    mean_talk_per_1000=("talk_per_1000", "mean"),
    share_with_no_trade=("trade_sentences", lambda s: (s == 0).mean()),
).round(2)
print("\nTranscription check (descriptive only):")
print(summary.to_string())

print("\nMedian talk volume by year:")
print(d.groupby("year").talk_per_1000.median().round(2).to_dict())
print(f"\nSaved: {OUT_FILE}")
