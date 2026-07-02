import csv
import json
from datetime import datetime, timezone
from pathlib import Path

import paho.mqtt.client as mqtt
from tinydb import TinyDB

"""MQTT-Logger zum Speichern von Sensordaten in CSV und TinyDB."""

def load_config(path: str = "config.json") -> dict:
    """Lädt die Konfiguration aus einer JSON-Datei."""
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def try_parse_number(payload: str):
    """
    Versucht, den Payload als Zahl zu interpretieren.
    Falls es keine Zahl ist, wird None zurückgegeben.
    """
    try:
        value = float(payload)
        return value
    except ValueError:
        return None


def extract_measurement_name(topic: str) -> str:
    """
    Beispiel:
    aut/SoSe26/gruppe_test/weight      -> weight
    aut/SoSe26/gruppe_test/weight/$unit -> weight/$unit
    """
    parts = topic.split("/")
    if len(parts) >= 4:
        return "/".join(parts[3:])
    return topic


class MqttDataLogger:
    """Empfängt MQTT-Nachrichten und speichert sie in CSV und TinyDB."""

    def __init__(self, config: dict):
        self.config = config

        self.group = config["group"]
        self.base_topic = config["base_topic"]
        self.subscribe_topic = f"{self.base_topic}/{self.group}/#"

        self.csv_path = Path(config["csv_path"])
        self.tinydb_path = Path(config["tinydb_path"])

        self.csv_path.parent.mkdir(parents=True, exist_ok=True)
        self.tinydb_path.parent.mkdir(parents=True, exist_ok=True)

        self.db = TinyDB(self.tinydb_path)
        self.table = self.db.table("mqtt_messages")

        self._init_csv()

        self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        self.client.username_pw_set(
            username=config["username"],
            password=config["password"]
        )

        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message
        self.client.on_disconnect = self.on_disconnect

    def _init_csv(self):
        """
        Erstellt die CSV-Datei mit Header, falls sie noch nicht existiert.
        """
        if not self.csv_path.exists():
            with open(self.csv_path, "w", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)
                writer.writerow([
                    "timestamp",
                    "unix_ms",
                    "topic",
                    "measurement",
                    "payload_raw",
                    "value",
                    "is_numeric",
                    "qos",
                    "retain"
                ])

    def on_connect(self, client, userdata, flags, reason_code, properties):
        print(f"Verbunden mit MQTT-Broker. Status: {reason_code}")
        print(f"Subscribe auf Topic: {self.subscribe_topic}")
        client.subscribe(self.subscribe_topic)

    def on_disconnect(self, client, userdata, disconnect_flags, reason_code, properties):
        print(f"Verbindung getrennt. Status: {reason_code}")

    def on_message(self, client, userdata, msg):
        timestamp = datetime.now(timezone.utc)
        timestamp_iso = timestamp.isoformat()
        unix_ms = int(timestamp.timestamp() * 1000)

        topic = msg.topic
        payload_raw = msg.payload.decode("utf-8", errors="replace")
        value = try_parse_number(payload_raw)
        is_numeric = value is not None
        measurement = extract_measurement_name(topic)

        record = {
            "timestamp": timestamp_iso,
            "unix_ms": unix_ms,
            "topic": topic,
            "measurement": measurement,
            "payload_raw": payload_raw,
            "value": value,
            "is_numeric": is_numeric,
            "qos": msg.qos,
            "retain": msg.retain
        }

        self.table.insert(record)

        with open(self.csv_path, "a", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow([
                record["timestamp"],
                record["unix_ms"],
                record["topic"],
                record["measurement"],
                record["payload_raw"],
                record["value"],
                record["is_numeric"],
                record["qos"],
                record["retain"]
            ])

        print(f"{timestamp_iso} | {topic} | {payload_raw}")

    def run(self):
        print("Starte MQTT Logger...")
        print(f"Broker: {self.config['broker']}:{self.config['port']}")
        print(f"Gruppe: {self.group}")

        self.client.connect(
            self.config["broker"],
            self.config["port"],
            keepalive=60
        )

        self.client.loop_forever()


if __name__ == "__main__":
    config = load_config()
    logger = MqttDataLogger(config)
    logger.run()