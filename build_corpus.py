"""Build and analyse a text corpus of GSMArena user comments (iPhone 17 Pro Max).
Input : review 1.txt ... review 5.txt  (Ctrl+A copies of opinion pages 1-5)
Output: output/ folder (CSV files, counts, charts, validation sheet)"""
import re, glob, json
import pandas as pd
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

DATE = r"\d{1,2} (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) \d{4}"
steps = {}

# 1) Read raw pages
pages = sorted(glob.glob("review *.txt"), key=lambda f: int(re.findall(r"\d+", f)[0]))
raw = {p: open(p, encoding="utf-8", errors="ignore").read() for p in pages}
steps["1_raw_lines"] = sum(len(t.splitlines()) for t in raw.values())

# 2) Extract individual user posts (comment area ends with 'Reply')
rows = []
for p, text in raw.items():
    start = text.find("Newest first"); start = start if start >= 0 else 0
    body = text[start:]
    for block in body.split("\nReply")[:-1]:
        lines = [l.strip() for l in block.strip().splitlines() if l.strip()]
        # header = first line ending with a date (username + id + date)
        h = next((i for i, l in enumerate(lines) if re.search(DATE + r"$", l)), None)
        if h is None:
            continue
        header = lines[h]
        rest = lines[h + 1:]
        quoted = ""
        # quoted reply: 'Name, 08 Sep 2026' followed by one quoted line
        if rest and re.fullmatch(r".{1,40}, " + DATE, rest[0]):
            quoted = rest[1] if len(rest) > 1 else ""
            rest = rest[2:]
        rest = [l for l in rest if l != "ADVERTISEMENT" and len(l) > 1]
        rows.append({"page": int(re.findall(r"\d+", p)[0]),
                     "date": re.search(DATE + r"$", header).group(0),
                     "quoted_text": quoted,
                     "text": " ".join(rest)})
df = pd.DataFrame(rows)
steps["2_posts_extracted"] = len(df)
df.to_csv("output/01_extracted_posts.csv", index=False)

# 3) Clean text
def clean(t):
    t = re.sub(r"https?://\S+", " ", t)          # links
    t = re.sub(r"#\w+", " ", t)                  # hashtags
    t = re.sub(r"\.\.\. ?more$", " ", t)         # cut-off markers
    return re.sub(r"\s+", " ", t).strip()
df["text"] = df["text"].apply(clean)

# 4) Remove empty / very short posts
df = df[df["text"].str.len() >= 15]
steps["3_after_removing_short"] = len(df)

# 5) Remove duplicates
df = df.drop_duplicates("text")
steps["4_after_removing_duplicates"] = len(df)

# 6) Remove pure questions (every sentence is a question)
def pure_question(t):
    sents = [s for s in re.split(r"(?<=[.!?])\s+", t) if s.strip()]
    return all(s.strip().endswith("?") for s in sents)
df["is_question"] = df["text"].apply(pure_question)
df = df[~df["is_question"]]
steps["5_after_removing_questions"] = len(df)

# 7) Keep only posts about the phone (device or a product aspect)
ASPECTS = {
    "battery":  r"batter|drain|charg|mah|sot|screen.on",
    "camera":   r"camera|photo|video|lens|zoom|selfie",
    "design":   r"design|colou?r|orange|blue|frame|body|aluminium|aluminum|look|ugly|beautiful|weight|heavy",
    "price":    r"price|expensive|cost|worth|money|cheap|afford|€|\$|£",
    "performance": r"lag|slow|fast|smooth|performance|chip|a19|bug|glitch|ios|update|software",
    "heating":  r"heat|hot\b(?! ?ca)|overheat|warm|temperature",
    "display":  r"display|screen|brightness|refresh|hz\b",
}
DEVICE = r"iphone|apple|17 ?pro|pro max|17pm|\bphone\b|\bdevice\b"
low = df["text"].str.lower()
for a, pat in ASPECTS.items():
    df[a] = low.str.contains(pat, regex=True)
