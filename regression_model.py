"""Trainiert lineare Regressionsmodelle zur Vorhersage des Endgewichts."""

from pathlib import Path

import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.model_selection import train_test_split


def train_and_evaluate(dataframe: pd.DataFrame, features: list[str], target: str) -> dict:
    """Trainiert ein lineares Regressionsmodell und berechnet MSE und R²."""

    x = dataframe[features]
    y = dataframe[target]

    x_train, x_test, y_train, y_test = train_test_split(
        x,
        y,
        test_size=0.25,
        random_state=42,
    )

    model = LinearRegression()
    model.fit(x_train, y_train)

    y_pred = model.predict(x_test)

    mse = mean_squared_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)

    return {
        "features": " + ".join(features),
        "number_of_features": len(features),
        "mse": round(mse, 4),
        "r2": round(r2, 4),
        "intercept": round(model.intercept_, 4),
        "coefficients": ", ".join(
            f"{feature}={coef:.4f}" for feature, coef in zip(features, model.coef_)
        ),
    }


def main():
    """Testet verschiedene Feature-Kombinationen und speichert die Ergebnisse."""

    group_name = "gruppe_test"

    input_path = Path("data/regression_table_from_mqtt.csv")
    output_path = Path(f"data/reg_{group_name}.csv")

    dataframe = pd.read_csv(input_path)

    target = "end_weight"

    available_features = [
        "fill_1",
        "fill_2",
        "fill_3",
        "temperature",
        "vibration_rms",
    ]

    results = []

    # Einzelne Features testen
    for feature in available_features:
        result = train_and_evaluate(dataframe, [feature], target)
        results.append(result)

    # Sinnvolle Kombinationen testen
    feature_combinations = [
        ["fill_1", "fill_2"],
        ["fill_1", "fill_2", "fill_3"],
        ["fill_1", "fill_2", "fill_3", "temperature"],
        ["fill_1", "fill_2", "fill_3", "vibration_rms"],
        ["fill_1", "fill_2", "fill_3", "temperature", "vibration_rms"],
    ]

    for features in feature_combinations:
        result = train_and_evaluate(dataframe, features, target)
        results.append(result)

    results_dataframe = pd.DataFrame(results)
    results_dataframe = results_dataframe.sort_values(by="r2", ascending=False)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    results_dataframe.to_csv(output_path, index=False)

    print("Regression abgeschlossen.")
    print(f"Ergebnisse gespeichert unter: {output_path}")
    print()
    print(results_dataframe)


if __name__ == "__main__":
    main()