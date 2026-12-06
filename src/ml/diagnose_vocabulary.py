
import pandas as pd

from sklearn.model_selection import StratifiedGroupKFold
from sklearn.feature_extraction.text import TfidfVectorizer


# 1. Load dataset
df = pd.read_csv("data/processed/combined_expenses.csv")

X = df["description"].astype(str)
y = df["category"]


# 2. Create 5-fold grouped cross-validation
splitter = StratifiedGroupKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

unknown_word_counts = []
total_word_counts = []

print("\n========== VOCABULARY DIAGNOSIS ==========")


# 3. Check vocabulary in every fold
for fold, (train_idx, test_idx) in enumerate(
    splitter.split(X, y, groups=X), start=1
):

    X_train = X.iloc[train_idx]
    X_test = X.iloc[test_idx]

    # Fit TF-IDF only on training descriptions
    vectorizer = TfidfVectorizer(ngram_range=(1, 2))

    vectorizer.fit(X_train)

    # Get training vocabulary
    vocabulary = set(vectorizer.get_feature_names_out())

    unknown_words = 0
    total_words = 0

    # Check words in test descriptions
    for description in X_test:

        words = description.lower().split()

        for word in words:

            total_words += 1

            if word not in vocabulary:
                unknown_words += 1

    unknown_word_counts.append(unknown_words)
    total_word_counts.append(total_words)

    unknown_percentage = (
        unknown_words / total_words * 100
        if total_words > 0 else 0
    )

    print(f"\nFold {fold}")
    print("Training Vocabulary Size:", len(vocabulary))
    print("Total Test Words:", total_words)
    print("Unknown Words:", unknown_words)
    print("Unknown Word Percentage:", round(unknown_percentage, 2), "%")


# 4. Overall result
total_unknown = sum(unknown_word_counts)
total_words = sum(total_word_counts)

overall_percentage = (
    total_unknown / total_words * 100
    if total_words > 0 else 0
)

print("\n========== OVERALL RESULT ==========")
print("Total Test Words:", total_words)
print("Total Unknown Words:", total_unknown)
print("Overall Unknown Word Percentage:", round(overall_percentage, 2), "%")
