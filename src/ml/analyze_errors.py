
import pandas as pd

from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from sklearn.metrics import accuracy_score

# Load combined dataset
df = pd.read_csv("data/processed/combined_expenses.csv")

X = df["description"]
y = df["category"]

# 5-Fold Group Cross Validation
splitter = StratifiedGroupKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

all_predictions = pd.Series(index=df.index, dtype="object")

# Train and predict using each fold
for train_idx, test_idx in splitter.split(X, y, groups=X):

    X_train = X.iloc[train_idx]
    X_test = X.iloc[test_idx]

    y_train = y.iloc[train_idx]

    pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2))),
        ("classifier", LinearSVC())
    ])

    pipeline.fit(X_train, y_train)

    predictions = pipeline.predict(X_test)

    all_predictions.iloc[test_idx] = predictions

# Compare actual and predicted categories
results = pd.DataFrame({
    "description": X,
    "actual": y,
    "predicted": all_predictions
})

# Find incorrect predictions
errors = results[
    results["actual"] != results["predicted"]
]

print("\nTotal Records:", len(results))
print("Correct Predictions:", len(results) - len(errors))
print("Incorrect Predictions:", len(errors))

print("\nIncorrect Predictions by Category:")

print(
    errors.groupby(["actual", "predicted"])
    .size()
    .sort_values(ascending=False)
)

print("\nSample Incorrect Predictions:")

print(errors.head(30).to_string(index=False))
