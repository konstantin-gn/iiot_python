"""Erzeugt simulierte Flaschendaten für das Regressionsmodell."""

from pathlib import Path

import numpy as np
import pandas as pd


def main():
    """Erzeugt eine CSV-Datei mit Fake-Produktionsdaten."""

    np.random.seed(42)

    output_path = Path("data/test_data/fake_regression_data.csv")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    number_of_bottles = 120

    bottle_id = np.arange(1, number_of_bottles + 1)

    fill_1 = np.random.normal(loc=40.0, scale=1.5, size=number_of_bottles)
    fill_2 = np.random.normal(loc=42.0, scale=1.2, size=number_of_bottles)
    fill_3 = np.random.normal(loc=39.0, scale=1.0, size=number_of_bottles)

    temperature = np.random.normal(loc=25.0, scale=0.8, size=number_of_bottles)
    vibration_rms = np.random.normal(loc=0.5, scale=0.08, size=number_of_bottles)

    empty_bottle_weight = np.random.normal(loc=5.0, scale=0.3, size=number_of_bottles)
    noise = np.random.normal(loc=0.0, scale=0.8, size=number_of_bottles)

    # Zielgröße: Endgewicht der Flasche
    end_weight = (
        empty_bottle_weight
        + fill_1
        + fill_2
        + fill_3
        + 0.15 * temperature
        + 2.0 * vibration_rms
        + noise
    )

    data = pd.DataFrame(
        {
            "bottle_id": bottle_id,
            "fill_1": fill_1.round(3),
            "fill_2": fill_2.round(3),
            "fill_3": fill_3.round(3),
            "temperature": temperature.round(3),
            "vibration_rms": vibration_rms.round(3),
            "end_weight": end_weight.round(3),
        }
    )

    data.to_csv(output_path, index=False)

    print(f"Fake-Regressionsdaten gespeichert unter: {output_path}")
    print(data.head())


if __name__ == "__main__":
    main()