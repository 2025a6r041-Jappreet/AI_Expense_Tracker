
import pandas as pd


def load_dataset(file_path):
    """Load the expense dataset."""

    df = pd.read_csv(file_path)

    return df


def clean_dataset(df):
    """Clean and validate expense data."""

    required_columns = [
        "description",
        "amount",
        "date",
        "category"
    ]


    
    # Check required columns
    for column in required_columns:
        if column not in df.columns:
            raise ValueError(f"Missing column: {column}")

    # Validate category labels
    valid_categories = {
        "Bills",
        "Entertainment",
        "Food",
        "Health",
        "Shopping",
        "Travel"
    }

    invalid_categories = (
        set(df["category"].dropna().astype(str).str.strip().str.title())
        - valid_categories
    )

    if invalid_categories:
        raise ValueError(
            f"Invalid categories found: {invalid_categories}"
        )


    # Remove completely duplicated records
    df = df.drop_duplicates()

    # Remove records with missing values
    df = df.dropna(subset=required_columns)

    # Clean text columns
    df["description"] = (
        df["description"].astype(str).str.strip()
    )

    df["category"] = (
        df["category"].astype(str).str.strip().str.title()
    )

    # Convert amount into numeric values
    df["amount"] = pd.to_numeric(
        df["amount"],
        errors="coerce"
    )

    # Convert date into proper date format
    df["date"] = pd.to_datetime(
        df["date"],
        errors="coerce"
    )

    # Remove invalid records
    df = df.dropna(
        subset=["description", "amount", "date", "category"]
    )

    # Remove empty descriptions and invalid amounts
    df = df[
        (df["description"] != "") &
        (df["amount"] > 0) &
        (df["category"] != "")
    ]

    return df.reset_index(drop=True)


def get_dataset_summary(df):
    """Display useful dataset information."""

    print("\nDataset Summary")
    print("-------------------------")

    print("Total Records:", len(df))

    print("\nCategory Distribution:")
    print(df["category"].value_counts())

    print("\nMissing Values:")
    print(df.isnull().sum())

    print("\nDuplicate Records:", df.duplicated().sum())

    print("\nDataset Preview:")
    print(df.head())


import re

def normalize_descriptions(df):
    df = df.copy()

    # Convert descriptions to lowercase
    df["description"] = (
        df["description"].astype(str).str.lower()
    )

    # Remove transaction IDs like txn_200
    df["description"] = df["description"].apply(
        lambda text: re.sub(r"\btxn_\d+\b", "", text)
    )

    # Remove extra spaces
    df["description"] = (
        df["description"].str.replace(r"\s+", " ", regex=True).str.strip()
    )

    return df
