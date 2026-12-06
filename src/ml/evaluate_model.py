
import os
import matplotlib.pyplot as plt
import joblib

os.makedirs("reports", exist_ok=True)

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline, FeatureUnion
from sklearn.svm import LinearSVC
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix,
    ConfusionMatrixDisplay
)

from src.ml.preprocessing import (
    load_dataset,
    clean_dataset,
    normalize_descriptions
)

# 1. LOAD AND PREPROCESS DATASET

df = load_dataset("data/processed/combined_expenses.csv")
df = clean_dataset(df)
df = normalize_descriptions(df)

# 2. UNIQUE DESCRIPTION BASED TRAIN TEST SPLIT

# Remove duplicate descriptions
evaluation_df = df.drop_duplicates(
    subset=["description", "category"]
).reset_index(drop=True)

# Separate features and target
X = evaluation_df["description"]
y = evaluation_df["category"]

print("\nTotal Records:", len(df))
print("Unique Descriptions:", X.nunique())

# Split unique descriptions into training and testing
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("\nTraining Records:", len(X_train))
print("Testing Records:", len(X_test))

print("Training Unique Descriptions:", X_train.nunique())
print("Testing Unique Descriptions:", X_test.nunique())

# 3. CREATE SAME TUNED MODEL

features = FeatureUnion([
    (
        "word",
        TfidfVectorizer(
            analyzer="word",
            ngram_range=(1, 1)
        )
    ),
    (
        "char",
        TfidfVectorizer(
            analyzer="char",
            ngram_range=(3, 5),
            min_df=1
        )
    )
])

model = Pipeline([
    ("tfidf", features),
    ("classifier", LinearSVC(
        C=1.0,
        class_weight=None,
        random_state=42
    ))
])


# 4. TRAIN AND EVALUATE

print("\nTraining evaluation model...")

model.fit(X_train, y_train)

y_pred = model.predict(X_test)
# DISPLAY MISCLASSIFIED EXAMPLES

import pandas as pd

errors = pd.DataFrame({
    "Description": X_test.values,
    "Actual Category": y_test.values,
    "Predicted Category": y_pred
})

errors = errors[
    errors["Actual Category"] != errors["Predicted Category"]
]

print("\n========== MISCLASSIFIED RECORDS ==========")
print(errors.to_string(index=False))

errors.to_csv(
    "reports/misclassified_examples.csv",
    index=False
)

accuracy = accuracy_score(y_test, y_pred)

precision = precision_score(
    y_test, y_pred, average="weighted", zero_division=0
)

recall = recall_score(
    y_test, y_pred, average="weighted", zero_division=0
)

f1 = f1_score(
    y_test, y_pred, average="weighted", zero_division=0
)


# 5. DISPLAY METRICS

print("\n========== MODEL EVALUATION ==========")

print(f"Accuracy:  {accuracy * 100:.2f}%")
print(f"Precision: {precision * 100:.2f}%")
print(f"Recall:    {recall * 100:.2f}%")
print(f"F1 Score:  {f1 * 100:.2f}%")

print("\nClassification Report:\n")

report = classification_report(
    y_test,
    y_pred,
    zero_division=0
)

print(report)


# 6. SAVE EVALUATION REPORT

with open(
    "reports/model_evaluation.txt",
    "w",
    encoding="utf-8"

) as file:

    file.write("AI EXPENSE TRACKER - MODEL EVALUATION\n\n")

    file.write(f"Accuracy: {accuracy * 100:.2f}%\n")
    file.write(f"Precision: {precision * 100:.2f}%\n")
    file.write(f"Recall: {recall * 100:.2f}%\n")
    file.write(f"F1 Score: {f1 * 100:.2f}%\n\n")

    file.write(report)


# 7. CONFUSION MATRIX

labels = sorted(y.unique())

cm = confusion_matrix(
    y_test,
    y_pred,
    labels=labels
)

display = ConfusionMatrixDisplay(
    confusion_matrix=cm,
    display_labels=labels
)

fig, ax = plt.subplots(figsize=(9, 7))

display.plot(
    ax=ax,
    cmap="Blues",
    xticks_rotation=45,
    values_format="d"
)

plt.title("AI Expense Categorization - Confusion Matrix")
plt.tight_layout()

plt.savefig(
    "reports/confusion_matrix.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("\nConfusion Matrix saved successfully!")
print("Evaluation report saved successfully!")
print("\nModel evaluation completed!")
