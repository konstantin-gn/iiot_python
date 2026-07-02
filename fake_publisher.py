import json
import random
import time

import paho.mqtt.client as mqtt


def load_config(path: str = "config.json") -> dict:
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def main():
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

    # Einmalige retained Metadaten, wie es später die SPS machen soll
    client.publish(f"{group_topic}/$groupsname", group, retain=True)
    client.publish(f"{group_topic}/names", "Gneuss, Muster", retain=True)

    client.publish(f"{group_topic}/weight/$unit", "g", retain=True)
    client.publish(f"{group_topic}/temperature/$unit", "degC", retain=True)
    client.publish(f"{group_topic}/vibration/$unit", "m/s2", retain=True)

    print("Fake-Publisher läuft. Beenden mit STRG+C.")

    try:
        while True:
            weight = 120.0 + random.uniform(-3.0, 3.0)
            temperature = 25.0 + random.uniform(-1.5, 1.5)
            vibration = 0.5 + random.uniform(-0.2, 0.2)

            client.publish(f"{group_topic}/weight", f"{weight:.2f}", retain=True)
            client.publish(f"{group_topic}/temperature", f"{temperature:.2f}", retain=True)
            client.publish(f"{group_topic}/vibration", f"{vibration:.3f}", retain=True)

            print(f"Gesendet: weight={weight:.2f}, temperature={temperature:.2f}, vibration={vibration:.3f}")

            time.sleep(10)

    except KeyboardInterrupt:
        print("Fake-Publisher beendet.")

    finally:
        client.loop_stop()
        client.disconnect()


if __name__ == "__main__":
    main()