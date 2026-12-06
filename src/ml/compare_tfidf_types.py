
import pandas as pd

from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from sklearn.metrics import accuracy_score, f1_score
from sklearn.metrics import classification_report
from sklearn.metrics import confusion_matrix, ConfusionMatrixDisplay
import matplotlib.pyplot as plt


# Load dataset
df = pd.read_csv("data/processed/combined_expenses.csv")

X = df["description"].astype(str)
y = df["category"]


# Same grouped cross-validation for all experiments
splitter = StratifiedGroupKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)


# Three TF-IDF approaches
experiments = {

    "Word TF-IDF": TfidfVectorizer(
        analyzer="word",
        ngram_range=(1, 2)
    ),

    "Character TF-IDF": TfidfVectorizer(
        analyzer="char",
        ngram_range=(2, 5),
        min_df=1
    ),

    "Combined TF-IDF": TfidfVectorizer(
        analyzer="word",
        ngram_range=(1, 2)
    ),

    "Combined TF-IDF (char_wb)": TfidfVectorizer(
        analyzer="word",
        ngram_range=(1, 2)
    )
}


results = []

for name, vectorizer in experiments.items():

    print(f"\n========== {name} ==========")

    all_predictions = pd.Series(
        index=y.index,
        dtype="object"
    )

    fold_accuracies = []

    for fold, (train_idx, test_idx) in enumerate(
        splitter.split(X, y, groups=X),
        start=1
    ):

        X_train = X.iloc[train_idx]
        X_test = X.iloc[test_idx]

        y_train = y.iloc[train_idx]
        y_test = y.iloc[test_idx]

        # Combined approach uses word + character features
        if name in ["Combined TF-IDF", "Combined TF-IDF (char_wb)"]:

            from sklearn.pipeline import FeatureUnion

            combined_vectorizer = FeatureUnion([
                ("word", TfidfVectorizer(
                    analyzer="word",
                    ngram_range=(1, 2)
                )),

                ("char", TfidfVectorizer(
                    analyzer="char_wb" if name == "Combined TF-IDF (char_wb)" else "char",
                    ngram_range=(2, 5),
                    min_df=1
                ))
            ])

            pipeline = Pipeline([
                ("tfidf", combined_vectorizer),
                ("classifier", LinearSVC())
            ])

        else:

            pipeline = Pipeline([
                ("tfidf", vectorizer),
                ("classifier", LinearSVC())
            ])

        pipeline.fit(X_train, y_train)

        predictions = pipeline.predict(X_test)

        accuracy = accuracy_score(y_test, predictions)

        fold_accuracies.append(accuracy)

        all_predictions.iloc[test_idx] = predictions

        print(
            f"Fold {fold}: "
            f"Accuracy = {accuracy * 100:.2f}%"
        )

    overall_accuracy = accuracy_score(y, all_predictions)

    macro_f1 = f1_score(
        y,
        all_predictions,
        average="macro"
    )

    weighted_f1 = f1_score(
        y,
        all_predictions,
        average="weighted"
    )

    print("\nOverall Accuracy:",
          round(overall_accuracy * 100, 2), "%")

    print("Macro F1:",
          round(macro_f1, 4))

    print("Weighted F1:",
          round(weighted_f1, 4))
    if name == "Combined TF-IDF":

        print("\nClassification Report:")
        print(classification_report(
            y,
            all_predictions,
            zero_division=0
        ))

        errors = pd.DataFrame({
            "description": X,
            "actual": y,
            "predicted": all_predictions
        })

        errors = errors[
            errors["actual"] != errors["predicted"]
        ]

        print("\n========== TOP MISCLASSIFICATIONS ==========")

        print(
            errors.groupby(
                ["actual", "predicted"]
            ).size().sort_values(ascending=False)
        )

        print("\n========== SAMPLE WRONG PREDICTIONS ==========")

        print(errors.head(40).to_string(index=False))

        cm = confusion_matrix(
            y,
            all_predictions,
            labels=sorted(y.unique())
        )

        disp = ConfusionMatrixDisplay(
            confusion_matrix=cm,
            display_labels=sorted(y.unique())
        )

        print("\nConfusion Matrix:")
        print(cm)

        disp.plot(cmap="Blues", xticks_rotation=45)
        plt.title("Combined TF-IDF - Confusion Matrix") 
        plt.tight_layout()

        plt.savefig("combined_confusion_matrix.png", dpi=300)
        plt.show()
        
    results.append({
        "Method": name,
        "Accuracy": round(overall_accuracy * 100, 2),
        "Macro F1": round(macro_f1, 4),
        "Weighted F1": round(weighted_f1, 4)
    })


# Final comparison
print("\n========== FINAL COMPARISON ==========")

results_df = pd.DataFrame(results)

print(results_df.to_string(index=False))
