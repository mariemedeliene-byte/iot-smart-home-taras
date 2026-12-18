#!/usr/bin/env python3
"""
Симулятор розумних пристроїв для практичної роботи 4.

Відносно версії з завдання виправлено: сумісність з paho-mqtt 1.x та 2.x,
обробку команд яскравості (<device>/brightness/set), публікацію початкового
стану датчиків, а також додано розумний димер кухні (завдання 8.1).
"""
import random
import threading
import time

import paho.mqtt.client as mqtt

LIGHTS = ["living_room_light", "bedroom_light", "kitchen_light"]


def make_client(client_id):
    """Створює MQTT-клієнт для paho-mqtt 1.x та 2.x."""
    if hasattr(mqtt, "CallbackAPIVersion"):
        return mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id)
    return mqtt.Client(client_id)


class SmartHomeSimulator:
    def __init__(self, broker_host="localhost", broker_port=1883, client=None):
        self.client = client if client is not None else make_client("smart_home_simulator")
        self.broker_host = broker_host
        self.broker_port = broker_port
        self.running = False
        self.devices_state = {
            "living_room_light": {"power": False, "brightness": 50},
            "bedroom_light": {"power": False, "brightness": 70},
            "kitchen_light": {"power": False, "brightness": 60},
            "kitchen_dimmer": {"power": False, "level": 50},
            "thermostat": {"current_temp": 21.0, "target_temp": 22.0, "heating": False},
            "motion_detector": {"motion": False, "battery": 95},
            "door_sensor": {"open": False, "battery": 88},
            "smart_socket": {"power": False, "consumption": 0},
        }

    # --- MQTT callbacks (підпис сумісний з paho 1.x і 2.x) ---
    def on_connect(self, client, userdata, flags, rc, properties=None):
        print(f"[+] Підключено до MQTT брокера (код: {rc})")
        client.subscribe("smarthome/+/set")
        client.subscribe("smarthome/+/+/set")

    def on_message(self, client, userdata, msg):
        topic_parts = msg.topic.split("/")
        device = topic_parts[1]
        # smarthome/<device>/set -> sub = ""; smarthome/<device>/<sub>/set -> sub = <sub>
        sub = topic_parts[2] if len(topic_parts) == 4 else ""
        command = msg.payload.decode()
        print(f"[>] Команда: {device}{'/' + sub if sub else ''} -> {command}")
        self.handle_command(device, command, sub)

    def handle_command(self, device, command, sub=""):
        """Обробка команд керування пристроями"""
        if device in LIGHTS:
            state = self.devices_state[device]
            if sub == "brightness" and command.isdigit():
                state["brightness"] = max(0, min(100, int(command)))
                self.publish_device_state(device)
            elif sub == "" and command in ["ON", "OFF"]:
                state["power"] = (command == "ON")
                self.publish_device_state(device)

        elif device == "kitchen_dimmer":
            state = self.devices_state[device]
            if sub == "level" and command.isdigit():
                state["level"] = max(0, min(100, int(command)))
                self.publish_device_state(device)
            elif sub == "" and command in ["ON", "OFF"]:
                state["power"] = (command == "ON")
                self.publish_device_state(device)

        elif device == "thermostat" and sub == "" and command.replace(".", "", 1).isdigit():
            self.devices_state["thermostat"]["target_temp"] = float(command)
            self.publish_device_state("thermostat")

        elif device == "smart_socket" and sub == "" and command in ["ON", "OFF"]:
            self.devices_state[device]["power"] = (command == "ON")
            if command == "OFF":
                self.devices_state[device]["consumption"] = 0
            self.publish_device_state(device)

    def connect(self):
        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message
        self.client.connect(self.broker_host, self.broker_port, 60)
        self.client.loop_start()
        self.running = True

    def publish_device_state(self, device):
        """Публікація стану пристрою"""
        state = self.devices_state[device]

        if device in LIGHTS:
            self.client.publish(f"smarthome/{device}/state", "ON" if state["power"] else "OFF")
            if state["power"]:
                self.client.publish(f"smarthome/{device}/brightness", state["brightness"])

        elif device == "kitchen_dimmer":
            self.client.publish("smarthome/kitchen_dimmer/state", "ON" if state["power"] else "OFF")
            self.client.publish("smarthome/kitchen_dimmer/level", state["level"])

        elif device == "thermostat":
            self.client.publish("smarthome/thermostat/current_temp", f"{state['current_temp']:.1f}")
            self.client.publish("smarthome/thermostat/target_temp", f"{state['target_temp']:.1f}")
            self.client.publish("smarthome/thermostat/heating", "ON" if state["heating"] else "OFF")

        elif device == "motion_detector":
            self.client.publish("smarthome/motion_detector/state", "ON" if state["motion"] else "OFF")

        elif device == "door_sensor":
            self.client.publish("smarthome/door_sensor/state", "OPEN" if state["open"] else "CLOSED")

        elif device == "smart_socket":
            self.client.publish("smarthome/smart_socket/state", "ON" if state["power"] else "OFF")
            if state["power"]:
                self.client.publish("smarthome/smart_socket/power", state["consumption"])

    def lighting_simulator(self):
        """Симуляція освітлення: невеликі коливання яскравості увімкнених ламп"""
        while self.running:
            for device in LIGHTS:
                if self.devices_state[device]["power"]:
                    current = self.devices_state[device]["brightness"]
                    change = random.randint(-5, 5)
                    self.devices_state[device]["brightness"] = max(10, min(100, current + change))
                    self.publish_device_state(device)
            time.sleep(60)

    def climate_simulator(self):
        """Симуляція термостату"""
        while self.running:
            thermostat = self.devices_state["thermostat"]
            current = thermostat["current_temp"]
            target = thermostat["target_temp"]

            if current < target - 0.5:
                thermostat["heating"] = True
                current += random.uniform(0.1, 0.3)
            elif current > target + 0.5:
                thermostat["heating"] = False
                current -= random.uniform(0.1, 0.2)
            else:
                current += random.uniform(-0.1, 0.1)

            thermostat["current_temp"] = current
            self.publish_device_state("thermostat")
            time.sleep(30)

    def sensors_simulator(self):
        """Симуляція датчиків"""
        while self.running:
            # Датчик руху - випадкове спрацювання (10 %)
            if random.random() < 0.1:
                self.devices_state["motion_detector"]["motion"] = True
                self.publish_device_state("motion_detector")
                print("[!] Виявлено рух!")
                threading.Timer(5.0, self.reset_motion).start()

            # Датчик дверей - рідкі зміни (5 %)
            if random.random() < 0.05:
                door = self.devices_state["door_sensor"]
                door["open"] = not door["open"]
                self.publish_device_state("door_sensor")
                print(f"[!] Двері {'відчинено' if door['open'] else 'зачинено'}")

            # Розумна розетка - імітація споживання (Вт)
            if self.devices_state["smart_socket"]["power"]:
                self.devices_state["smart_socket"]["consumption"] = random.randint(50, 200)
                self.publish_device_state("smart_socket")

            time.sleep(10)

    def reset_motion(self):
        """Скидання датчика руху"""
        self.devices_state["motion_detector"]["motion"] = False
        self.publish_device_state("motion_detector")

    def start_simulation(self):
        """Запуск симуляції"""
        print("[*] Запуск симулятора розумного будинку...")
        self.connect()

        # Публікація початкових станів
        for device in self.devices_state:
            self.publish_device_state(device)

        threading.Thread(target=self.lighting_simulator, daemon=True).start()
        threading.Thread(target=self.climate_simulator, daemon=True).start()
        threading.Thread(target=self.sensors_simulator, daemon=True).start()

        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("[*] Зупинка симуляторів...")
            self.running = False
            self.client.loop_stop()
            self.client.disconnect()


if __name__ == "__main__":
    # Встановлення залежності: pip install -r requirements.txt
    SmartHomeSimulator().start_simulation()
