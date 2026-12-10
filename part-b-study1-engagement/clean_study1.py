
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from scipy.stats import pearsonr, f_oneway, kruskal, shapiro, levene


folder = Path(__file__).resolve().parent
data_file = folder / "data" / "trending.json"
results = folder / "results"
figures = folder / "figures"
results.mkdir(exist_ok=True)
figures.mkdir(exist_ok=True)

if not data_file.exists():
    raise SystemExit(
        "Missing data/trending.json. Download it from Kaggle first "
        "(see the README in this folder)."
    )

with open(data_file, "r", encoding="utf-8") as file:
    data = json.load(file)

videos = data["collector"]
records = []

for video in videos:
    records.append({
        "video_id": str(video.get("id", "")),
        "views": video.get("playCount"),
        "likes": video.get("diggCount"),
        "comments": video.get("commentCount"),
        "shares": video.get("shareCount")
    })

df = pd.DataFrame(records)

print(" BEFORE CLEANING ")
print("Total records:", len(df))
print("Missing values:")
print(df.isna().sum())

columns = ["views", "likes", "comments", "shares"]

for column in columns:
    df[column] = pd.to_numeric(df[column], errors="coerce")

df = df.dropna(subset=columns)
df = df[(df[columns] >= 0).all(axis=1)]
df = df.drop_duplicates(subset="video_id")
df.to_csv(results / "study1_clean.csv", index=False)

print("\n AFTER CLEANING ")
print("Clean records:", len(df))
print("Records removed:", len(records) - len(df))
print("\nFirst 5 rows:")
print(df.head())

print("\nFinished! Created study1_clean.csv")


# CALCULATE ENGAGEMENT RATES

df = pd.read_csv(results / "study1_clean.csv")
df = df[df["views"] > 0].copy()
df["like_rate"] = df["likes"] / df["views"] * 100
df["comment_rate"] = df["comments"] / df["views"] * 100
df["share_rate"] = df["shares"] / df["views"] * 100
df["engagement_rate"] = (
    df["like_rate"] +
    df["comment_rate"] +
    df["share_rate"]
)

print("\n STEP 3: ENGAGEMENT RATES")
print("Total videos:", len(df))
rate_columns = [
    "like_rate", "comment_rate",
    "share_rate", "engagement_rate"
]

print("\nAverage engagement rates (%):")
print(df[rate_columns].mean().round(2))
df.to_csv(results / "study1_engagement.csv", index=False)


# PEARSON CORRELATION
print("\n PEARSON CORRELATION ")
r_likes, p_likes = pearsonr(df["likes"], df["views"])
r_comments, p_comments = pearsonr(
    df["comments"], df["views"]
)

print("\nLikes vs. Views")
print("Pearson r:", round(r_likes, 4))
print("p-value:", p_likes)

print("\nComments vs. Views")
print("Pearson r:", round(r_comments, 4))
print("p-value:", p_comments)
correlation_results = pd.DataFrame({
    "comparison": ["Likes vs Views", "Comments vs Views"],
    "pearson_r": [r_likes, r_comments],
    "p_value": [p_likes, p_comments]
})

correlation_results.to_csv(
    results / "study1_correlation.csv",
    index=False
)

#  ANOVA
print("\n ANOVA ")
df["engagement_group"] = pd.qcut(
    df["engagement_rate"].rank(method="first"),
    q=3,
    labels=["Low", "Medium", "High"]
)

group_summary = df.groupby(
    "engagement_group", observed=True
)["views"].agg(["count", "mean", "median"])

print("\nViews by engagement group:")
print(group_summary.round(2))

low = df.loc[df["engagement_group"] == "Low", "views"]
medium = df.loc[df["engagement_group"] == "Medium", "views"]
high = df.loc[df["engagement_group"] == "High", "views"]
f_stat, p_anova = f_oneway(low, medium, high)

print("\nOne-way ANOVA results:")
print("F-statistic:", round(f_stat, 4))
print("p-value:", p_anova)

