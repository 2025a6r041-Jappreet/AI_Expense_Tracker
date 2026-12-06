
import os
import joblib

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline, FeatureUnion
from sklearn.svm import LinearSVC

from src.ml.preprocessing import (
    load_dataset,
    clean_dataset,
    normalize_descriptions
)


# =====================================
# 1. LOAD COMPLETE DATASET
# =====================================

df = load_dataset("data/processed/combined_expenses.csv")
df = clean_dataset(df)
df = normalize_descriptions(df)

X = df["description"]
y = df["category"]

print("Total Training Records:", len(df))
print("Unique Descriptions:", X.nunique())
print("Categories:", sorted(y.unique()))


# =====================================
# 2. CREATE TUNED MODEL
# =====================================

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


# =====================================
# 3. TRAIN FINAL MODEL
# =====================================

print("\nTraining tuned Linear SVM...")

model.fit(X, y)

print("Training completed successfully!")


# =====================================
# 4. SAVE FINAL MODEL
# =====================================

os.makedirs("models", exist_ok=True)

model_path = "models/expense_model_tuned.pkl"

joblib.dump(model, model_path)

print("\nTuned model saved at:", model_path)


# =====================================
# 5. TEST SAMPLE PREDICTIONS
# =====================================

test_descriptions = [
    "swiggy food order",
    "electricity bill payment",
    "movie ticket booking",
    "hospital medical expense",
    "shopping clothes online",
    "flight ticket booking"
]

print("\n========== SAMPLE PREDICTIONS ==========")

for description in test_descriptions:

    prediction = model.predict([description])[0]

    print(description, "---->", prediction)


print("\nFinal model preparation completed!")
