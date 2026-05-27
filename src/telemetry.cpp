//
// Created by Isidora Jovanovic on 27/05/2026.
//

#include "telemetry.h"
#include "can_utility.hpp"
#include "zephyr/kernel.h"
#include "zephyr/logging/log.h"
#include "zephyr/devicetree.h"
#include <cstring>
#include <cstdio>

LOG_MODULE_REGISTER(uart_telemetry, LOG_LEVEL_INF);

const device *uart_dev = DEVICE_DT_GET(DT_NODELABEL(usart3));

TelemetryData telemetry_data = {0};
// mutex just in case so we don't get corruped data
K_MUTEX_DEFINE(telemetry_mutex);


void Telemetry_Set_VSM_State(uint8_t state) {
    k_mutex_lock(&telemetry_mutex, K_FOREVER);
    telemetry_data.vsm_state = state;
    k_mutex_unlock(&telemetry_mutex);
}

void Telemetry_Set_Inverter_Enable(bool enabled) {
    k_mutex_lock(&telemetry_mutex, K_FOREVER);
    telemetry_data.inverter_enable_state = enabled;
    k_mutex_unlock(&telemetry_mutex);
}

void Telemetry_Set_Voltage(int16_t dc_bus, int16_t output) {
    k_mutex_lock(&telemetry_mutex, K_FOREVER);
    telemetry_data.dc_bus_voltage = dc_bus;
    telemetry_data.output_voltage = output;
    k_mutex_unlock(&telemetry_mutex);
}

void Telemetry_Set_Motor_Speed(int16_t speed) {
    k_mutex_lock(&telemetry_mutex, K_FOREVER);
    telemetry_data.motor_speed = speed;
    k_mutex_unlock(&telemetry_mutex);
}

void Telemetry_Set_Motor_Angle(int16_t angle) {
    k_mutex_lock(&telemetry_mutex, K_FOREVER);
    telemetry_data.motor_angle = angle;
    k_mutex_unlock(&telemetry_mutex);
}

void Telemetry_Set_Fault_Codes(uint64_t codes) {
    k_mutex_lock(&telemetry_mutex, K_FOREVER);
    telemetry_data.fault_codes = codes;
    k_mutex_unlock(&telemetry_mutex);
}

// helpers
static void uart_send_str(const char *str) {
    while (*str) {
        uart_poll_out(uart_dev, *str++);
    }
}

static void uart_send_line(const char *key, const char *value) {
    char buf[64];
    snprintf(buf, sizeof(buf), "%s:%s\n", key, value);
    uart_send_str(buf);
}

void Telemetry_Send_Thread(void *p1, void *p2, void *p3) {
    if (!device_is_ready(uart_dev)) {
        LOG_ERR("UART device is not ready");
        return;
    }

    char val[32];

    while (true) {
        k_sleep(K_MSEC(50));

        k_mutex_lock(&telemetry_mutex, K_FOREVER);
        TelemetryData data_snapshot = telemetry_data;
        k_mutex_unlock(&telemetry_mutex);

        snprintf(val, sizeof(val), "%u", data_snapshot.vsm_state);
        uart_send_line("vsm_state", val);

        snprintf(val, sizeof(val), "%d", data_snapshot.inverter_enable_state ? 1 : 0);
        uart_send_line("inverter_enable_state", val);

        snprintf(val, sizeof(val), "%d", data_snapshot.dc_bus_voltage);
        uart_send_line("dc_bus_voltage", val);

        snprintf(val, sizeof(val), "%d", data_snapshot.output_voltage);
        uart_send_line("output_voltage", val);

        snprintf(val, sizeof(val), "%d", data_snapshot.motor_speed);
        uart_send_line("motor_speed", val);

        snprintf(val, sizeof(val), "%d", data_snapshot.motor_angle);
        uart_send_line("motor_angle", val);

        snprintf(val, sizeof(val), "%llu", data_snapshot.fault_codes);
        uart_send_line("fault_codes", val);
    }
}


void Telemetry_Receive_Thread(void *p1, void *p2, void *p3) {
    if (!device_is_ready(uart_dev)) {
        LOG_ERR("UART device is not ready");
        return;
    }

    char buf[64];
    size_t buf_pos = 0;

    while (true) {
        unsigned char c;
        if (uart_poll_in(uart_dev, &c) < 0) {
            // nothing available yet
            k_sleep(K_MSEC(1));
            continue;
        }

        if (c == '\n' || buf_pos >= sizeof(buf) - 1) {
            buf[buf_pos] = '\0';
            buf_pos = 0;

            char *colon = strchr(buf, ':');
            if (!colon) {
                LOG_WRN("invalid packet: %s", buf);
                continue;
            }

            *colon = '\0';
            const char *key = buf;
            const char *value = colon + 1;

            if (strcmp(key, "torque") == 0) {
                pulse_message.torque = (int16_t)atoi(value);
            }
            else if (strcmp(key, "speed") == 0) {
                pulse_message.speed = (int16_t)atoi(value);
            }
            else if (strcmp(key, "direction") == 0) {
                pulse_message.direction = (bool)atoi(value);
            }
            else if (strcmp(key, "inverter_enable") == 0) {
                pulse_message.inverter_enable = (bool)atoi(value);
            }
            else if (strcmp(key, "inverter_discharge") == 0) {
                pulse_message.inverter_discharge = (bool)atoi(value);
            }
            else if (strcmp(key, "speed_mode_enable") == 0) {
                pulse_message.speed_mode_enable = (bool)atoi(value);
            }
            else if (strcmp(key, "torque_limit") == 0) {
                pulse_message.torque_limit = (int16_t)atoi(value);
            }
            else {
                LOG_WRN("invalid key: %s", key);
            }
        }
        else {
            buf[buf_pos++] = c;
        }
    }
}