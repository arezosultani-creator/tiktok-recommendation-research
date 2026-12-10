# two libereies that i use for reading the excel and two proportion test
from pathlib import Path

import pandas as pd
from statsmodels.stats.proportion import proportions_ztest

folder = Path(__file__).resolve().parent
data_file = folder / "data" / "TikTok.xlsx"
results_file = folder / "results" / "Part_A_Results.xlsx"
results_file.parent.mkdir(exist_ok=True)

# Read Excel files
read_sheet1 = pd.read_excel(data_file, sheet_name="Sheet1")
read_sheet2 = pd.read_excel(data_file, sheet_name="Sheet2")

# Clean the data

columns_to_clean = [ "Match", "Phase", "Condition","Target Category"]

for column in columns_to_clean:

    read_sheet1[column] = (
        read_sheet1[column]
        .astype("string")
        .str.lower()
        .str.strip()
    )

    read_sheet2[column] = (
        read_sheet2[column]
        .astype("string")
        .str.lower()
        .str.strip()
    )


# Categories and interactions

tiktok_category = ["fitness", "food", "car"]

tiktok_user_interaction = [ "like", "follow","not interested","control"]

result = []


#  Analyze data

def analyze_data(data, trial, category, user_interaction):

    # Baseline videos row
    baseline = data[
        (data["Target Category"] == category) &
        (data["Condition"] == user_interaction) &
        (data["Phase"] == "baseline")
    ]

    # After treatment videos

    after = data[
        (data["Target Category"] == category) &
        (data["Condition"] == user_interaction) &
        (data["Phase"] == "after")
    ]

    # Count videos

    baseline_total = len(baseline)
    after_total = len(after)

    baseline_yes = int(
        (baseline["Match"] == "yes").sum()
    )

    after_yes = int(
        (after["Match"] == "yes").sum()
    )

    # Check for missing data
    if baseline_total == 0 or after_total == 0:

        result.append({
            "Trial": trial,
            "Category": category,
            "Interaction": user_interaction,
            "Baseline Matches": baseline_yes,
            "Baseline Total": baseline_total,
            "Baseline %": "N/A",
            "After Matches": after_yes,
            "After Total": after_total,
            "After %": "N/A",
            "Change": "N/A",
            "Z-value": "N/A",
            "P-value": "N/A",
            "Significance": "Missing Data",
            "Floor Effect": "N/A",
            "Interpretation": "Missing baseline or after data"
        })

        return

    #  Calculate percentages

    baseline_percentage = (
        baseline_yes / baseline_total
    ) * 100

    after_percentage = (
        after_yes / after_total
    ) * 100

    percentage_change = (
        after_percentage - baseline_percentage
    )


    # Identify floor effect

    if user_interaction == "not interested" and baseline_yes == 0:

        floor_effect = "Yes"

    else:

        floor_effect = "No"


    #  Calculate Z-value and P-value

    if (
        (baseline_yes == 0 and after_yes == 0)
        or
        (
            baseline_yes == baseline_total
            and after_yes == after_total
        )
    ):

        z_value = None
        p_value = None
        significance = "N/A"

    else:

        count = [baseline_yes, after_yes]

        total = [baseline_total, after_total]

        z_value, p_value = proportions_ztest(
            count,
            total
        )

        if p_value < 0.05:

            significance = "Significant"

        else:

            significance = "Not Significant"


    # Save results

    result.append({

        "Trial": trial,

        "Category": category,

        "Interaction": user_interaction,

        "Baseline Matches": baseline_yes,

        "Baseline Total": baseline_total,

        "Baseline %": round(baseline_percentage, 2),

        "After Matches": after_yes,

        "After Total": after_total,

        "After %": round(after_percentage, 2),

        "Change": round(percentage_change, 2),

        "Z-value": (
            round(z_value, 4)
            if z_value is not None
            else "N/A"
        ),

        "P-value": (
            round(p_value, 4)
            if p_value is not None
            else "N/A"
        ),

        "Significance": significance,

        "Floor Effect": floor_effect,

    })


#  Analyze both trials

for category in tiktok_category:

    for user_interaction in tiktok_user_interaction:

        analyze_data(
            read_sheet1,
            "Trial 1",
            category,
            user_interaction
        )

        analyze_data(
            read_sheet2,
            "Trial 2",
            category,
            user_interaction
        )


#  Create results table

results_table = pd.DataFrame(result)


#  Print results

print("\nTikTok Research - Part A Results\n")

print(results_table.to_string(index=False))


# Save results to Excel

results_table.to_excel(
    results_file,
    #tells pandas not to save its row numbers in the Excel file.
    index=False
)


print("\nPart A analysis complete!")

print("Results saved as", results_file.relative_to(folder))

print("Total results:", len(results_table))