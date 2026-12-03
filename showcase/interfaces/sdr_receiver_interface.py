"""
Passive SDR Receiver & Benchmark Pipeline Interface (Portfolio Showcase)
========================================================================

Copyright (c) 2026 hjafari890. All Rights Reserved.
Pre-Publication Notice: This module defines the modular DSP stage contracts
and evaluation schemas used in the 2.4 GHz ambient BLE backscatter testbed.
Proprietary cross-band cancellation, blind synchronization, and adaptive
controller implementations are withheld pending publication.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol, Sequence, Tuple


@dataclass(frozen=True)
class IQCaptureConfig:
    """Hardware capture parameters for the passive NI USRP-2900 reader."""

    center_freq_hz: float = 2_402_000_000.0
    sample_rate_hz: float = 4_800_000.0
    rx_gain_db: float = 25.0
    capture_duration_s: float = 0.30
    antenna_port: str = "RX2"


@dataclass(frozen=True)
class PacketDecodeResult:
    """Structured output for a single demodulated backscatter frame."""

    sequence_id: int
    crc_valid: bool
    pre_fec_ber: float
    post_fec_ber: float
    estimated_snr_db: float
    residual_cfo_hz: float


@dataclass(frozen=True)
class CampaignMetrics:
    """Aggregated statistical metrics for one benchmark condition."""

    modulation: str
    coding: str
    bitrate_bps: int
    illuminator_tx_dbm: float
    prr_percent: float
    prr_ci95_bounds: Tuple[float, float]
    goodput_bps: float
    occupied_bw_99_hz: float
    usrp_overflows: int


class CrossBandCanceller(Protocol):
    """
    Passive self-interference suppression stage.

    Removes uncontrolled ambient BLE GFSK phase/amplitude modulation from the
    frequency-shifted backscatter sideband without wired clock sync or
    illuminator cooperation.
    """

    def cancel(self, iq_samples: Sequence[complex], sample_rate_hz: float) -> Sequence[complex]:
        """Return interference-suppressed complex baseband samples."""
        ...


class BackscatterDemodulator(Protocol):
    """Family-agnostic demodulator and FEC decoder stage."""

    def demodulate(
        self,
        clean_baseband: Sequence[complex],
        bitrate_bps: int,
        coding_scheme: str,
    ) -> Sequence[PacketDecodeResult]:
        """Perform blind header lock, symbol recovery, and FEC verification."""
        ...
