"""Erzeugt simulierte Vibrationsdaten für die Klassifikationsaufgabe."""

from pathlib import Path

import numpy as np
import pandas as pd


def create_normal_signal(number_of_points: int) -> np.ndarray:
    """Erzeugt eine normale Vibrationszeitreihe."""
    time = np.linspace(0, 1, number_of_points)

    signal = (
        0.20 * np.sin(2 * np.pi * 20 * time)
        + 0.05 * np.random.normal(size=number_of_points)
    )

    return signal


def create_cracked_signal(number_of_points: int) -> np.ndarray:
    """Erzeugt eine auffälligere Vibrationszeitreihe für gerissene Flaschen."""
    time = np.linspace(0, 1, number_of_points)

    signal = (
        0.35 * np.sin(2 * np.pi * 20 * time)
        + 0.15 * np.sin(2 * np.pi * 75 * time)
        + 0.12 * np.random.normal(size=number_of_points)
    )

    # Einzelne Peaks/Stöße hinzufügen
    number_of_spikes = np.random.randint(3, 8)

    for _ in range(number_of_spikes):
        index = np.random.randint(0, number_of_points)
        signal[index] += np.random.uniform(0.6, 1.2)

    return signal


def main() -> None:
    """Erzeugt eine CSV-Datei mit simulierten Vibrationsdaten."""

    np.random.seed(42)

    output_path = Path("data/test_data/fake_classification_data.csv")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    number_of_bottles = 200
    number_of_points = 500

    rows = []

    for bottle_id in range(1, number_of_bottles + 1):
        is_cracked = np.random.choice([0, 1], p=[0.7, 0.3])

        if is_cracked:
            signal = create_cracked_signal(number_of_points)
        else:
            signal = create_normal_signal(number_of_points)

        row = {
            "bottle_id": bottle_id,
            "is_cracked": is_cracked,
        }

        for i, value in enumerate(signal):
            row[f"v_{i:03d}"] = round(value, 6)

        rows.append(row)

    dataframe = pd.DataFrame(rows)
    dataframe.to_csv(output_path, index=False)

    print(f"Klassifikationsdaten gespeichert unter: {output_path}")
    print(dataframe.head())
    print()
    print("Anzahl normal/gerissen:")
    print(dataframe["is_cracked"].value_counts())


if __name__ == "__main__":
    main()