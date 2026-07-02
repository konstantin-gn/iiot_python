"""Sendet simulierte Flaschendaten per MQTT für den Regressionsteil."""

import json
import random
import time

import paho.mqtt.client as mqtt


def load_config(path: str = "config.json") -> dict:
    """Lädt die MQTT-Konfiguration."""
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def publish_units(client: mqtt.Client, group_topic: str) -> None:
    """Sendet die Einheiten einmalig als retained Messages."""
    units = {
        "bottle_id/$unit": "-",
        "fill_1/$unit": "g",
        "fill_2/$unit": "g",
        "fill_3/$unit": "g",
        "temperature/$unit": "degC",
        "vibration_rms/$unit": "m/s2",
        "end_weight/$unit": "g",
    }

    for measurement, unit in units.items():
        client.publish(f"{group_topic}/{measurement}", unit, retain=True)


def main() -> None:
    """Startet den Fake-Publisher für Regressionsdaten."""
    config = load_config()

    broker = config["broker"]
    port = config["port"]
    username = config["username"]
    password = config["password"]
    base_topic = config["base_topic"]
    group = config["group"]

    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.username_pw_set(username=username, password=password)
    client.connect(broker, port, keepalive=60)
    client.loop_start()

    group_topic = f"{base_topic}/{group}"

    client.publish(f"{group_topic}/$groupsname", group, retain=True)
    client.publish(f"{group_topic}/names", "Gneuss, Muster", retain=True)
    publish_units(client, group_topic)

    bottle_id = 1

    print("Fake-Regressionspublisher läuft. Beenden mit STRG+C.")

    try:
        while True:
            fill_1 = random.gauss(40.0, 1.5)
            fill_2 = random.gauss(42.0, 1.2)
            fill_3 = random.gauss(39.0, 1.0)
            temperature = random.gauss(25.0, 0.8)
            vibration_rms = random.gauss(0.5, 0.08)
            empty_bottle_weight = random.gauss(5.0, 0.3)
            noise = random.gauss(0.0, 0.8)

            end_weight = (
                empty_bottle_weight
                + fill_1
                + fill_2
                + fill_3
                + 0.15 * temperature
                + 2.0 * vibration_rms
                + noise
            )

            # Wichtig: bottle_id wird zuerst gesendet.
            values = {
                "bottle_id": bottle_id,
                "fill_1": round(fill_1, 3),
                "fill_2": round(fill_2, 3),
                "fill_3": round(fill_3, 3),
                "temperature": round(temperature, 3),
                "vibration_rms": round(vibration_rms, 3),
                "end_weight": round(end_weight, 3),
            }

            for measurement, value in values.items():
                client.publish(
                    f"{group_topic}/{measurement}",
                    str(value),
                    retain=True,
                )

            print(
                f"Flasche {bottle_id}: "
                f"fill_1={fill_1:.2f}, fill_2={fill_2:.2f}, "
                f"fill_3={fill_3:.2f}, end_weight={end_weight:.2f}"
            )

            bottle_id += 1
            time.sleep(10)

    except KeyboardInterrupt:
        print("Fake-Regressionspublisher beendet.")

    finally:
        client.loop_stop()
        client.disconnect()


if __name__ == "__main__":
    main()