if p_anova < 0.05:
    print("Result: Average views differ between at least")
    print("two engagement groups (p < 0.05).")
else:
    print("Result: No statistically significant")
    print("difference in average views (p >= 0.05).")

levene_stat, levene_p = levene(
    low, medium, high, center="median"
)

print("\nLevene test for equal variances:")
print("p-value:", levene_p)

print("\nShapiro-Wilk normality checks:")
for name, group in [
    ("Low", low), ("Medium", medium), ("High", high)
]:
    _, normality_p = shapiro(group)
    print(name, "group p-value:", normality_p)

h_stat, p_kruskal = kruskal(low, medium, high)

print("\nKruskal-Wallis test:")
print("H-statistic:", round(h_stat, 4))
print("p-value:", p_kruskal)

group_summary.to_csv(results / "study1_groups.csv")

test_results = pd.DataFrame({
    "test": ["ANOVA", "Levene", "Kruskal-Wallis"],
    "statistic": [f_stat, levene_stat, h_stat],
    "p_value": [p_anova, levene_p, p_kruskal]
})

test_results.to_csv(
    results / "study1_tests.csv", index=False
)

df.to_csv(results / "study1_engagement.csv", index=False)

#  CREATE GRAPHS

print("\n CREATING GRAPHS ")

plt.figure(figsize=(8, 5))
plt.scatter(df["likes"], df["views"], alpha=0.4)
plt.xlabel("Likes")
plt.ylabel("Views")
plt.title("TikTok: Likes vs Views")
plt.tight_layout()
plt.savefig(figures / "study1_likes_views.png", dpi=300)
plt.close()

plt.figure(figsize=(8, 5))
plt.scatter(df["comments"], df["views"], alpha=0.4)
plt.xlabel("Comments")
plt.ylabel("Views")
plt.title("TikTok: Comments vs Views")
plt.tight_layout()
plt.savefig(figures / "study1_comments_views.png", dpi=300)
plt.close()
group_order = ["Low", "Medium", "High"]
average_views = (
    group_summary.loc[group_order, "mean"] / 1_000_000
)

plt.figure(figsize=(8, 5))
plt.bar(group_order, average_views)
plt.xlabel("Engagement Group")
plt.ylabel("Average Views (Millions)")
plt.title("Average Views by Engagement Group")
plt.tight_layout()
plt.savefig(figures / "study1_anova_groups.png", dpi=300)
plt.close()

print("Created 3 graphs.")

print("\n INTERPRETATION ")

def interpret_correlation(name, r, p):
    if abs(r) < 0.2:
        strength = "very weak"
    elif abs(r) < 0.4:
        strength = "weak"
    elif abs(r) < 0.6:
        strength = "moderate"
    elif abs(r) < 0.8:
        strength = "strong"
    else:
        strength = "very strong"

    direction = "positive" if r > 0 else "negative"

    print(f"\n{name}:")
    print(f"The relationship is {strength} and {direction}.")

    if p < 0.05:
        print("The relationship is statistically significant.")
    else:
        print("The relationship is not statistically significant.")

interpret_correlation("Likes and Views", r_likes, p_likes)
interpret_correlation("Comments and Views", r_comments, p_comments)

print("\nANOVA:")
if p_anova < 0.05:
    print("At least two engagement groups have")
    print("different average view counts.")
else:
    print("We did not find a significant difference")
    print("in average view counts between groups.")

if levene_p < 0.05:
    print("Warning: The equal variance assumption may be violated.")

print("\nKruskal-Wallis:")
if p_kruskal < 0.05:
    print("The engagement groups differ in their")
    print("view-count distributions.")
else:
    print("No significant distribution difference found.")

print("\nIMPORTANT:")
print("Correlation and ANOVA show associations.")
print("They do not prove that engagement causes more views.")
print("Review the graphs and assumptions before")
print("writing final conclusions.")

