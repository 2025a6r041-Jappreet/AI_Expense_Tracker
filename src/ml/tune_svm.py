
import pandas as pd

from sklearn.model_selection import StratifiedGroupKFold, cross_val_predict
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline, FeatureUnion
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


# =====================================
# 1. LOAD DATASET
# =====================================

df = load_dataset("data/processed/combined_expenses.csv")
df = clean_dataset(df)
df = normalize_descriptions(df)

X = df["description"]
y = df["category"]
groups = X

print("Total Records:", len(df))
print("Unique Descriptions:", X.nunique())


# =====================================
# 2. DEFINE CROSS VALIDATION
# =====================================

cv = StratifiedGroupKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

# Generate the same folds for every experiment
splits = list(cv.split(X, y, groups))


# =====================================
# 3. DEFINE EXPERIMENTS
# =====================================

experiments = []

for c_value in [0.1, 0.5, 1.0, 2.0, 5.0, 10.0]:

    for ngram_word in [(1, 1), (1, 2), (1, 3)]:

        for ngram_char in [(2, 4), (2, 5), (3, 5)]:

            for class_weight in ["balanced", None]:

                experiments.append({
                    "C": c_value,
                    "word_ngram": ngram_word,
                    "char_ngram": ngram_char,
                    "class_weight": class_weight
                })


# =====================================
# 4. RUN EXPERIMENTS
# =====================================

results = []

total = len(experiments)

for index, config in enumerate(experiments, start=1):

    features = FeatureUnion([
        (
            "word",
            TfidfVectorizer(
                analyzer="word",
                ngram_range=config["word_ngram"]
            )
        ),
        (
            "char",
            TfidfVectorizer(
                analyzer="char",
                ngram_range=config["char_ngram"],
                min_df=1
            )
        )
    ])

    classifier = LinearSVC(
        C=config["C"],
        class_weight=config["class_weight"],
        random_state=42
    )

    pipeline = Pipeline([
        ("tfidf", features),
        ("classifier", classifier)
    ])

    predictions = cross_val_predict(
        pipeline,
        X,
        y,
        cv=splits,
        method="predict"
    )

    accuracy = accuracy_score(y, predictions)

    precision = precision_score(
        y,
        predictions,
        average="macro",
        zero_division=0
    )

    recall = recall_score(
        y,
        predictions,
        average="macro",
        zero_division=0
    )

    macro_f1 = f1_score(
        y,
        predictions,
        average="macro",
        zero_division=0
    )

    weighted_f1 = f1_score(
        y,
        predictions,
        average="weighted",
        zero_division=0
    )

    results.append({
        "C": config["C"],
        "Word Ngram": str(config["word_ngram"]),
        "Character Ngram": str(config["char_ngram"]),
        "Class Weight": str(config["class_weight"]),
        "Accuracy": round(accuracy * 100, 2),
        "Macro Precision": round(precision, 4),
        "Macro Recall": round(recall, 4),
        "Macro F1": round(macro_f1, 4),
        "Weighted F1": round(weighted_f1, 4)
    })

    print(
        f"Experiment {index}/{total} completed | "
        f"Macro F1: {macro_f1:.4f}"
    )


# =====================================
# 5. DISPLAY BEST RESULTS
# =====================================

results_df = pd.DataFrame(results)

results_df = results_df.sort_values(
    by="Macro F1",
    ascending=False
)

print("\n========== TOP 10 SVM CONFIGURATIONS ==========")

print(
    results_df.head(10).to_string(index=False)
)

print("\n========== BEST CONFIGURATION ==========")

print(results_df.iloc[0].to_string())

# Save all results
results_df.to_csv(
    "models/svm_tuning_results.csv",
    index=False
)

print("\nAll tuning results saved successfully.")
