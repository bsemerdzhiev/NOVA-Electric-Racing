//
// Created by Isidora Jovanovic on 27/05/2026.
//

#ifndef NOVA_TELEMETRY_H
#define NOVA_TELEMETRY_H

#include <zephyr/kernel.h>
#include <zephyr/drivers/uart.h>
#include <stdint.h>

struct TelemetryData {
    uint8_t vsm_state;
    bool inverter_enable_state;
    int16_t dc_bus_voltage;
    int16_t output_voltage;
    int16_t motor_speed;
    int16_t motor_angle;
    uint64_t fault_codes;
};

extern TelemetryData telemetry_data;
extern struct k_mutex telemetry_mutex;

void Telemetry_Set_VSM_State(uint8_t state);
void Telemetry_Set_Inverter_Enable(bool enabled);
void Telemetry_Set_Voltage(int16_t dc_bus, int16_t output);
void Telemetry_Set_Motor_Speed(int16_t speed);
void Telemetry_Set_Motor_Angle(int16_t angle);
void Telemetry_Set_Fault_Codes(uint64_t codes);

void Telemetry_Send_Thread(void *p1, void *p2, void *p3);
void Telemetry_Receive_Thread(void *p1, void *p2, void *p3);

#endif //NOVA_TELEMETRY_H
