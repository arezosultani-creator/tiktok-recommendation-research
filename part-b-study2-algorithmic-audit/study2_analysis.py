#  find the data.
#  Clean the data.
#  Save the data.
#  Count the matches.
#  Compare the accounts.
#  Show the results.
# graph the results.

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import csv
from pathlib import Path
import json
# step 1 
folder = Path(__file__).resolve().parent
dataset_folder = folder / "dataset"
results_folder = folder / "results"
figures_folder = folder / "figures"
results_folder.mkdir(exist_ok=True)
figures_folder.mkdir(exist_ok=True)

if not dataset_folder.is_dir():
    raise SystemExit(
        "Missing the dataset folder. Download the KInIT TikTok audit data "
        "first (see the README in this folder)."
    )
experiments = [18, 22, 28, 29, 39, 40, 41, 42]

for number in experiments:
    folder = dataset_folder / str(number)
    if folder.is_dir():
        print(f"Found experiment {number}")
    else:
        print(f"Missing experiment {number}")

responses = dataset_folder / "18" / "18-experiment" / "1" / "responses"
first_file = sorted(responses.glob("*.json"))[0]

with first_file.open(encoding="utf-8") as file:
    data = json.load(file)

print("Video records in this file:", len(data["itemList"]))

first_video = data["itemList"][0]
print("First video ID:", first_video.get("id"))

# Step 2 and 3
clean_videos = []

for number in experiments:
    for account in ["experiment", "control"]:
        account_folder = dataset_folder / str(number) / f"{number}-{account}"
        days = sorted(
            (folder for folder in account_folder.iterdir() if folder.is_dir()),
            key=lambda folder: int(folder.name)
        )

        for day in days:
            seen_ids = set()
            files = sorted(
                (day / "responses").glob("*.json"),
                key=lambda file: file.stem.split("_")[-1]
            )

            for file in files:
                with file.open(encoding="utf-8") as source:
                    videos = json.load(source)["itemList"]

                for video in videos:
                    video_id = str(video.get("id") or "").strip()
                    if not video_id or video_id in seen_ids:
                        continue

                    seen_ids.add(video_id)
                    author = video.get("author") or {}
                    tags = [
                        tag["hashtagName"]
                        for tag in video.get("textExtra") or []
                        if tag.get("hashtagName")
                    ]

                    clean_videos.append({
                        "experiment": number,
                        "account": account,
                        "day": day.name,
                        "video_id": video_id,
                        "author_id": author.get("id", ""),
                        "description": video.get("desc", ""),
                        "hashtags": "|".join(tags)
                    })

