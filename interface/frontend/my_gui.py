import dearpygui.dearpygui as dpg

MAX_TORQUE = 2500
MAX_SPEED = 10000

VSM_STATE_NAMES = {
    0: "VSM_START_STATE",
    1: "VSM_PRE_CHARGE_INIT_STATE",
    2: "VSM_PRE_CHARGE_ACTIVE_STATE",
    3: "VSM_PRE_CHARGE_COMPLETE_STATE",
    4: "VSM_WAIT_STATE",
    5: "VSM_READY_STATE",
    6: "VSM_MOTOR_RUNNING_STATE",
    7: "VSM_BLINK_FAULT_CODE_STATE",
    14: "VSM_SHUTDOWN_IN_PROCESS",
    15: "VSM_RECYCLE_POWER_STATE",
}


def build_gui(my_sock, telemetry, telemetry_lock, setters):
    dpg.create_context()
    dpg.create_viewport(title="ECU Dashboard", width=480, height=520, resizable=False)
    dpg.setup_dearpygui()

    with dpg.window(label="ECU Dashboard", no_title_bar=True, no_move=True,
                    no_resize=True, width=480, height=520, pos=(0, 0)):

        dpg.add_text("TELEMETRY", color=(180, 180, 180))
        dpg.add_separator()

        with dpg.table(header_row=False, borders_innerV=False):
            dpg.add_table_column()
            dpg.add_table_column()

            with dpg.table_row():
                dpg.add_text("VSM state")
                dpg.add_text("--", tag="vsm_state")
            with dpg.table_row():
                dpg.add_text("inverter enabled")
                dpg.add_text("--", tag="inverter_enable_state")
            with dpg.table_row():
                dpg.add_text("DC bus voltage")
                dpg.add_text("--", tag="dc_bus_voltage")
            with dpg.table_row():
                dpg.add_text("motor speed")
                dpg.add_text("--", tag="motor_speed")
            with dpg.table_row():
                dpg.add_text("fault codes")
                dpg.add_text("--", tag="fault_codes")

        dpg.add_spacer(height=12)

        dpg.add_text("CONTROLS", color=(180, 180, 180))
        dpg.add_separator()

        dpg.add_slider_int(
            label="torque",
            tag="torque_slider",
            min_value=0, max_value=MAX_TORQUE,
            default_value=0, width=300,
            callback=lambda s, v: setters["set_torque"](my_sock, v),
        )
        dpg.add_slider_int(
            label="speed",
            tag="speed_slider",
            min_value=0, max_value=MAX_SPEED,
            default_value=0, width=300,
            callback=lambda s, v: setters["set_speed"](my_sock, v),
        )
        dpg.add_slider_int(
            label="torque limit",
            tag="torque_limit_slider",
            min_value=0, max_value=MAX_TORQUE,
            default_value=MAX_TORQUE, width=300,
            callback=lambda s, v: setters["set_torque_limit"](my_sock, v),
        )

        dpg.add_spacer(height=8)

        with dpg.group(horizontal=True):
            dpg.add_checkbox(
                label="inverter enable",
                tag="inverter_enable_cb",
                default_value=False,
                callback=lambda s, v: setters["set_inverter_enable"](my_sock, int(v)),
            )
            dpg.add_spacer(width=20)
            dpg.add_checkbox(
                label="discharge",
                tag="inverter_discharge_cb",
                default_value=False,
                callback=lambda s, v: setters["set_inverter_discharge"](my_sock, int(v)),
            )
            dpg.add_spacer(width=20)
            dpg.add_checkbox(
                label="speed mode",
                tag="speed_mode_cb",
                default_value=False,
                callback=lambda s, v: setters["set_speed_mode_enable"](my_sock, int(v)),
            )

        dpg.add_spacer(height=8)

        with dpg.group(horizontal=True):
            dpg.add_button(
                label="forward",
                tag="btn_forward",
                width=100,
                callback=lambda: _set_direction(my_sock, 1, setters),
            )
            dpg.add_button(
                label="reverse",
                tag="btn_reverse",
                width=100,
                callback=lambda: _set_direction(my_sock, 0, setters),
            )

        dpg.add_text("direction: forward", tag="direction_label", color=(100, 220, 100))

    dpg.show_viewport()

    while dpg.is_dearpygui_running():
        with telemetry_lock:
            vsm = telemetry["vsm_state"]
            inv_en = telemetry["inverter_enable_state"]
            vdc = telemetry["dc_bus_voltage"]
            spd = telemetry["motor_speed"]
            faults = telemetry["fault_codes"]

        dpg.set_value("vsm_state", VSM_STATE_NAMES.get(vsm, "--") if vsm is not None else "--")
        dpg.set_value("inverter_enable_state", str(inv_en) if inv_en is not None else "--")
        dpg.set_value("dc_bus_voltage", f"{vdc:.1f} V" if vdc is not None else "--")
        dpg.set_value("motor_speed", f"{spd} RPM" if spd is not None else "--")
        dpg.set_value("fault_codes", hex(faults) if faults is not None else "--")

        if faults:
            dpg.configure_item("fault_codes", color=(220, 80, 80))
        else:
            dpg.configure_item("fault_codes", color=(255, 255, 255))

        dpg.render_dearpygui_frame()

    dpg.destroy_context()


def _set_direction(my_sock, value, setters):
    setters["set_direction"](my_sock, value)
    if value == 1:
        dpg.set_value("direction_label", "direction: forward")
        dpg.configure_item("direction_label", color=(100, 220, 100))
    else:
        dpg.set_value("direction_label", "direction: reverse")
        dpg.configure_item("direction_label", color=(220, 180, 80))