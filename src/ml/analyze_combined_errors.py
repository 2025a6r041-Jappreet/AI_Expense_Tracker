
import pandas as pd

from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import Pipeline, FeatureUnion
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from sklearn.metrics import accuracy_score, classification_report


# Load dataset
df = pd.read_csv("data/processed/combined_expenses.csv")

X = df["description"].astype(str)
y = df["category"]


# Same cross-validation settings
splitter = StratifiedGroupKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)


# Store predictions
all_predictions = pd.Series(
    index=y.index,
    dtype="object"
)


print("========== COMBINED TF-IDF ERROR ANALYSIS ==========")


# Five-fold grouped cross-validation
for fold, (train_idx, test_idx) in enumerate(
    splitter.split(X, y, groups=X),
    start=1
):

    X_train = X.iloc[train_idx]
    X_test = X.iloc[test_idx]

    y_train = y.iloc[train_idx]

    # Word + Character TF-IDF
    combined_vectorizer = FeatureUnion([
        ("word", TfidfVectorizer(
            analyzer="word",
            ngram_range=(1, 2)
        )),

        ("char", TfidfVectorizer(
            analyzer="char",
            ngram_range=(2, 5),
            min_df=1
        ))
    ])

    pipeline = Pipeline([
        ("tfidf", combined_vectorizer),
        ("classifier", LinearSVC())
    ])

    pipeline.fit(X_train, y_train)

    predictions = pipeline.predict(X_test)

    all_predictions.iloc[test_idx] = predictions

    print(f"Fold {fold} completed")


# Overall accuracy
print("\nOverall Accuracy:",
      round(accuracy_score(y, all_predictions) * 100, 2), "%")


# Classification report
print("\n========== CLASSIFICATION REPORT ==========")

print(classification_report(
    y,
    all_predictions,
    zero_division=0
))


# Create error dataframe
errors = pd.DataFrame({
    "description": X,
    "actual": y,
    "predicted": all_predictions
})

errors = errors[
    errors["actual"] != errors["predicted"]
]


# Total errors
print("\nTotal Incorrect Predictions:", len(errors))


# Most confused category pairs
print("\n========== CATEGORY-WISE ERRORS ==========")

print(
    errors.groupby(
        ["actual", "predicted"]
    ).size().sort_values(ascending=False)
)


# Most frequently misclassified descriptions
print("\n========== MOST MISCLASSIFIED DESCRIPTIONS ==========")

print(
    errors.groupby(
        ["description", "actual", "predicted"]
    ).size().sort_values(ascending=False).head(30)
)


# Save errors
errors.to_csv(
    "combined_model_errors.csv",
    index=False
)

print("\nError analysis saved to combined_model_errors.csv")
# Audit frequently misclassified descriptions

print("\n========== DESCRIPTION AUDIT ==========")

audit_descriptions = [
    "gym membership",
    "jio fiber",
    "property tax",
    "dentist",
    "amazon",
    "pathology lab",
    "mcdonalds",
    "myntra",
    "starbucks",
    "bigbasket"
]

for description in audit_descriptions:

    matching_rows = df[
        df["description"].str.lower().str.strip() == description
    ]

    print(f"\n{description}")
    print("Total records:", len(matching_rows))
    print("Category distribution:")
    print(matching_rows["category"].value_counts().to_string())
    
    print("\n========== UNIQUE ERROR ANALYSIS ==========")

    print(
        "Total incorrect records:",
        len(errors)
    )

    print(
        "Unique incorrect descriptions:",
        errors["description"].nunique()
    )

    print("\nUnique incorrect descriptions by category:")

    print(
        errors.groupby("actual")["description"]
        .nunique()
        .sort_values(ascending=False)
    )

    print("\n========== DATASET DIVERSITY ANALYSIS ==========")

    for category in sorted(df["category"].unique()):

        category_data = df[
            df["category"] == category
        ]

        total_records = len(category_data)

        unique_descriptions = (
            category_data["description"]
            .str.lower()
            .str.strip()
            .nunique()
        )

        print(f"\nCategory: {category}")
        print("Total records:", total_records)
        print("Unique descriptions:", unique_descriptions)
        print(
            "Repeated records:",
            total_records - unique_descriptions
        )
        