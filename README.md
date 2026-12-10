# TikTok's Recommendation Algorithm and User Feedback

Undergraduate research project at Northeastern Illinois University
Researcher: Arezu Sultani · Faculty advisor: Prof. Tchaba Akkady
Status: Part A and Part B completed (Fall 2026). Part C planned for Spring 2027. Not published or peer-reviewed.

## Overview

TikTok decides what shows up on the For You page, but users only control a few signals: liking, following, tapping "Not Interested," and how long they watch. This project asks how much each of those signals actually changes what TikTok recommends next.

I studied the question in three ways:

| Part | What I did | Data |
|---|---|---|
| A. Controlled experiment | Ran my own experiment with 4 new TikTok accounts | 24 baseline-vs-after comparisons, 960 videos logged by hand |
| B, Study 1. Engagement vs. views | Tested how likes and comments relate to views | 1,000 trending TikTok videos (public Kaggle dataset) |
| B, Study 2. Algorithmic audit re-analysis | Compared test accounts with control accounts in another team's audit | 15,401 recommended videos from 16 accounts (public KInIT dataset) |

## Research questions

1. **Part A:** Do Like, Follow, and Not Interested change how many recommended videos match a chosen topic (fitness, food, cars)?
2. **Study 1:** How strongly are likes and comments related to views, and do views differ across low, medium, and high engagement groups?
3. **Study 2:** Using another team's data, how do recommendations for accounts that like, follow, or watch videos 2x or 4x longer compare with accounts that only scroll? Do the results agree with Part A?

## Methods

### Part A: controlled experiment

- Created 4 new TikTok accounts, one per condition: **Like**, **Follow**, **Not Interested**, and **Control** (scroll only).
- Topics: fitness, food, and cars.
- For each account and topic, I watched 20 videos as a baseline (about 5 seconds each), applied the interaction, then logged the next 20 videos.
- For every video I recorded whether it matched the target topic. I ran the whole thing twice (Trial 1 and Trial 2).
- Analysis: two-proportion z-test (statsmodels) on baseline vs. after match rates, p < 0.05. I flagged a **floor effect** when the baseline was already 0 matches, since a decrease can't be measured from zero.

### Part B, Study 1: engagement vs. views

- Data: *TikTok Trending Videos (December 2020)* by Erik van de Ven on Kaggle, 1,000 videos.
- Cleaned the data in Pandas (numeric types, missing values, negatives, duplicate IDs).
- Calculated like, comment, and share rates per view.
- **Pearson correlation** for likes vs. views and comments vs. views.
- Split videos into three equal engagement-rate groups (low, medium, high) and compared views with **one-way ANOVA**, checked with Levene and Shapiro–Wilk tests. I also ran the **Kruskal–Wallis test**, which doesn't assume normally distributed data.
- Sensitivity check: reran the comments correlation without the single most-viewed video.

### Part B, Study 2: re-analysis of a public audit

