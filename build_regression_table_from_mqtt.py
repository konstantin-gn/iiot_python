"""Erstellt aus MQTT-Zeitreihendaten eine Flaschentabelle für Regression."""

from pathlib import Path

import pandas as pd


MQTT_COLUMNS = [
    "timestamp",
    "unix_ms",
    "topic",
    "measurement",
    "payload_raw",
    "value",
    "is_numeric",
    "qos",
    "retain",
]

REQUIRED_COLUMNS = [
    "bottle_id",
    "fill_1",
    "fill_2",
    "fill_3",
    "temperature",
    "vibration_rms",
    "end_weight",
]


def extract_measurement_from_topic(topic: str) -> str:
    """Extrahiert den Messnamen aus dem MQTT-Topic."""
    parts = str(topic).split("/")

    if len(parts) >= 5 and parts[-1] == "$unit":
        return f"{parts[-2]}/$unit"

    if len(parts) >= 4:
        return parts[-1]

    return str(topic)


def read_mqtt_csv(input_path: Path) -> pd.DataFrame:
    """
    Liest MQTT-CSV robust ein.

    Funktioniert mit:
    - CSV mit Header
    - CSV ohne Header
    """
    dataframe = pd.read_csv(input_path)

    expected_columns = set(MQTT_COLUMNS)

    if expected_columns.issubset(set(dataframe.columns)):
        return dataframe

    print("CSV hat keinen gültigen Header. Datei wird ohne Header neu eingelesen.")
    dataframe = pd.read_csv(input_path, header=None, names=MQTT_COLUMNS)

    return dataframe


def build_table(input_path: Path, output_path: Path) -> pd.DataFrame:
    """Baut aus einzelnen MQTT-Nachrichten eine Regressions-Tabelle."""

    dataframe = read_mqtt_csv(input_path)

    print("Gefundene CSV-Spalten:")
    print(list(dataframe.columns))
    print()

    if "measurement" not in dataframe.columns:
        dataframe["measurement"] = dataframe["topic"].apply(extract_measurement_from_topic)

    dataframe["numeric_value"] = pd.to_numeric(dataframe["value"], errors="coerce")
    dataframe = dataframe.dropna(subset=["numeric_value"]).copy()

    # Retained Startwerte ignorieren, damit alte Broker-Werte nicht als neue Flasche zählen.
    if "retain" in dataframe.columns:
        retained_mask = dataframe["retain"].astype(str).str.lower().isin(["true", "1"])
        dataframe = dataframe[~retained_mask].copy()

    if "timestamp" in dataframe.columns:
        dataframe["timestamp"] = pd.to_datetime(dataframe["timestamp"], errors="coerce")
        dataframe = dataframe.sort_values("timestamp")

    dataframe = dataframe[dataframe["measurement"].isin(REQUIRED_COLUMNS)].copy()

    print("Gefundene relevante Messwerte:")
    print(dataframe["measurement"].value_counts())
    print()

    rows = []
    current_row = {}

    for _, row in dataframe.iterrows():
        measurement = row["measurement"]
        value = row["numeric_value"]

        if measurement == "bottle_id":
            if current_row:
                rows.append(current_row)

            current_row = {
                "bottle_id": int(value),
            }

        else:
            if current_row:
                current_row[measurement] = float(value)

    if current_row:
        rows.append(current_row)

    result = pd.DataFrame(rows)

    if result.empty:
        result = pd.DataFrame(columns=REQUIRED_COLUMNS)
    else:
        result = result.dropna(subset=REQUIRED_COLUMNS)
        result = result[REQUIRED_COLUMNS]

    output_path.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(output_path, index=False)

    return result


def main() -> None:
    """Startet die Umwandlung."""
    input_path = Path("data/mqtt_data.csv")
    output_path = Path("data/regression_table_from_mqtt.csv")

    result = build_table(input_path, output_path)

    print()
    print("Regressions-Tabelle erstellt.")
    print(f"Gespeichert unter: {output_path}")
    print()
    print(result.head())
    print()
    print(f"Anzahl vollständiger Flaschen: {len(result)}")


if __name__ == "__main__":
    main()