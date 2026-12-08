
from pathlib import Path
import json

import joblib
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix,
)
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.neighbors import KNeighborsClassifier


# ==================================================
# PATHS
# ==================================================

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"

# Always train using the manually uploaded dataset.
DATA_PATH = DATA_DIR / "active_dataset.csv"

MODEL_DIR = BASE_DIR / "models"

MODEL_DIR.mkdir(parents=True, exist_ok=True)


# ==================================================
# FEATURES
# ==================================================

TARGET = "disease"

FEATURES = [
    "fever",
    "cough",
    "rash",
    "headache",
    "vomiting",
    "fatigue",
    "sore_throat",
    "breathing_issue",
    "age",
    "gender",
    "temperature",
    "days_symptoms",
    "travel_history",
]

NUMERIC_FEATURES = [
    "fever",
    "cough",
    "rash",
    "headache",
    "vomiting",
    "fatigue",
    "sore_throat",
    "breathing_issue",
    "age",
    "temperature",
    "days_symptoms",
    "travel_history",
]

CATEGORICAL_FEATURES = ["gender"]


# ==================================================
# LOAD AND VALIDATE DATASET
# ==================================================

def load_dataset():

    if not DATA_PATH.exists():

        raise FileNotFoundError(
            f"No uploaded dataset found: {DATA_PATH}\n"
            "Please upload a CSV dataset through the application first."
        )

    print("\nLoading uploaded dataset...")

    df = pd.read_csv(DATA_PATH)

    # Remove completely empty rows and columns.
    df = df.dropna(how="all").dropna(axis=1, how="all")

    if df.empty:

        raise ValueError(
            "The uploaded dataset contains no records."
        )

    required_columns = FEATURES + [TARGET]

    missing_columns = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:

        raise ValueError(
            "The uploaded dataset is missing required columns: "
            + ", ".join(missing_columns)
        )

    # Use only the columns required by the model.
    df = df[required_columns].copy()

    # Target cannot contain missing values.
    if df[TARGET].isna().any():

        raise ValueError(
            "The disease target column contains missing values."
        )

    # Convert target labels to strings.
    df[TARGET] = df[TARGET].astype(str).str.strip()

    if (df[TARGET] == "").any():

        raise ValueError(
            "The disease target contains empty labels."
        )

    if df[TARGET].nunique() < 2:

        raise ValueError(
            "At least two disease classes are required."
        )

    # Validate numeric features.
    for column in NUMERIC_FEATURES:

        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    # Gender is categorical.
    df["gender"] = df["gender"].apply(
        lambda value: (
            str(value).strip()
            if pd.notna(value) and str(value).strip()
            else None
        )
    )

    # Reject datasets where a feature is entirely missing.
    completely_missing = [
        column
        for column in FEATURES
        if df[column].isna().all()
    ]

    if completely_missing:

        raise ValueError(
            "These features contain no usable values: "
            + ", ".join(completely_missing)
        )

    # Remove duplicate records.
    df = df.drop_duplicates()

    if df.empty:

        raise ValueError(
            "No records remain after removing duplicates."
        )

    print("\nUploaded dataset loaded successfully.")

    print("Dataset shape:", df.shape)

    print("\nDisease distribution:")
    print(df[TARGET].value_counts())

    return df


# ==================================================
# TRAIN / TEST SPLIT
# ==================================================

def split_dataset(X, y):

    class_counts = y.value_counts()

    if class_counts.min() < 2:

        raise ValueError(
            "Each disease class must have at least "
            "two records for stratified training."
        )

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y,
    )

    return X_train, X_test, y_train, y_test


# ==================================================
# PREPROCESSING
# ==================================================

def create_preprocessor():

    numeric_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])

    categorical_pipeline = Pipeline([
        (
            "imputer",
            SimpleImputer(strategy="most_frequent")
        ),
        (
            "encoder",
            OneHotEncoder(handle_unknown="ignore")
        ),
    ])

    return ColumnTransformer([
        (
            "numeric",
            numeric_pipeline,
            NUMERIC_FEATURES
        ),
        (
            "categorical",
            categorical_pipeline,
            CATEGORICAL_FEATURES
        ),
    ])


# ==================================================
# CLASSIFICATION MODELS
# ==================================================

