"""
Public PHY & Telemetry Interface Specification (Portfolio Showcase)
===================================================================

Copyright (c) 2026 hjafari890. All Rights Reserved.
Pre-Publication Notice: This module exposes public architectural interfaces
and data contracts for technical evaluation. Core modulation synthesis,
firmware drivers, and adaptive control logic are withheld pending peer-reviewed
publication.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum
from typing import Mapping, Optional


class ModulationFamily(str, Enum):
    """Hardware-native modulation families supported on a single-SPST RF switch."""

    AMPLITUDE_PPM = "amplitude_ppm"       # OOK, 4-ASK, 4-PPM
    LINE_CODES = "line_codes"             # FM0, Manchester, Miller-2, Miller-4
    DIFFERENTIAL_PHASE = "diff_phase"     # Hardware-inverted DBPSK
    FSK_GFSK = "fsk_gfsk"                 # 2-FSK, 4-FSK, 8-FSK, GFSK
    STEPPED_CSS = "stepped_css"           # 5-CSS, 8-CSS, 4-ary CSS


class CodingScheme(str, Enum):
    """Error detection and forward error correction (FEC) profiles (C0-C8)."""

    CRC8_UNCODED = "C0_CRC8"
    CRC16_UNCODED = "C1_CRC16"
    REPETITION_3_1 = "C2_REP31"
    HAMMING_7_4 = "C3_HAM74"
    HAMMING_15_11_SECDED = "C4_HAM1511"
    BCH_31_16 = "C5_BCH3116"
    EXTENDED_GOLAY_24_12 = "C6_GOLAY2412"
    REED_SOLOMON_15_11 = "C7_RS1511"
    CONVOLUTIONAL_K7_R12 = "C8_CONV_VITERBI"


class PowerProfileMode(str, Enum):
    """Tag operating power states used during EnergyTrace characterization."""

    ACTIVE_WITH_TELEMETRY = "active_telemetry"
    CLEAN_BENCHMARK = "clean_benchmark"   # UART & status LEDs disabled
    STANDBY_SLEEP = "standby_sleep"       # Sub-2 uA MCU sleep state


@dataclass(frozen=True)
class TagPhyConfig:
    """Immutable configuration describing one tag transmission operating point."""

    modulation: str
    family: ModulationFamily
    bitrate_bps: int
    coding: CodingScheme
    payload_bits: int = 64
    power_mode: PowerProfileMode = PowerProfileMode.CLEAN_BENCHMARK


@dataclass(frozen=True)
class PowerTelemetrySample:
    """Measured tag power and energy efficiency for a single operating point."""

    voltage_v: float
    avg_current_ma: float
    avg_power_mw: float
    energy_per_goodput_bit_nj: Optional[float] = None
    sample_count: int = 0


class BackscatterTagController(ABC):
    """
    Abstract control contract for the bare-metal CC2652R1 backscatter tag.

    Concrete UART/XDS110 transport and register-level timer synthesis are
    intentionally omitted from this public showcase repository.
    """

    @abstractmethod
    def connect(self, port: str, baudrate: int = 115200) -> None:
        """Open a hardened serial control session to the tag MCU."""

    @abstractmethod
    def configure_phy(self, config: TagPhyConfig) -> bool:
        """Apply modulation, bitrate, coding, and power mode atomically."""

    @abstractmethod
    def query_status(self) -> Mapping[str, str]:
        """Return live telemetry fields from the tag controller."""

    @abstractmethod
    def disconnect(self) -> None:
        """Cleanly release hardware transport resources."""
