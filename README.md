# Sentiment and Topic Analysis of iPhone 17 Pro Max User Comments

What do users really say about the iPhone 17 Pro Max? This project collects user comments from GSMArena, cleans them and analyses their sentiment and topics with Python.

## Main findings

- Opinions are split: half of the comments are positive, about one in three is negative.
- Design is the most discussed topic, with as many positive as negative comments.
- Battery drain after iOS updates is a recurring complaint.
- The camera gets more praise than criticism.

## Method

1. Extract the comments from the saved web pages
2. Clean and filter them
3. Classify sentiment with VADER
4. Group the comments by topic with keywords

## Results in numbers

Based on 74 relevant comments, posted between February and November 2026:

| Sentiment | Comments | Share |
|---|---|---|
| Positive | 37 | 50% |
| Neutral | 13 | 18% |
| Negative | 24 | 32% |

![Positive and negative comments by topic](topic_sentiment.png)

| Topic | Comments | Positive | Negative |
|---|---|---|---|
| Design | 20 | 9 | 9 |
| Performance | 15 | 7 | 6 |
| Battery | 14 | 6 | 7 |
| Camera | 12 | 7 | 4 |
| Price | 12 | 6 | 4 |
| Display | 6 | 1 | 3 |
| Heating | 5 | 3 | 1 |

A comment can cover more than one topic, and neutral comments are only included in the total.

## How the data was cleaned

| Step | Comments left |
|---|---|
| Collected from 5 GSMArena opinion pages | 100 |
| Very short comments removed | 97 |
| Duplicates removed | 96 |
| Off-topic comments removed | 74 |

Usernames, dates, links, ads and quoted replies were removed too.

## Limitations

- 74 comments is a small sample, so the results show tendencies, not proof.
- VADER can misread sarcasm and slang. For example, it rated "piece of junk" as positive.

## Files

The results above come from the second version of the analysis. The scripts and data in this repository are from the first version, which used a single page and less cleaning, so running them gives different numbers.

- `clean.py`, `clean2.py`: extract and clean the comments
- `sentiment.py`: sentiment analysis with VADER
- `insights.py`: keyword counts by topic
- `raw.txt`, `comments.txt`, `keyword_counts.png`: data and chart of the first version
- `topic_sentiment.png`: chart of the current results

## Tools

Python, VADER, Matplotlib
