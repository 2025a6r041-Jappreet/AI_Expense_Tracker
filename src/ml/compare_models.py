
import pandas as pd

from sklearn.model_selection import StratifiedGroupKFold, cross_val_predict
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline, FeatureUnion
from sklearn.svm import LinearSVC
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report
)

from src.ml.preprocessing import (
    load_dataset,
    clean_dataset,
    normalize_descriptions
)


# =====================================
# 1. LOAD AND PREPARE DATASET
# =====================================

df = load_dataset("data/processed/combined_expenses.csv")
df = clean_dataset(df)
df = normalize_descriptions(df)

X = df["description"]
y = df["category"]
groups = X

print("\n========== DATASET INFORMATION ==========")
print("Total Records:", len(df))
print("Unique Descriptions:", X.nunique())
print("Categories:", sorted(y.unique()))


# =====================================
# 2. DEFINE TF-IDF FEATURES
# =====================================

def create_features():

    return FeatureUnion([
        (
            "word",
            TfidfVectorizer(
                analyzer="word",
                ngram_range=(1, 2)
            )
        ),
        (
            "char",
            TfidfVectorizer(
                analyzer="char",
                ngram_range=(2, 5),
                min_df=1
            )
        )
    ])


# =====================================
# 3. DEFINE MODELS
# =====================================

models = {
    "Linear SVM": LinearSVC(
        class_weight="balanced",
        random_state=42
    ),

    "Logistic Regression": LogisticRegression(
        class_weight="balanced",
        max_iter=2000,
        random_state=42
    ),

    "Multinomial Naive Bayes": MultinomialNB(
        alpha=0.5
    )
}


# =====================================
# 4. GROUPED CROSS VALIDATION
# =====================================

cv = StratifiedGroupKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

results = []
predictions = {}

for model_name, classifier in models.items():

    print(f"\n\n========== {model_name} ==========")

    pipeline = Pipeline([
        ("tfidf", create_features()),
        ("classifier", classifier)
    ])

    predicted = cross_val_predict(
        pipeline,
        X,
        y,
        cv=cv,
        groups=groups,
        method="predict"
    )

    predictions[model_name] = predicted

    accuracy = accuracy_score(y, predicted)

    precision = precision_score(
        y, predicted,
        average="macro",
        zero_division=0
    )

    recall = recall_score(
        y, predicted,
        average="macro",
        zero_division=0
    )

    macro_f1 = f1_score(
        y, predicted,
        average="macro",
        zero_division=0
    )

    weighted_f1 = f1_score(
        y, predicted,
        average="weighted",
        zero_division=0
    )

    results.append({
        "Model": model_name,
        "Accuracy": round(accuracy * 100, 2),
        "Macro Precision": round(precision, 4),
        "Macro Recall": round(recall, 4),
        "Macro F1": round(macro_f1, 4),
        "Weighted F1": round(weighted_f1, 4)
    })

    print("Accuracy:", round(accuracy * 100, 2), "%")
    print("Macro Precision:", round(precision, 4))
    print("Macro Recall:", round(recall, 4))
    print("Macro F1:", round(macro_f1, 4))
    print("Weighted F1:", round(weighted_f1, 4))

    print("\nClassification Report:")
    print(
        classification_report(
            y,
            predicted,
            zero_division=0
        )
    )


# =====================================
# 5. FINAL COMPARISON
# =====================================

results_df = pd.DataFrame(results)

results_df = results_df.sort_values(
    by="Macro F1",
    ascending=False
)

print("\n\n========== FINAL MODEL COMPARISON ==========")
print(results_df.to_string(index=False))

print("\nBest Model:", results_df.iloc[0]["Model"])
print("Best Macro F1:", results_df.iloc[0]["Macro F1"])

# Save comparison results
results_df.to_csv(
    "models/model_comparison_results.csv",
    index=False
)

print("\nComparison results saved successfully.")

