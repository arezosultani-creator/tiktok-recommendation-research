# STEP 2: CALCULATE BASIC STATISTICS
import pandas as pd
from pathlib import Path

folder = Path(__file__).resolve().parent
df = pd.read_csv(folder / "results" / "study1_clean.csv")

print("STUDY 1: BASIC STATISTICS ")
print("Total videos:", len(df))

columns = ["views", "likes", "comments", "shares"]

results = df[columns].agg(
    ["mean", "median", "min", "max"]
)

print("\nRESULTS ")
print(results.round(2).to_string())
results.to_csv(folder / "results" / "study1_statistics.csv")
print("\nFinished!")
print("File created: study1_statistics.csv")

