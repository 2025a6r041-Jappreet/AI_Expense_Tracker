
import pandas as pd

from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score
)


# Load dataset
df = pd.read_csv("data/processed/combined_expenses.csv")

X = df["description"]
y = df["category"]

# Same 5-fold grouped split for both models
splitter = StratifiedGroupKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

models = {
    "SVM Without Balanced": LinearSVC(),

    "SVM With Balanced": LinearSVC(
        class_weight="balanced"
    )
}

results = []

for name, model in models.items():

    all_predictions = pd.Series(index=df.index, dtype="object")

    for train_idx, test_idx in splitter.split(X, y, groups=X):

        X_train = X.iloc[train_idx]
        X_test = X.iloc[test_idx]

        y_train = y.iloc[train_idx]

        pipeline = Pipeline([
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2))),
            ("classifier", model)
        ])

        pipeline.fit(X_train, y_train)

        predictions = pipeline.predict(X_test)

        all_predictions.iloc[test_idx] = predictions

    accuracy = accuracy_score(y, all_predictions)

    precision = precision_score(
        y, all_predictions,
        average="weighted",
        zero_division=0
    )

    recall = recall_score(
        y, all_predictions,
        average="weighted",
        zero_division=0
    )

    f1 = f1_score(
        y, all_predictions,
        average="weighted",
        zero_division=0
    )

    macro_f1 = f1_score(
        y, all_predictions,
        average="macro",
        zero_division=0
    )

    shopping_precision = precision_score(
        y, all_predictions,
        labels=["Shopping"],
        average=None,
        zero_division=0
    )[0]

    shopping_recall = recall_score(
        y, all_predictions,
        labels=["Shopping"],
        average=None,
        zero_division=0
    )[0]

    results.append({
        "Model": name,
        "Accuracy": accuracy,
        "Weighted F1": f1,
        "Macro F1": macro_f1,
        "Shopping Precision": shopping_precision,
        "Shopping Recall": shopping_recall
    })


# Display comparison
results_df = pd.DataFrame(results)

print("\n========== SVM COMPARISON ==========")
print(results_df.to_string(index=False))