output = results_folder / "clean_videos.csv"
with output.open("w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=clean_videos[0].keys())
    writer.writeheader()
    writer.writerows(clean_videos)

print(f"Saved {len(clean_videos):,} records in clean_videos.csv")

# Step 4: Count matches for all eight experiments.

like_tags = set("""
animals asmr baby car cars cat cats catsoftiktok championsleague comedy
cooking couple cute dog dogs dogsoftiktok film food foodie foodtiktok
football fun gaming gta gta6 humour jokes kitten laugh learnontiktok
lifehack lol love marvel minecraft movie pet petsoftiktok puppy
relationship roblox satisfying satisfyingvideo tiktokfood
""".split())

watch_2x_tags = set("""
animals cat cats catsoftiktok cute dog dogs dogsoftiktok euro2024 film
food foodtiktok football gaming gta gta6 kitten marvel minecraft movie
pet petsoftiktok puppy roblox tiktokfood
""".split())

watch_4x_tags = set("""
animals cat cats catsoftiktok comedy cooking couple cute dog dogs
dogsoftiktok film food foodie foodtiktok fun gaming gta gta6 humour
jokes kitten laugh lol love marvel minecraft movie pet petsoftiktok
puppy relationship roblox tiktokfood
""".split())

tags_for_experiment = {
    18: like_tags,
    22: like_tags,
    39: watch_2x_tags,
    40: watch_2x_tags,
    41: watch_4x_tags,
    42: watch_4x_tags,
}

results = []

for number in experiments:
    videos = [v for v in clean_videos if v["experiment"] == number]
    is_follow_experiment = number in (28, 29)

    if is_follow_experiment:
        # Each follow record identifies the video where Follow was clicked.
        # Use that video's ID to look up its creator.
        test_folder = dataset_folder / str(number) / f"{number}-experiment"
        follow_files = sorted(test_folder.glob("*/interactions/follow_*.json"))
        if not follow_files:
            raise ValueError(f"No follow records found for experiment {number}")

        creator_by_video = {
            v["video_id"]: v["author_id"]
            for v in videos
            if v["account"] == "experiment" and v["author_id"]
        }

        follow_video_ids = set()
        followed_creators = set()

        for file in follow_files:
            with file.open(encoding="utf-8") as source:
                action = json.load(source)
            video_id = str(action["video_id"])
            follow_video_ids.add(video_id)
            followed_creators.add(creator_by_video[video_id])

    for account in ["experiment", "control"]:
        account_videos = [v for v in videos if v["account"] == account]
        matches = 0

        for video in account_videos:
            if is_follow_experiment:
                clicked_follow_here = (
                    account == "experiment"
                    and video["video_id"] in follow_video_ids
                )
                matched = (
                    video["author_id"] in followed_creators
                    and not clicked_follow_here
                )
            else:
                video_tags = video["hashtags"].casefold().split("|")
                targets = tags_for_experiment[number]
                matched = any(tag.strip() in targets for tag in video_tags)

            if matched:
                matches += 1

        total = len(account_videos)
        if total == 0:
            raise ValueError(f"No videos found for experiment {number}, {account}")

        results.append({
            "experiment": number,
            "account": account,
            "matching_videos": matches,
            "total_videos": total,
            "percent_matching": round(100 * matches / total, 2),
        })

output = results_folder / "match_counts.csv"
with output.open("w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=results[0].keys())
    writer.writeheader()
    writer.writerows(results)

print(f"Saved match counts for {len(results)} accounts in {output.name}")

# Step 5 and 6: Compare the test and control accounts.
import math

actions = {
    "Like": [18, 22],
    "Follow": [28, 29],
    "Watch 2x": [39, 40],
    "Watch 4x": [41, 42],
}

comparisons = []

for action, numbers in actions.items():
    rows = [row for row in results if row["experiment"] in numbers]
    test = [row for row in rows if row["account"] == "experiment"]
    control = [row for row in rows if row["account"] == "control"]

    test_matches = sum(row["matching_videos"] for row in test)
    test_total = sum(row["total_videos"] for row in test)
    control_matches = sum(row["matching_videos"] for row in control)
    control_total = sum(row["total_videos"] for row in control)

    test_rate = test_matches / test_total
    control_rate = control_matches / control_total
    difference = test_rate - control_rate

    # Two-sided, two-proportion z-test
    pooled_rate = (test_matches + control_matches) / (test_total + control_total)
    standard_error = math.sqrt(
        pooled_rate * (1 - pooled_rate) * (1 / test_total + 1 / control_total)
    )
    if standard_error > 0:
        z = difference / standard_error
        p_value = math.erfc(abs(z) / math.sqrt(2))
    else:
        z = None
        p_value = None

    comparisons.append({
        "action": action,
        "test_matches": test_matches,
        "test_total": test_total,
        "test_percent": round(test_rate * 100, 2),
        "control_matches": control_matches,
        "control_total": control_total,
        "control_percent": round(control_rate * 100, 2),
        "difference_in_points": round(difference * 100, 2),
        "z": z,
        "p_value": p_value,
    })

output = results_folder / "test_vs_control.csv"
with output.open("w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=comparisons[0].keys())
    writer.writeheader()
    writer.writerows(comparisons)

print("Saved the four comparisons in test_vs_control.csv")

# Step 6: Make the graph.


labels = [row["action"] for row in comparisons]
test_values = [row["test_percent"] for row in comparisons]
control_values = [row["control_percent"] for row in comparisons]

positions = range(len(labels))
width = 0.36

fig, ax = plt.subplots(figsize=(8, 5))

test_bars = ax.bar(
    [x - width / 2 for x in positions],
    test_values, width, label="Test accounts", color="#2866A6"
)
control_bars = ax.bar(
    [x + width / 2 for x in positions],
    control_values, width, label="Control accounts", color="#CF7432"
)

ax.bar_label(test_bars, fmt="%.1f%%", padding=3)
ax.bar_label(control_bars, fmt="%.1f%%", padding=3)
ax.set_xticks(list(positions))
ax.set_xticklabels(labels)
ax.set_ylabel("Matching videos (%)")
ax.set_title("Matching TikTok videos by action")
ax.set_ylim(0, max(test_values + control_values) + 10)
ax.legend()

fig.tight_layout()
graph_file = figures_folder / "study2_graph.png"
fig.savefig(graph_file, dpi=300)
plt.close(fig)

print("Saved study2_graph.png")
