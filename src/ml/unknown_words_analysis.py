
import pandas as pd

from sklearn.model_selection import StratifiedGroupKFold
from sklearn.feature_extraction.text import TfidfVectorizer
from collections import Counter, defaultdict


# Load dataset
df = pd.read_csv("data/processed/combined_expenses.csv")

X = df["description"].astype(str)
y = df["category"]


# Grouped cross-validation
splitter = StratifiedGroupKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

unknown_counter = Counter()
unknown_categories = defaultdict(Counter)

total_features = 0
total_unknown = 0


print("\n========== TF-IDF FEATURE ANALYSIS ==========")


for fold, (train_idx, test_idx) in enumerate(
    splitter.split(X, y, groups=X), start=1
):

    X_train = X.iloc[train_idx]
    X_test = X.iloc[test_idx]
    y_test = y.iloc[test_idx]

    # Fit actual TF-IDF configuration
    vectorizer = TfidfVectorizer(
        ngram_range=(1, 2)
    )

    vectorizer.fit(X_train)

    vocabulary = set(vectorizer.get_feature_names_out())

    # Use the exact tokenizer used by TF-IDF
    analyzer = vectorizer.build_analyzer()

    fold_total = 0
    fold_unknown = 0

    for description, category in zip(X_test, y_test):

        features = analyzer(description)

        for feature in features:

            fold_total += 1
            total_features += 1

            if feature not in vocabulary:

                fold_unknown += 1
                total_unknown += 1

                unknown_counter[feature] += 1
                unknown_categories[feature][category] += 1

    percentage = (
        fold_unknown / fold_total * 100
        if fold_total > 0 else 0
    )

    print(f"\nFold {fold}")
    print("Total TF-IDF Features:", fold_total)
    print("Unknown TF-IDF Features:", fold_unknown)
    print("Unknown Feature Percentage:", round(percentage, 2), "%")


# Overall results
print("\n========== OVERALL RESULT ==========")

overall_percentage = (
    total_unknown / total_features * 100
    if total_features > 0 else 0
)

print("Total Features:", total_features)
print("Unknown Features:", total_unknown)
print("Unknown Feature Percentage:", round(overall_percentage, 2), "%")


# Top unknown features
print("\n========== TOP 30 UNKNOWN FEATURES ==========")

for feature, count in unknown_counter.most_common(30):

    print(
        feature,
        "| Count:", count,
        "| Categories:", dict(unknown_categories[feature])
    )
