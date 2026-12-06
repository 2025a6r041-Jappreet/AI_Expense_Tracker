
import pandas as pd
import shutil
from pathlib import Path

# Project root se paths
dataset_path = Path("data/synthetic/expense_examples.csv")
backup_path = Path("data/synthetic/expense_examples_backup.csv")

# Check dataset exists
if not dataset_path.exists():
    raise FileNotFoundError(f"Dataset not found: {dataset_path}")

# Backup original dataset (only if backup does not already exist)
if not backup_path.exists():
    shutil.copy2(dataset_path, backup_path)
    print("Original dataset backup created.")
else:
    print("Backup already exists. Existing backup preserved.")

# Load dataset
df = pd.read_csv(dataset_path)

# Descriptions that need category correction
corrections = {
    "grocery vegetables purchase": "Shopping",
    "bought groceries from supermarket": "Shopping",
    "bought fruits from grocery store": "Shopping",
    "vegetable shopping at market": "Shopping",
    "online grocery delivery payment": "Shopping"
}

print("\nChecking records...")

# Validate and update
for description, new_category in corrections.items():

    matching_rows = df.index[
        df["description"].astype(str).str.strip() == description
    ]

    if len(matching_rows) != 1:
        raise ValueError(
            f"Expected exactly 1 record for '{description}', "
            f"but found {len(matching_rows)}"
        )

    index = matching_rows[0]
    old_category = df.loc[index, "category"]

    if old_category != "Food":
        raise ValueError(
            f"Unexpected category for '{description}': {old_category}"
        )

    df.loc[index, "category"] = new_category

    print(f"{description}: {old_category} -> {new_category}")

# Save corrected dataset
df.to_csv(dataset_path, index=False)

print("\nUpdated category distribution:")
print(df["category"].value_counts().sort_index())

print("\nDataset saved successfully!")
print("Total records:", len(df))
