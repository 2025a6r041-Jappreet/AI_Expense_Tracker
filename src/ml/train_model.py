
import pandas as pd
import joblib
import os

from sklearn.model_selection import StratifiedGroupKFold, cross_val_predict
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline, FeatureUnion
from sklearn.svm import LinearSVC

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


# Load and clean dataset
df = load_dataset("data/processed/combined_expenses.csv")
df = clean_dataset(df)
df = normalize_descriptions(df)

# Input and output
X = df["description"]
y = df["category"]

print("Total Records:", len(df))
print("Unique Descriptions:", X.nunique())
print("Categories:", sorted(y.unique()))

# Combined Word + Character TF-IDF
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

# Define Linear SVM model
model = LinearSVC(
    class_weight="balanced",
    random_state=42
)

# Create complete ML pipeline
pipeline = Pipeline([
    ("tfidf", combined_tfidf),
    ("classifier", model)
])

# Grouped 5-Fold Cross-Validation
groups = X

cv = StratifiedGroupKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

# Generate predictions for all records
predictions = cross_val_predict(
    pipeline,
    X,
    y,
    cv=cv,
    groups=groups,
    method="predict"
)

# Evaluate model
accuracy = accuracy_score(y, predictions)

precision = precision_score(
    y, predictions,
    average="macro",
    zero_division=0
)

recall = recall_score(
    y, predictions,
    average="macro",
    zero_division=0
)

f1 = f1_score(
    y, predictions,
    average="macro",
    zero_division=0
)

weighted_f1 = f1_score(
    y, predictions,
    average="weighted",
    zero_division=0
)

# Display evaluation results
print("\n========== MODEL EVALUATION ==========")

print("Model: Linear SVM")
print("Evaluation: Grouped 5-Fold Cross-Validation")
print("Accuracy:", round(accuracy * 100, 2), "%")
print("Macro Precision:", round(precision, 4))
print("Macro Recall:", round(recall, 4))
print("Macro F1:", round(f1, 4))
print("Weighted F1:", round(weighted_f1, 4))

print("\n========== CLASSIFICATION REPORT ==========")

print(
    classification_report(
        y,
        predictions,
        zero_division=0
    )
)

# Train final model on the complete dataset
print("\n========== FINAL MODEL TRAINING ==========")

pipeline.fit(X, y)

print("Final model trained on all records:", len(X))

# Create models folder if it does not exist
os.makedirs("models", exist_ok=True)

# Save complete ML pipeline
model_path = "models/expense_model.pkl"

joblib.dump(pipeline, model_path)

print("Model saved successfully at:", model_path)
