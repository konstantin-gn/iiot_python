import json
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from tinydb import TinyDB, Query


def load_config(path: str = "config.json") -> dict:
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def main():
    config = load_config()

    db_path = Path(config["tinydb_path"])
    group = config["group"]
    base_topic = config["base_topic"]

    # Hier kannst du ändern, was geplottet werden soll:
    measurement_name = "fill_1"
    topic = f"{base_topic}/{group}/{measurement_name}"

    db = TinyDB(db_path)
    table = db.table("mqtt_messages")
    Message = Query()

    records = table.search(
        (Message.topic == topic) &
        (Message.is_numeric == True)
    )

    if not records:
        print(f"Keine numerischen Daten für Topic gefunden: {topic}")
        return

    df = pd.DataFrame(records)
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df = df.sort_values("timestamp")

    plt.figure()
    plt.plot(df["timestamp"], df["value"], marker="o")
    plt.xlabel("Zeit")
    plt.ylabel(measurement_name)
    plt.title(f"Zeitreihe: {measurement_name}")
    plt.grid(True)
    plt.xticks(rotation=45)
    plt.tight_layout()

    output_path = Path("data") / f"plot_{measurement_name}.png"
    plt.savefig(output_path, dpi=150)
    plt.show()

    print(f"Plot gespeichert unter: {output_path}")


if __name__ == "__main__":
    main()