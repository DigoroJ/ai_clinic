
from pathlib import Path
from io import BytesIO
import json
import os

import joblib
import pandas as pd
from flask import Flask, jsonify, request


# ==================================================
# CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"

# Original training dataset. Retained for model training,
# but NOT automatically loaded by the EDA page.
DATA_PATH = DATA_DIR / "disease_dataset_1000.csv"

# Uploaded dataset becomes the active EDA dataset.
ACTIVE_DATA_PATH = DATA_DIR / "active_dataset.csv"
ACTIVE_METADATA_PATH = DATA_DIR / "active_dataset_metadata.json"

MODEL_DIR = BASE_DIR / "models"
MODEL_PATH = MODEL_DIR / "best_model.joblib"
METADATA_PATH = MODEL_DIR / "model_metadata.json"

MAX_FILE_SIZE = 20 * 1024 * 1024

DATA_DIR.mkdir(parents=True, exist_ok=True)

app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = MAX_FILE_SIZE


# ==================================================
# MODEL FEATURES
# ==================================================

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


# ==================================================
# ERROR HANDLING
# ==================================================

@app.errorhandler(413)
def file_too_large(error):
    return jsonify({
        "success": False,
        "message": "CSV file must be 20 MB or smaller."
    }), 413


# ==================================================
# HEALTH CHECK
# ==================================================

@app.get("/health")
def health():
    return jsonify({
        "success": True,
        "status": "ok",
        "service": "Mobile Clinic ML API"
    })


# ==================================================
# DATASET ANALYSIS
# ==================================================

def analyse_dataframe(df, dataset_name):

    # Remove completely empty rows and columns.
    df = df.dropna(how="all").dropna(axis=1, how="all")

    if df.empty or len(df.columns) == 0:
        raise ValueError(
            "The dataset contains no usable data."
        )

    missing = df.isna().sum()

    columns = [
        {
            "name": str(column),
            "dataType": str(df[column].dtype),
            "missingValues": int(missing[column]),
            "uniqueValues": int(
                df[column].nunique(dropna=True)
            ),
        }
        for column in df.columns
    ]

    # Prepare first 10 records for preview.
    preview_df = df.head(10).astype(object)
    preview_df = preview_df.where(
        preview_df.notna(), None
    )

    return {
        "datasetName": dataset_name,

        "stats": {
            "records": int(len(df)),
            "features": int(len(df.columns)),
            "missingValues": int(missing.sum()),
            "duplicates": int(df.duplicated().sum()),
        },

        "columns": columns,

        "missingByColumn": {
            str(column): int(missing[column])
            for column in df.columns
        },

        "preview": preview_df.to_dict(
            orient="records"
        ),
    }


# ==================================================
# CSV READER
# ==================================================

def read_csv_file(file_bytes):

    if not file_bytes:
        raise ValueError("The CSV file is empty.")

    try:
        df = pd.read_csv(BytesIO(file_bytes))

    except pd.errors.EmptyDataError as exc:
        raise ValueError(
            "The CSV file is empty."
        ) from exc

    except pd.errors.ParserError as exc:
        raise ValueError(
            "Unable to read the CSV. Check its format."
        ) from exc

    except UnicodeDecodeError as exc:
        raise ValueError(
            "Unable to read the CSV encoding."
        ) from exc

    if len(df.columns) == 0:
        raise ValueError(
            "The CSV does not contain any columns."
        )

    return df


# ==================================================
# ACTIVE DATASET MANAGEMENT
# ==================================================

def get_active_dataset_name():

    if not ACTIVE_METADATA_PATH.exists():
        return ACTIVE_DATA_PATH.name

    try:
        with open(
            ACTIVE_METADATA_PATH,
            "r",
            encoding="utf-8"
        ) as file:

            metadata = json.load(file)

        return metadata.get(
            "filename",
            ACTIVE_DATA_PATH.name
        )

    except (OSError, json.JSONDecodeError):
        return ACTIVE_DATA_PATH.name


def save_active_dataset(file_bytes, filename):

    # Write to temporary files first.
    temporary_data_path = (
        DATA_DIR / "active_dataset.tmp"
    )

    temporary_metadata_path = (
        DATA_DIR / "active_dataset_metadata.tmp"
    )

    metadata = {
        "filename": filename
    }

    try:
        temporary_data_path.write_bytes(file_bytes)

        temporary_metadata_path.write_text(
            json.dumps(metadata),
            encoding="utf-8"
        )

        # Replace the active dataset after successful writes.
        temporary_data_path.replace(
            ACTIVE_DATA_PATH
        )

        temporary_metadata_path.replace(
            ACTIVE_METADATA_PATH
        )

    finally:
        # Clean up temporary files if an operation failed.
        if temporary_data_path.exists():
            temporary_data_path.unlink()

        if temporary_metadata_path.exists():
            temporary_metadata_path.unlink()


# ==================================================
# GET CURRENT DATASET EDA
# ==================================================

@app.get("/dataset/eda/current")
def analyse_current_dataset():

    # Do not load the pre-loaded dataset automatically.
    if not ACTIVE_DATA_PATH.exists():

        return jsonify({
            "success": False,
            "message": (
                "No dataset has been uploaded yet. "
                "Please upload a CSV dataset."
            )
        }), 404

    try:
        df = pd.read_csv(ACTIVE_DATA_PATH)

        dataset_name = get_active_dataset_name()

        result = analyse_dataframe(
            df,
            dataset_name
        )

        return jsonify({
            "success": True,
            "message": "Dataset analysis retrieved successfully.",
            "data": result
        }), 200

    except Exception:

        app.logger.exception(
            "Active dataset analysis failed."
        )

        return jsonify({
            "success": False,
            "message": (
                "Could not analyse the active dataset."
            )
        }), 500


