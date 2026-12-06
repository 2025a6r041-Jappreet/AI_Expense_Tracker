
import joblib
import re
import os


# Load the trained ML model
MODEL_PATH = "models/expense_model_tuned.pkl"

model = joblib.load(MODEL_PATH)


def normalize_description(description):
    """Clean and normalize expense description."""

    description = str(description).lower().strip()

    # Remove transaction IDs
    description = re.sub(
        r"\btxn_\d+\b",
        "",
        description
    )

    # Remove extra spaces
    description = re.sub(
        r"\s+",
        " ",
        description
    ).strip()

    return description


def predict_category(description):
    """Predict the expense category."""

    cleaned_description = normalize_description(
        description
    )

    prediction = model.predict([cleaned_description])

    return prediction[0]