df["relevant"] = low.str.contains(DEVICE, regex=True) | df[list(ASPECTS)].any(axis=1)
df = df[df["relevant"]].reset_index(drop=True)
steps["6_final_corpus"] = len(df)

# 8) Sentiment (VADER, standard thresholds)
an = SentimentIntensityAnalyzer()
df["compound"] = df["text"].apply(lambda t: an.polarity_scores(t)["compound"])
df["sentiment"] = pd.cut(df["compound"], [-1.01, -0.05, 0.05, 1.01],
                         labels=["negative", "neutral", "positive"], right=False)
df.insert(0, "id", range(1, len(df) + 1))
df.to_csv("output/02_final_corpus.csv", index=False)
with open("output/02_final_corpus.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(df["text"]))

sent = df["sentiment"].value_counts().reindex(["positive", "neutral", "negative"])
aspect = pd.DataFrame({
    "mentions": [int(df[a].sum()) for a in ASPECTS],
    "negative": [int((df[a] & (df.sentiment == "negative")).sum()) for a in ASPECTS],
    "positive": [int((df[a] & (df.sentiment == "positive")).sum()) for a in ASPECTS],
}, index=list(ASPECTS)).sort_values("mentions", ascending=False)
aspect.to_csv("output/03_aspect_counts.csv")

# 9) Real example quotes per aspect (most negative + most positive)
ex = []
for a in ASPECTS:
    sub = df[df[a]].sort_values("compound")
    if len(sub):
        ex.append({"aspect": a, "type": "most negative", "id": sub.iloc[0].id, "compound": sub.iloc[0].compound, "text": sub.iloc[0].text})
        ex.append({"aspect": a, "type": "most positive", "id": sub.iloc[-1].id, "compound": sub.iloc[-1].compound, "text": sub.iloc[-1].text})
pd.DataFrame(ex).to_csv("output/04_example_quotes.csv", index=False)

# 10) Validation sheet: 30 random posts for manual labelling
val = df.sample(min(30, len(df)), random_state=42)[["id", "text", "sentiment"]].rename(columns={"sentiment": "vader_label"})
val["my_label"] = ""
val.to_csv("output/05_validation_sheet.csv", index=False)

# 11) Charts
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.figure(figsize=(6, 4)); plt.bar(sent.index, sent.values, color=["#4caf50", "#9e9e9e", "#e53935"])
plt.title(f"Sentiment of iPhone 17 Pro Max comments (n={len(df)})"); plt.ylabel("Comments")
for i, v in enumerate(sent.values): plt.text(i, v, str(v), ha="center", va="bottom")
plt.tight_layout(); plt.savefig("output/chart_sentiment.png", dpi=200)
plt.figure(figsize=(7, 4)); aspect[["positive", "negative"]].plot(kind="bar", color=["#4caf50", "#e53935"], ax=plt.gca())
plt.title("Aspect mentions by sentiment"); plt.ylabel("Comments"); plt.xticks(rotation=0)
plt.tight_layout(); plt.savefig("output/chart_aspects.png", dpi=200)
plt.figure(figsize=(7, 3.5)); s = pd.Series(steps); plt.barh([k[2:].replace("_", " ") for k in s.index[1:]], s.values[1:], color="#1e88e5")
plt.gca().invert_yaxis(); plt.title("Corpus construction: posts kept at each step")
for i, v in enumerate(s.values[1:]): plt.text(v, i, f" {v}", va="center")
plt.tight_layout(); plt.savefig("output/chart_pipeline.png", dpi=200)

json.dump(steps, open("output/00_pipeline_counts.json", "w"), indent=2)
print("PIPELINE", json.dumps(steps, indent=1))
print("SENTIMENT\n", sent.to_string(), "\n", (sent / sent.sum() * 100).round(1).to_string())
print("ASPECTS\n", aspect.to_string())
print("DATES", df.date.iloc[-1], "->", df.date.iloc[0])
