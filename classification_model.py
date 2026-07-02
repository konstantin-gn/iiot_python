"""Trainiert ein Klassifikationsmodell zur Erkennung beschädigter Flaschen."""

from itertools import combinations
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import ConfusionMatrixDisplay, confusion_matrix, f1_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline


def calculate_features(dataframe: pd.DataFrame) -> pd.DataFrame:
    """Berechnet statistische Merkmale aus den 500 Vibrationsmesspunkten."""

    vibration_columns = [column for column in dataframe.columns if column.startswith("v_")]

    vibration_data = dataframe[vibration_columns].to_numpy()

    features = pd.DataFrame()
    features["bottle_id"] = dataframe["bottle_id"]
    features["is_cracked"] = dataframe["is_cracked"]

    features["rms"] = np.sqrt(np.mean(vibration_data ** 2, axis=1))
    features["mean"] = np.mean(vibration_data, axis=1)
    features["std"] = np.std(vibration_data, axis=1)
    features["min"] = np.min(vibration_data, axis=1)
    features["max"] = np.max(vibration_data, axis=1)
    features["range"] = features["max"] - features["min"]
    features["median"] = np.median(vibration_data, axis=1)

    return features


def train_and_evaluate(dataframe: pd.DataFrame, features: list[str]) -> dict:
    """Trainiert ein Modell und berechnet den F1-Score."""

    x = dataframe[features]
    y = dataframe["is_cracked"]

    x_train, x_test, y_train, y_test = train_test_split(
        x,
        y,
        test_size=0.25,
        random_state=42,
        stratify=y,
    )

    model = Pipeline(
        [
            ("scaler", StandardScaler()),
            ("classifier", LogisticRegression(max_iter=1000)),
        ]
    )

    model.fit(x_train, y_train)
    y_pred = model.predict(x_test)

    f1 = f1_score(y_test, y_pred)

    return {
        "features": " + ".join(features),
        "number_of_features": len(features),
        "f1_score": round(f1, 4),
    }


def save_confusion_matrix(dataframe: pd.DataFrame, features: list[str], output_path: Path) -> None:
    """Trainiert das beste Modell erneut und speichert die Confusion Matrix."""

    x = dataframe[features]
    y = dataframe["is_cracked"]

    x_train, x_test, y_train, y_test = train_test_split(
        x,
        y,
        test_size=0.25,
        random_state=42,
        stratify=y,
    )

    model = Pipeline(
        [
            ("scaler", StandardScaler()),
            ("classifier", LogisticRegression(max_iter=1000)),
        ]
    )

    model.fit(x_train, y_train)
    y_pred = model.predict(x_test)

    matrix = confusion_matrix(y_test, y_pred)

    display = ConfusionMatrixDisplay(
        confusion_matrix=matrix,
        display_labels=["normal", "cracked"],
    )

    display.plot()
    plt.title("Confusion Matrix - Klassifikation")
    plt.tight_layout()

    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=150)
    plt.show()


def main() -> None:
    """Startet Training, Auswertung und Speicherung der Ergebnisse."""

    group_name = "gruppe_test"

    input_path = Path("data/test_data/fake_classification_data.csv")
    features_output_path = Path("data/classification_features.csv")
    results_output_path = Path(f"data/classification_results_{group_name}.csv")
    confusion_matrix_path = Path("data/confusion_matrix_classification.png")

    raw_dataframe = pd.read_csv(input_path)

    feature_dataframe = calculate_features(raw_dataframe)
    feature_dataframe.to_csv(features_output_path, index=False)

    all_features = [
        "rms",
        "mean",
        "std",
        "min",
        "max",
        "range",
        "median",
    ]

    results = []

    # Einzelne Features testen
    for feature in all_features:
        results.append(train_and_evaluate(feature_dataframe, [feature]))

    # Alle 2er-Kombinationen testen
    for feature_pair in combinations(all_features, 2):
        results.append(train_and_evaluate(feature_dataframe, list(feature_pair)))

    # Alle Features zusammen testen
    results.append(train_and_evaluate(feature_dataframe, all_features))

    results_dataframe = pd.DataFrame(results)
    results_dataframe = results_dataframe.sort_values(by="f1_score", ascending=False)

    results_output_path.parent.mkdir(parents=True, exist_ok=True)
    results_dataframe.to_csv(results_output_path, index=False)

    best_features = results_dataframe.iloc[0]["features"].split(" + ")

    save_confusion_matrix(
        dataframe=feature_dataframe,
        features=best_features,
        output_path=confusion_matrix_path,
    )

    print("Klassifikation abgeschlossen.")
    print(f"Feature-Tabelle gespeichert unter: {features_output_path}")
    print(f"Ergebnisse gespeichert unter: {results_output_path}")
    print(f"Confusion Matrix gespeichert unter: {confusion_matrix_path}")
    print()
    print("Beste Feature-Kombination:")
    print(results_dataframe.head(1))
    print()
    print("Alle Ergebnisse:")
    print(results_dataframe)


if __name__ == "__main__":
    main()
    