- Data: [kinit-sk/tiktok-algorithmic-audit-reproducibility](https://github.com/kinit-sk/tiktok-algorithmic-audit-reproducibility). Each experiment pairs a test account with a control account that only scrolls.
- Experiments used: 18 and 22 (Like), 28 and 29 (Follow), 39 and 40 (Watch 2x), 41 and 42 (Watch 4x).
- Parsed the raw JSON responses, removed duplicate videos within each day, and kept video ID, creator ID, description, and hashtags.
- A video counted as a **match** if it had at least one hashtag from the researchers' topic list. For the Follow experiments, a match meant a video from a creator the account had followed, not counting the video where Follow was clicked.
- Pooled each pair and compared test vs. control with a **two-sided two-proportion z-test**.

## Results

### Part A

- **Follow** gave the strongest and most consistent effect: significant increases in 5 of 6 comparisons. Example: Cars, Trial 2 went from 0% to 45% matching videos (p = 0.0007).
- **Like** generally increased matching videos, but only 1 of 6 increases was significant. Example: Fitness, Trial 1 went from 20% to 45% (p = 0.09).
- **Not Interested** lowered Food and Car matches, but none of the changes were significant. In Fitness, a floor effect (0 of 20 at baseline) made a decrease impossible to measure.
- **Control** accounts showed little or no change.

Full table: [`part-a-controlled-experiment/results/Part_A_Results.xlsx`](part-a-controlled-experiment/results/Part_A_Results.xlsx)

### Study 1

| Test | Result |
|---|---|
| Pearson, likes vs. views | r = 0.98 |
| Pearson, comments vs. views | r = 0.91 (0.67 without the most-viewed video) |
| Kruskal–Wallis, views across engagement groups | H = 1.41, p = 0.49 (no significant difference) |

Videos with more likes and comments had more views, but a higher engagement *rate* did not mean significantly more views. These results show association, not causation.

![Likes vs views](part-b-study1-engagement/figures/study1_likes_views.png)

### Study 2

| Action | Test accounts | Control accounts | Difference | p-value |
|---|---|---|---|---|
| Like | 35.3% | 24.6% | +10.7 pts | < 0.001 |
| Follow | 3.8% | 2.2% | +1.7 pts | 0.003 |
| Watch 2x longer | 23.5% | 12.2% | +11.3 pts | < 0.001 |
| Watch 4x longer | 18.9% | 17.4% | +1.5 pts | 0.21 |

![Study 2 results](part-b-study2-algorithmic-audit/figures/study2_graph.png)

**Compared with Part A:** In my own experiment, following made the biggest difference. In the KInIT data, following still had a significant effect but a small one, and watching twice as long and liking mattered more. One possible reason is that I used the TikTok mobile app, while the KInIT researchers used the TikTok website.

## Limitations

- Part A is small: 20 videos per phase, 2 trials, 3 topics. Most single comparisons have low statistical power.
- Part A matching was judged by hand by one person, and each video was watched for about 5 seconds.
- The Not Interested results are limited by floor effects.
- Study 1 only covers trending videos from December 2020, so it doesn't represent all of TikTok.
- In Study 2, a hashtag match is an approximation. A video can fit a topic without the hashtag, or have the hashtag without fitting.
- TikTok changes its algorithm over time, and app vs. web behavior may differ.

## Planned work (Part C, Spring 2027)

A new controlled experiment with my own original dataset, looking at how long recommendation changes last after targeted feedback stops. This part has not started, so there are no results yet.

## Repository structure

```
docs/                               Research proposal (Fall 2026)
part-a-controlled-experiment/
  data/TikTok.xlsx                  My hand-logged data (Sheet1 = Trial 1, Sheet2 = Trial 2)
  part_a_analysis.py                Two-proportion z-tests
  results/                          Results table
  report/                           Method log and written findings
part-b-study1-engagement/
  clean_study1.py                   Cleaning, engagement rates, Pearson, ANOVA, Kruskal–Wallis, graphs
  study1_statistics.py              Descriptive statistics
  results/  figures/  report/
part-b-study2-algorithmic-audit/
  study2_analysis.py                JSON parsing, match counts, z-tests, graph
  results/  figures/  report/
tests/                              Checks that rerun the analysis and compare it with saved results
```

## How to run it

Python 3.10 or newer.

```bash
git clone https://github.com/arezosultani-creator/tiktok-recommendation-research.git
cd tiktok-recommendation-research
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

**Part A** (data included):

```bash
python part-a-controlled-experiment/part_a_analysis.py
```

**Study 1:** download `trending.json` from the [Kaggle dataset](https://www.kaggle.com/datasets/erikvdven/tiktok-trending-december-2020) into `part-b-study1-engagement/data/`, then:

```bash
python part-b-study1-engagement/clean_study1.py
python part-b-study1-engagement/study1_statistics.py
```

**Study 2:** download the [KInIT dataset](https://github.com/kinit-sk/tiktok-algorithmic-audit-reproducibility) and put experiment folders 18, 22, 28, 29, 39, 40, 41 and 42 into `part-b-study2-algorithmic-audit/dataset/`, then:

```bash
python part-b-study2-algorithmic-audit/study2_analysis.py
```

The raw Kaggle and KInIT data aren't copied into this repo because they belong to their authors (the KInIT data is about 630 MB). The cleaned outputs and results are included.

## Testing and validation

```bash
pip install pytest
pytest
```

The tests rerun Part A and check that the output matches the saved results table. If you've downloaded the Study 1 data, they also check the Study 1 correlations and Kruskal–Wallis result. Before publishing, I reran all three analyses: Part A and Study 1 matched the saved results exactly, and Study 2 matched except for rounding in the last digit of two p-values.

## My contributions

This is my individual research project, supervised by Prof. Akkady. I designed the Part A experiment, set up the four accounts, collected and logged all of the Part A data, wrote all of the analysis code, ran the statistical tests, and wrote the reports. Study 1 and Study 2 use public datasets created by other researchers. My work there was the research questions, cleaning, analysis, and interpretation.

## References

- van de Ven, E. (2020). *TikTok Trending Videos (December 2020)* [Data set]. Kaggle. https://www.kaggle.com/datasets/erikvdven/tiktok-trending-december-2020
- KInIT. *TikTok algorithmic audit reproducibility* [Data and code]. GitHub. https://github.com/kinit-sk/tiktok-algorithmic-audit-reproducibility

Thanks to Prof. Tchaba Akkady for advising this project.
