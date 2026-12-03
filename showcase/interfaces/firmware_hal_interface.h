/**
 * @file firmware_hal_interface.h
 * @brief Hardware Abstraction Layer (HAL) Contract for Single-SPST Backscatter Tag
 *
 * Copyright (c) 2026 hjafari890. All Rights Reserved.
 *
 * Pre-Publication Notice:
 * This header documents the embedded firmware architecture targeting the
 * TI CC2652R1 (ARM Cortex-M4F @ 48 MHz) driving an ADG902 SPST RF switch
 * through an SN74LVC1T45 level translator. Register-level GPTimer/PWM
 * synthesis, ISR/polling gear-switching, and FEC encoder sources are
 * withheld pending peer-reviewed publication.
 */

#ifndef BACKSCATTER_TAG_HAL_INTERFACE_H
#define BACKSCATTER_TAG_HAL_INTERFACE_H

#include <stdbool.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

/** @brief High-level modulation family identifiers. */
typedef enum {
    TAG_MOD_OOK = 0,
    TAG_MOD_4ASK,
    TAG_MOD_4PPM,
    TAG_MOD_FM0,
    TAG_MOD_MANCHESTER,
    TAG_MOD_MILLER2,
    TAG_MOD_MILLER4,
    TAG_MOD_DBPSK,
    TAG_MOD_2FSK,
    TAG_MOD_4FSK,
    TAG_MOD_8FSK,
    TAG_MOD_GFSK,
    TAG_MOD_5CSS,
    TAG_MOD_8CSS,
    TAG_MOD_4ARY_CSS
} tag_mod_mode_t;

/** @brief Forward error correction / integrity coding profiles (C0-C8). */
typedef enum {
    TAG_CODE_C0_CRC8 = 0,
    TAG_CODE_C1_CRC16,
    TAG_CODE_C2_REP31,
    TAG_CODE_C3_HAM74,
    TAG_CODE_C4_HAM1511,
    TAG_CODE_C5_BCH3116,
    TAG_CODE_C6_GOLAY2412,
    TAG_CODE_C7_RS1511,
    TAG_CODE_C8_CONV_K7
} tag_code_mode_t;

/** @brief Power management modes for live telemetry vs. EnergyTrace sweeps. */
typedef enum {
    TAG_PWR_ACTIVE_UART = 0,
    TAG_PWR_CLEAN_NO_UART,
    TAG_PWR_STANDBY_SLEEP
} tag_power_mode_t;

/** @brief Atomic PHY configuration structure applied to the tag engine. */
typedef struct {
    tag_mod_mode_t   modulation;
    tag_code_mode_t  coding;
    uint32_t         bitrate_bps;     /**< Supported range: 1,000 - 500,000 bps */
    uint16_t         payload_bits;    /**< Frame payload length (e.g., 64/128/256) */
    tag_power_mode_t power_mode;
} tag_hal_config_t;

/**
 * @brief Initialize MCU clocks, 48 MHz hardware timer, and RF switch control pin.
 * @return true on successful initialization.
 */
bool tag_hal_init(void);

/**
 * @brief Atomically reconfigure modulation, coding, bitrate, and power domain.
 * @param cfg Pointer to validated PHY configuration.
 * @return true if configuration is supported by hardware timing constraints.
 */
bool tag_hal_configure(const tag_hal_config_t *cfg);

/**
 * @brief Transmit a single encoded backscatter frame using zero-FPGA hardware PWM.
 * @param payload Pointer to raw payload bytes.
 * @param num_bytes Payload size in bytes.
 */
void tag_hal_transmit_frame(const uint8_t *payload, uint16_t num_bytes);

/**
 * @brief Transition tag peripherals into the requested power state.
 * @param mode Target power state (Active, Clean EnergyTrace, or Standby Sleep).
 */
void tag_hal_set_power_mode(tag_power_mode_t mode);

#ifdef __cplusplus
}
#endif

#endif /* BACKSCATTER_TAG_HAL_INTERFACE_H */
