import threading
from my_socket import MyTCPSocket, data_queue

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from frontend.my_gui import build_gui

HOST = "127.0.0.1"
TCP_PORT = 5228

telemetry = {
    "vsm_state": None,
    "inverter_enable_state": None,
    "dc_bus_voltage": None,
    "output_voltage": None,
    "motor_speed": None,
    "motor_angle": None,
    "fault_codes": None,
}

pulse_message = {
    "torque": 0,
    "speed": 0,
    "direction": 1,
    "inverter_enable": 0,
    "inverter_discharge": 0,
    "speed_mode_enable": 0,
    "torque_limit": 2500,
}

telemetry_lock = threading.Lock()
pulse_lock = threading.Lock()


def parse_data(my_sock):
    while my_sock.listening:
        if not data_queue.empty():
            data = data_queue.get().strip()

            try:
                key, value = data.split(":", 1)
            except ValueError:
                print(f"invalid packet: {data}")
                continue

            key = key.strip()
            value = value.strip()

            with telemetry_lock:
                if key == "vsm_state":
                    telemetry["vsm_state"] = int(value)
                elif key == "inverter_enable_state":
                    telemetry["inverter_enable_state"] = int(value)
                elif key == "dc_bus_voltage":
                    telemetry["dc_bus_voltage"] = float(value)
                elif key == "output_voltage":
                    telemetry["output_voltage"] = float(value)
                elif key == "motor_speed":
                    telemetry["motor_speed"] = int(value)
                elif key == "motor_angle":
                    telemetry["motor_angle"] = float(value)
                elif key == "fault_codes":
                    telemetry["fault_codes"] = int(value)
                else:
                    print(f"unknown data: {key}")


def send_command(my_sock, key, value):
    packet = f"{key}:{value}\n"
    my_sock.send_data(packet)


def set_torque(my_sock, value):
    with pulse_lock:
        pulse_message["torque"] = value
    send_command(my_sock, "torque", value)


def set_speed(my_sock, value):
    with pulse_lock:
        pulse_message["speed"] = value
    send_command(my_sock, "speed", value)


def set_direction(my_sock, value):
    with pulse_lock:
        pulse_message["direction"] = value
    send_command(my_sock, "direction", value)


def set_inverter_enable(my_sock, value):
    with pulse_lock:
        pulse_message["inverter_enable"] = value
    send_command(my_sock, "inverter_enable", value)


def set_inverter_discharge(my_sock, value):
    with pulse_lock:
        pulse_message["inverter_discharge"] = value
    send_command(my_sock, "inverter_discharge", value)


def set_speed_mode_enable(my_sock, value):
    with pulse_lock:
        pulse_message["speed_mode_enable"] = value
    send_command(my_sock, "speed_mode_enable", value)


def set_torque_limit(my_sock, value):
    with pulse_lock:
        pulse_message["torque_limit"] = value
    send_command(my_sock, "torque_limit", value)


def main():
    my_sock = MyTCPSocket(HOST, TCP_PORT)
    my_sock.connect()

    rec_thread = threading.Thread(target=my_sock.receive_data, daemon=True)
    rec_thread.start()

    parse_thread = threading.Thread(target=parse_data, args=(my_sock,), daemon=True)
    parse_thread.start()

    setters = {
        "set_torque": set_torque,
        "set_speed": set_speed,
        "set_direction": set_direction,
        "set_inverter_enable": set_inverter_enable,
        "set_inverter_discharge": set_inverter_discharge,
        "set_speed_mode_enable": set_speed_mode_enable,
        "set_torque_limit": set_torque_limit,
    }

    build_gui(my_sock, telemetry, telemetry_lock, setters)

    try:
        rec_thread.join()
        parse_thread.join()
    except KeyboardInterrupt:
        my_sock.close()


if __name__ == "__main__":
    main()