# ==================================================
# UPLOAD DATASET
# ==================================================

@app.post("/dataset/eda")
def upload_dataset():

    uploaded_file = request.files.get("file")

    if uploaded_file is None or not uploaded_file.filename:

        return jsonify({
            "success": False,
            "message": "Please select a CSV file."
        }), 400

    # Extract filename without allowing directory paths.
    filename = Path(
        uploaded_file.filename
    ).name

    if not filename.lower().endswith(".csv"):

        return jsonify({
            "success": False,
            "message": "Only CSV files are supported."
        }), 400

    try:
        file_bytes = uploaded_file.read()

        if not file_bytes:

            return jsonify({
                "success": False,
                "message": "The selected CSV file is empty."
            }), 400

        # Read and validate the uploaded CSV.
        df = read_csv_file(file_bytes)

        # Analyse before replacing the active dataset.
        result = analyse_dataframe(
            df,
            filename
        )

        # Save the validated dataset.
        save_active_dataset(
            file_bytes,
            filename
        )

        return jsonify({
            "success": True,
            "message": (
                "Dataset uploaded and analysed successfully."
            ),
            "data": result
        }), 200

    except ValueError as exc:

        return jsonify({
            "success": False,
            "message": str(exc)
        }), 400

    except Exception:

        app.logger.exception(
            "Dataset upload failed."
        )

        return jsonify({
            "success": False,
            "message": (
                "Could not upload and process the dataset."
            )
        }), 500


# ==================================================
# MODEL LOADING
# ==================================================

def load_model():

    if not MODEL_PATH.exists():

        raise FileNotFoundError(
            "Trained model not found. "
            "Run train_model.py first."
        )

    if not METADATA_PATH.exists():

        raise FileNotFoundError(
            "Model metadata not found. "
            "Run train_model.py first."
        )

    model = joblib.load(MODEL_PATH)

    with open(
        METADATA_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        metadata = json.load(file)

    return model, metadata


# ==================================================
# MODEL PREDICTION
# ==================================================

@app.post("/predict")
def predict_disease():

    payload = request.get_json(silent=True)

    if not isinstance(payload, dict):

        return jsonify({
            "error": (
                "Send a JSON object containing patient features."
            )
        }), 400

    missing = [
        feature
        for feature in FEATURES
        if feature not in payload
    ]

    if missing:

        return jsonify({
            "error": "Missing required features.",
            "missingFeatures": missing,
        }), 400

    row = {
        feature: payload[feature]
        for feature in FEATURES
    }

    # Validate numerical inputs.
    for feature in NUMERIC_FEATURES:

        value = row[feature]

        if isinstance(value, bool) or not isinstance(
            value, (int, float)
        ):

            return jsonify({
                "error": f"{feature} must be a number."
            }), 400

        if not pd.notna(value):

            return jsonify({
                "error": (
                    f"{feature} must be a finite number."
                )
            }), 400

    # Validate binary features.
    for feature in [
        "fever",
        "cough",
        "rash",
        "headache",
        "vomiting",
        "fatigue",
        "sore_throat",
        "breathing_issue",
        "travel_history",
    ]:

        if row[feature] not in (0, 1):

            return jsonify({
                "error": f"{feature} must be 0 or 1."
            }), 400

    if row["age"] < 0 or row["days_symptoms"] < 0:

        return jsonify({
            "error": (
                "Age and days_symptoms cannot be negative."
            )
        }), 400

    if row["temperature"] < 25 or row["temperature"] > 45:

        return jsonify({
            "error": (
                "Temperature must be in Celsius and within 25–45."
            )
        }), 400

    if (
        not isinstance(row["gender"], str)
        or not row["gender"].strip()
    ):

        return jsonify({
            "error": "gender must be a non-empty string."
        }), 400

    try:
        model, metadata = load_model()

        input_df = pd.DataFrame(
            [
                {
                    feature: row[feature]
                    for feature in FEATURES
                }
            ],
            columns=FEATURES,
        )

        prediction = str(
            model.predict(input_df)[0]
        )

        response = {
            "prediction": prediction,
            "model": metadata.get(
                "model_name",
                "Unknown"
            ),
            "disclaimer": (
                "This experimental model is not a diagnosis. "
                "It must not replace assessment by a qualified clinician."
            ),
        }

        # Include probabilities if the model supports them.
        if hasattr(model, "predict_proba"):

            probabilities = model.predict_proba(
                input_df
            )[0]

            response["probabilities"] = {
                str(label): round(
                    float(probability), 4
                )
                for label, probability in zip(
                    model.classes_,
                    probabilities
                )
            }

        return jsonify(response), 200

    except FileNotFoundError as exc:

        return jsonify({
            "error": str(exc)
        }), 503

    except Exception:

        app.logger.exception(
            "Prediction failed."
        )

        return jsonify({
            "error": (
                "The model could not process this prediction."
            )
        }), 500


# ==================================================
# START SERVER
# ==================================================

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5001)),
        debug=False
    )
