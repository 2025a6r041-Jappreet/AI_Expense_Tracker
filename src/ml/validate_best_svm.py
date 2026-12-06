
import pandas as pd

from sklearn.model_selection import train_test_split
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


# Load dataset
df = load_dataset("data/processed/combined_expenses.csv")
df = clean_dataset(df)
df = normalize_descriptions(df)

# Split unique descriptions, not individual duplicate rows
unique_data = df[["description", "category"]].drop_duplicates()

train_desc, test_desc = train_test_split(
    unique_data["description"],
    test_size=0.20,
    random_state=42,
    stratify=unique_data["category"]
)

train_df = df[df["description"].isin(train_desc)]
test_df = df[df["description"].isin(test_desc)]

X_train = train_df["description"]
y_train = train_df["category"]

X_test = test_df["description"]
y_test = test_df["category"]

print("Training Records:", len(train_df))
print("Testing Records:", len(test_df))
print("Training Unique Descriptions:", X_train.nunique())
print("Testing Unique Descriptions:", X_test.nunique())


def create_pipeline(word_ngram, char_ngram, c, class_weight):

    features = FeatureUnion([
        (
            "word",
            TfidfVectorizer(
                analyzer="word",
                ngram_range=word_ngram
            )
        ),
        (
            "char",
            TfidfVectorizer(
                analyzer="char",
                ngram_range=char_ngram,
                min_df=1
            )
        )
    ])

    return Pipeline([
        ("tfidf", features),
        ("classifier", LinearSVC(
            C=c,
            class_weight=class_weight,
            random_state=42
        ))
    ])


models = {
    "Original Linear SVM": create_pipeline(
        (1, 2), (2, 5), 1.0, "balanced"
    ),

    "Tuned Linear SVM": create_pipeline(
        (1, 1), (3, 5), 1.0, None
    )
}


for name, model in models.items():

    print(f"\n========== {name} ==========")

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    print("Accuracy:",
          round(accuracy_score(y_test, predictions) * 100, 2), "%")

    print("Macro Precision:",
          round(precision_score(
              y_test, predictions,
              average="macro", zero_division=0
          ), 4))

    print("Macro Recall:",
          round(recall_score(
              y_test, predictions,
              average="macro", zero_division=0
          ), 4))

    print("Macro F1:",
          round(f1_score(
              y_test, predictions,
              average="macro", zero_division=0
          ), 4))

    print("\nClassification Report:")
    print(classification_report(
        y_test,
        predictions,
        zero_division=0
    ))