def create_models():

    return {
        "Logistic Regression": LogisticRegression(
            max_iter=2000,
            class_weight="balanced",
            random_state=42,
        ),

        "Decision Tree": DecisionTreeClassifier(
            class_weight="balanced",
            random_state=42,
        ),

        "Random Forest": RandomForestClassifier(
            n_estimators=200,
            class_weight="balanced",
            random_state=42,
            n_jobs=-1,
        ),

        "K-Nearest Neighbors": KNeighborsClassifier(
            n_neighbors=5,
        ),
    }


# ==================================================
# TRAIN AND EVALUATE MODELS
# ==================================================

def train_models(X_train, X_test, y_train, y_test):

    results = []

    trained_models = {}

    for name, classifier in create_models().items():

        print(f"\nTraining {name}...")

        pipeline = Pipeline([
            ("preprocessor", create_preprocessor()),
            ("classifier", classifier),
        ])

        pipeline.fit(X_train, y_train)

        predictions = pipeline.predict(X_test)

        metrics = {
            "model": name,

            "accuracy": accuracy_score(
                y_test,
                predictions
            ),

            "precision_macro": precision_score(
                y_test,
                predictions,
                average="macro",
                zero_division=0
            ),

            "recall_macro": recall_score(
                y_test,
                predictions,
                average="macro",
                zero_division=0
            ),

            "f1_macro": f1_score(
                y_test,
                predictions,
                average="macro",
                zero_division=0
            ),
        }

        results.append(metrics)

        trained_models[name] = pipeline

        print("\nMetrics:")
        print(json.dumps(metrics, indent=2))

        print("\nClassification report:")

        print(
            classification_report(
                y_test,
                predictions,
                zero_division=0,
            )
        )

        print("\nConfusion matrix:")

        print(
            confusion_matrix(
                y_test,
                predictions,
                labels=sorted(y_train.unique())
            )
        )

    return results, trained_models


# ==================================================
# SAVE MODEL RESULTS
# ==================================================

def save_model_results(
    results,
    trained_models,
    y,
):

    results_df = pd.DataFrame(results)

    results_df = results_df.sort_values(
        by="f1_macro",
        ascending=False,
    )

    # Save model comparison.
    results_path = MODEL_DIR / "model_comparison.csv"

    results_df.to_csv(
        results_path,
        index=False
    )

    # Select the model with the highest macro F1 score.
    best_name = results_df.iloc[0]["model"]

    best_model = trained_models[best_name]

    model_path = MODEL_DIR / "best_model.joblib"

    joblib.dump(
        best_model,
        model_path,
    )

    # Save metadata.
    metadata = {
        "model_name": best_name,
        "target": TARGET,
        "features": FEATURES,
        "classes": sorted(y.unique()),
        "selection_metric": "macro_f1",
        "test_size": 0.20,
        "random_state": 42,
        "training_dataset": DATA_PATH.name,
        "training_records": int(len(y)),
    }

    metadata_path = MODEL_DIR / "model_metadata.json"

    with open(
        metadata_path,
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            metadata,
            file,
            indent=2
        )

    print("\n======================================")
    print("MODEL TRAINING COMPLETED")
    print("======================================")

    print("\nModel comparison:")
    print(results_df.to_string(index=False))

    print(f"\nSelected model: {best_name}")

    print(f"Comparison saved to: {results_path}")

    print(f"Model saved to: {model_path}")

    print(f"Metadata saved to: {metadata_path}")


# ==================================================
# MAIN
# ==================================================

def main():

    print("\n======================================")
    print("MOBILE CLINIC - MACHINE LEARNING")
    print("======================================")

    # 1. Load manually uploaded dataset.
    df = load_dataset()

    # 2. Separate features and target.
    X = df[FEATURES]

    y = df[TARGET]

    # 3. Split dataset.
    X_train, X_test, y_train, y_test = split_dataset(
        X,
        y
    )

    print("\nTraining records:", len(X_train))
    print("Testing records:", len(X_test))

    # 4. Train and evaluate models.
    results, trained_models = train_models(
        X_train,
        X_test,
        y_train,
        y_test
    )

    # 5. Save the best model.
    save_model_results(
        results,
        trained_models,
        y
    )


if __name__ == "__main__":

    main()
