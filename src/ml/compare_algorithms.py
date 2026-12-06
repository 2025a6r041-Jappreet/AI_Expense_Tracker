
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline, FeatureUnion
from sklearn.model_selection import StratifiedGroupKFold, cross_val_predict

from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score
)

from src.ml.preprocessing import (
    load_dataset,
    clean_dataset,
    normalize_descriptions
)

# Load dataset
df = load_dataset("data/processed/combined_expenses.csv")

# Clean dataset
df = clean_dataset(df)

# Normalize descriptions
df = normalize_descriptions(df)

# Input and output
X = df["description"]
y = df["category"]

# Groups: Same descriptions will remain in the same fold
groups = X

print("Total Records:", len(df))
print("Unique Descriptions:", X.nunique())
print("Categories:", sorted(y.unique()))


# Combined TF-IDF
combined_tfidf = FeatureUnion([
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


# Define Machine Learning models
models = {
    "Naive Bayes": MultinomialNB(),

    "Logistic Regression": LogisticRegression(
        max_iter=1000,
        class_weight="balanced"
    ),

    "Linear SVM": LinearSVC(
        class_weight="balanced",
        random_state=42
    )
}

# Create 5-fold grouped cross-validation
cv = StratifiedGroupKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

# Evaluation metrics
def evaluate_model(y_true, y_pred):

    return {
        "Accuracy": accuracy_score(y_true, y_pred),

        "Precision (Macro)": precision_score(
            y_true, y_pred,
            average="macro",
            zero_division=0
        ),

        "Recall (Macro)": recall_score(
            y_true, y_pred,
            average="macro",
            zero_division=0
        ),

        "F1 (Macro)": f1_score(
            y_true, y_pred,
            average="macro",
            zero_division=0
        ),

        "F1 (Weighted)": f1_score(
            y_true, y_pred,
            average="weighted",
            zero_division=0
        )
    }


results = []

# Compare all ML algorithms
for name, model in models.items():

    print(f"\nEvaluating: {name}")

    pipeline = Pipeline([
        ("tfidf", combined_tfidf),
        ("classifier", model)
    ])

    # Generate out-of-fold predictions
    predictions = cross_val_predict(
        pipeline,
        X,
        y,
        groups=groups,
        cv=cv,
        n_jobs=-1
    )

    # Calculate overall evaluation metrics
    scores = evaluate_model(y, predictions)

    results.append({
        "Model": name,
        **scores
    })

    print("Accuracy:", round(scores["Accuracy"] * 100, 2), "%")
    print("Macro F1:", round(scores["F1 (Macro)"], 4))
    print("Weighted F1:", round(scores["F1 (Weighted)"], 4))
    

# Create comparison table
results_df = pd.DataFrame(results)

# Sort models by Macro F1 score
results_df = results_df.sort_values(
    by="F1 (Macro)",
    ascending=False
)

print("\n========== ALGORITHM COMPARISON ==========")

print(
    results_df.to_string(
        index=False,
        formatters={
            "Accuracy": "{:.4f}".format,
            "Precision (Macro)": "{:.4f}".format,
            "Recall (Macro)": "{:.4f}".format,
            "F1 (Macro)": "{:.4f}".format,
            "F1 (Weighted)": "{:.4f}".format
        }
    )
)

print("\nBest Algorithm:", results_df.iloc[0]["Model"])
