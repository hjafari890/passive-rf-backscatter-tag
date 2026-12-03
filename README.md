# 2.4 GHz Passive & Ambient BLE RF Backscatter System

[![License: All Rights Reserved](https://img.shields.io/badge/License-All%20Rights%20Reserved%20(Pre--Publication)-red.svg)](LICENSE)
[![RF Band: 2.4 GHz ISM / BLE](https://img.shields.io/badge/RF%20Band-2.4%20GHz%20ISM%20%2F%20BLE-blue.svg)](#system-architecture)
[![Hardware: TI CC2652R1 & CC2650](https://img.shields.io/badge/MCU-TI%20CC2652R1%20%2F%20CC2650-crimson.svg)](#hardware-engineering-progression)
[![SDR: NI USRP-2900](https://img.shields.io/badge/SDR-NI%20USRP--2900%20%2F%20GNU%20Radio%203.10-orange.svg)](#digital-signal-processing-dsp-architecture)
[![PCB: KiCad 9/10 4-Layer RF](https://img.shields.io/badge/PCB-4--Layer%2049.97%CE%A9%20CPWG-blueviolet.svg)](#phase-1-4-layer-adg902-bowtie-backscatter-boosterpack)
[![Validation: 2,496 Live RF Trials](https://img.shields.io/badge/Live%20Hardware-2%2C496%20RF%20Trials%20%2B%20208%20EnergyTrace-brightgreen.svg)](#empirical-modulation-coding--power-benchmark)

> [!IMPORTANT]
> **Pre-Publication Portfolio Showcase Notice**
> This repository serves as an engineering portfolio and technical overview for potential employers, hiring managers, and academic collaborators. Because this work is currently under manuscript preparation for peer-reviewed publication, **full runnable firmware, SDR DSP pipelines, adaptive modulation & coding (AMC) algorithms, PCB manufacturing files, and raw experimental datasets are withheld** under an [All Rights Reserved](LICENSE) notice. Sanitized architecture interfaces are provided in [`showcase/interfaces/`](showcase/interfaces/), and live hardware demos or technical deep-dives are available upon request.

---

## Executive Summary

An end-to-end **RF hardware, bare-metal embedded firmware, and software-defined radio (SDR) research platform** demonstrating **zero-FPGA, single-SPST ambient BLE backscatter communication** at `2.4 GHz`. Starting from custom CNC-milled single-sided FR-4 antennas (Phase 0) and a custom 4-layer RF BoosterPack PCB (Phase 1), the system evolved into a fully automated hardware-in-the-loop (HIL) testbed (Phase 2) benchmarking **15 hardware-native modulations × 9 coding schemes** across `1–500 kbps` and a `26 dB` illuminator power sweep (`+5` to `−21 dBm`) with synchronized **XDS110 EnergyTrace** hardware power profiling and custom PyQt5/GNU Radio instrumentation dashboards.

![Live 2.4 GHz Ambient BLE Backscatter Benchtop Testbed](showcase/assets/benchtop_ble_testbed.jpg)
*Live three-node benchtop testbed: Independent commercial TI CC2650 BLE GFSK illuminator (left), zero-FPGA CC2652R1 + ADG902 SPST backscatter tag (center), and passive RX-only NI USRP-2900 SDR reader (right).*

### Headline Verified Metrics (Live Hardware)

| Engineering Dimension | Verified Hardware Result |
| :--- | :--- |
| **RF Architecture** | Zero-FPGA, zero-envelope-detector, single-SPST (`ADG902`) tag driven by a `48 MHz` MCU timer (`CC2652R1`) |
| **Ambient Excitation** | Uncontrolled `1 Mbps` commercial BLE GFSK (`CC2650`, Ch 37/38/39, `−21` to `+5 dBm`), zero wired sync |
| **Modulation & Coding Scope** | **15** hardware-native modulations (5 families) × **9** coding schemes (`C0`–`C8`) from `1` to `500 kbps` |
| **Campaign Scale & Reliability** | **2,496** live OTA RF trials (`0` USRP overflows) + **208** synchronized `EnergyTrace` hardware power captures |
| **Peak Verified Goodput** | **`270.8 kbps`** (`DBPSK @ 500 kbps`, `99.8%` PRR) · **`135.3 kbps`** (`4-FSK @ 250 kbps`, `99.8%` PRR, `<50%` BW) |
| **Dynamic Range (100% PRR)** | **`26 dB`** illuminator TX span (`+5 dBm` down to `−21 dBm` via `DBPSK @ 10 kbps + Conv(R=1/2, K=7)`) |
| **Energy Efficiency ("Race-to-Sleep")** | **`104.2 nJ/bit`** (`4-FSK @ 250 kbps`, `14.10 mW`) — **`25–50×`** lower energy/bit than `5–10 kbps` OOK |
| **Projected CR2032 Battery Life** | **`6.1 years`** (`1 pkt/s` duty-cycled on `CC2652R1`) · **`>10 years`** projected on `MSP430FR5969` |
| **Custom 4-Layer RF PCB** | `JLC04161H-7628` BoosterPack: **`49.97 Ω`** CPWG, `22.3%` bowtie bandwidth, **`0` ERC / `0` DRC** (`6/6` tests pass) |

---

## System Architecture

The testbed operates with **zero wired clock synchronization** and **zero cooperation** from the commercial BLE illuminator. The tag reflects and frequency-shifts ambient `1 Mbps` BLE GFSK frames using only a single SPST RF switch (`ADG902`) driven by a bare-metal `CC2652R1` timer engine. The passive `NI USRP-2900` reader suppresses direct-path BLE modulation via cross-band conjugate cancellation before blind frame lock and FEC decoding.

```mermaid
flowchart LR
    subgraph ILLUM["Commercial Illuminator (Uncooperative)"]
        CC2650["TI CC2650 LaunchPad<br/>Bare-Metal Auto-Boot<br/>1 Mbps BLE GFSK / CW<br/>-21 to +5 dBm"]
    end

    subgraph TAG["Zero-FPGA Backscatter Tag"]
        MCU["TI CC2652R1 (48 MHz)<br/>Two-Gear Timer Engine<br/>15 Modulations x 9 Codes"]
        LVL["SN74LVC1T45<br/>3.3V to 2.5V Translator"]
        SW["ADG902 SPST Switch<br/>Reflect (Open) / Absorb (50 Ohm)"]
        MCU --> LVL --> SW
    end

    subgraph READER["Passive SDR Reader (RX-Only)"]
        USRP["NI USRP-2900<br/>2.402 GHz, 4.8-8.0 MS/s<br/>0 Overflows"]
        DSP["Passive DSP Pipeline<br/>Cross-Band Cancellation<br/>Blind Header Lock + FEC"]
        ET["XDS110 EnergyTrace<br/>Hardware Power & nJ/bit"]
        USRP --> DSP
    end

    CC2650 -. "Ambient BLE RF" .-> SW
    CC2650 -. "Direct Path" .-> USRP
    SW -. "Frequency-Shifted Backscatter" .-> USRP
    MCU -. "3.3V Power Rail" .-> ET
```

---

## Custom Engineering Dashboards & Instrumentation Suite

A suite of real-time PyQt5 / PyQtGraph / GNU Radio dashboards was developed to control dual-MCU hardware, visualize passive cross-band DSP in real time, execute statistical A/B antenna benchmarks, and run automated 2,496-trial modulation/FEC/EnergyTrace sweeps.

| Dual-MCU Command Center (`CC2650` + `CC2652R1`) | Ambient BLE SDR Receiver & Real-Time Cross-Band DSP |
| :---: | :---: |
| ![Dual-MCU Command Center](showcase/assets/dashboard_dual_mcu.png) | ![Ambient BLE SDR Dashboard](showcase/assets/dashboard_sdr_ble.png) |
| *Live BLE ISM channel allocation, 73-bit frame visualizer, subcarrier trajectory, and EnergyTrace telemetry.* | *Dual-band RF spectrum (`0 MHz` BLE + `+2 MHz` sideband), post-cancellation baseband PSD, soft decisions, and CRC-8 log.* |

| 6-Tab Modulation, FEC & EnergyTrace Benchmark Studio | Statistical A/B RX Antenna Benchmark Dashboard |
| :---: | :---: |
| ![Modulation Benchmark Studio](showcase/assets/dashboard_modulation_benchmark.png) | ![Antenna A/B Benchmark Dashboard](showcase/assets/dashboard_antenna_benchmark.png) |
| *Family-grouped Goodput/PRR ceilings, occupied `B_99%` bandwidth, and measured `nJ/bit` hardware power table.* | *Matched-RF A/B antenna capture with Welch *t*-test verdict banner, mean ± std deltas, and stability time-series.* |

| GNU Radio 3.10 v7 Mission-Control Receiver | Phase 0 SDR Acquisition GUI & GNU Radio Vector Sink |
| :---: | :---: |
| ![GNU Radio v7 Dashboard](showcase/assets/dashboard_gnuradio_v7.png) | ![Phase 0 Python GUI](showcase/assets/phase0_python_gui_dashboard.png) |
| *Native C++/VOLK SIMD GNU Radio receiver with bistatic channel simulator and 4-mode CW/DSSS demodulation.* | *Early-stage Python/Tkinter real-time USRP acquisition GUI developed for Phase 0 FR-4 antenna characterization.* |

---

## Digital Signal Processing (DSP) Architecture

The SDR receiver stack evolved across three generations—from baseband vector-phase load sensing to high-throughput, zero-sync ambient BLE demodulation:

### 1. Three-Generation Receiver Evolution

| Generation | Excitation & Front-End | Core DSP Pipeline | Key Achievement |
| :--- | :--- | :--- | :--- |
| **Gen 1 (Phase 0)** | CW @ `2.44 GHz` (`USRP-2900` TX/RX) | Complex baseband I/Q trajectory & GNU Radio Qt Vector Sink | Verified $180^\circ$ phase flip & $\Delta\vec{V}$ separation on milled FR-4 tags |
| **Gen 2 (CW PoC & GR v7)** | `+20 kHz` Offset-CW (`200 kHz` tag subcarrier) | `dc_blocker_cc` → `freq_xlating_fir_filter_ccc` → `agc2_cc` → Boxcar MF → Gardner `symbol_sync` → Costas / Quad Demod → `CRC-8` | Bypassed `0 Hz` DC-offset notch; achieved **`+45.58 dB`** sideband SNR & `0%` PER (`15/15` OTA packets) |
| **Gen 3 (Ambient BLE)** | Uncontrolled `1 Mbps` BLE GFSK (`CC2650`), RX-only USRP (`4.8–8.0 MS/s`) | Matched dual-band FIR channelizers → **Passive Cross-Band Conjugate Cancellation** → Blind 24-bit header lock & residual CFO estimation → Multi-family demod + 9 FEC decoders | **`0` USRP overflows** across `2,496` trials; recovered `100%` PRR down to `−21 dBm` (`+22.8 dB` bench post-cancel SNR) |

### 2. Passive Cross-Band Self-Interference Suppression (Ambient BLE)
Under uncontrolled commercial BLE excitation, the direct-path `1 Mbps` GFSK carrier ($BT = 0.5$, $h = 0.5$) smears its unknown phase modulation $\phi_{\text{BLE}}(t)$ directly onto the tag's frequency-shifted `+2 MHz` sideband, making standard CW demodulation fail (`0%` CRC-OK, `BER ≈ 0.35`).

Without demodulating BLE packets or sharing a clock/cable between nodes, the passive reader extracts both the direct-path baseband reference $y_0[n]$ (`0 MHz`) and the tag sideband $y_{\text{sub}}[n]$ (`+2 MHz`) using matched linear-phase symmetric FIR channelizers, then strips the unknown ambient phase modulation via normalized conjugate cancellation:

$$z[n] = \frac{y_{\text{sub}}[n] \cdot y_0^*[n]}{|y_0[n]| + \varepsilon}$$

- **Phase-Noise & GFSK Stripping:** Cancels common-mode BLE GFSK phase trajectory and illuminator LO phase noise while preserving the tag's subcarrier modulation envelope, frequency hops, and differential phase transitions.
- **Blind Synchronization & Multi-Family Decoding:** A unified downstream decoder performs symbol-aligned blind 24-bit header correlation, local peak refinement, residual CFO compensation, and soft-decision LLR extraction feeding all **15 demodulators** (`OOK`, `4-ASK`, `4-PPM`, `FM0`, `Manchester`, `Miller-2/4`, `DBPSK`, `2/4/8-FSK`, `GFSK`, `5/8/4-ary CSS`) and **9 coding schemes** (`CRC-8/16`, `Rep(3,1)`, `Hamming(7,4)`, `Hamming(15,11) SECDED`, `BCH(31,16)`, `Ext. Golay(24,12)`, `RS(15,11)`, `Conv(R=1/2, K=7) + Viterbi`).
- **Statistical Rigor:** Automated evaluation computes Wilson 95% confidence intervals for PRR, Welch two-sample *t*-tests for A/B antenna comparisons, 99% occupied bandwidth (B<sub>99%</sub>), and hardware-measured energy per delivered goodput bit (`nJ/bit`).

---

## Operating Principle & Hardware Engineering Progression

### Fundamental Physics: Harrington Loaded-Scatterer Theory (Phase 0 Foundation)
The tag modulates incident RF illumination without an active RF oscillator or power amplifier. By **Harrington's theory of loaded scatterers**, switching an antenna's load impedance $Z_L = R_L + jX_L$ modulates its reradiated radar cross section:

$$\sigma(Z_L) = \left| \sqrt{\sigma_{\text{str}}} - \frac{\lambda}{\sqrt{4\pi}} \frac{R_a}{Z_a + Z_L} \cdot \tilde{g} \right|^2, \qquad \Delta\sigma = \frac{\lambda^2}{4\pi} G_a^2 |\Gamma_1 - \Gamma_2|^2$$

where $\sigma_{\text{str}}$ is structural RCS, $Z_a = R_a + jX_a \approx 50\,\Omega$ is antenna impedance, and $\Gamma_L = (Z_L - Z_0^*)/(Z_L + Z_0)$. Early Phase 0 prototypes validated 3 discrete physical load states on header `J1`:

| State | Physical Termination | Impedance ($Z_L$) | Reflection ($\Gamma$) | RF Action | Constellation Behavior |
| :---: | :---: | :---: | :---: | :--- | :--- |
| **State 1** | `50 Ω` SMD 0805 Resistor | `50 Ω` | $\Gamma \approx 0$ | **Absorb** (minimum backscatter) | Baseline origin |
| **State 2** | Direct GND Short Jumper | `0 Ω` | $\Gamma \approx -1 \angle 180^\circ$ | **Reflect** ($180^\circ$ phase inversion) | Inverted phase quadrant |
| **State 3** | Open Circuit | $\infty\,\Omega$ | $\Gamma \approx +1 \angle 0^\circ$ | **Reflect** (in-phase, $0^\circ$) | Opposite phase quadrant |

---

### Phase 0: Single-Sided Zero-Via CNC-Milled FR-4 Antenna Prototypes
Engineered specifically for **single-sided CNC isolation milling** (LPKF ProtoMat / 3018 CNC) with zero plated through-holes:
- **Substrate:** Standard `1.6 mm` FR-4 ($\varepsilon_r = 4.4$, $\tan\delta = 0.02$), `35 μm` (1 oz) top copper (`F.Cu`), zero vias.
- **Milling Constraints & Feedline:** `0.40 mm` isolation bit, $\ge 0.50\text{ mm}$ clearance/trace width; single-sided CPWG feed ($W = 1.85\text{ mm}$, $G = 0.50\text{ mm}$, $Z_0 = 49.0\,\Omega$).

| Parameter | Board 1: 2.44 GHz IFA Tag | Board 2: Sub-1GHz Meander Tag | Board 3: Cavity Bowtie Tag |
| :--- | :---: | :---: | :---: |
| **CAD Layout** | ![Board 1 IFA](showcase/assets/phase0_board1_ifa_cad.png) | ![Board 2 Meander](showcase/assets/phase0_board2_meander_cad.png) | ![Board 3 Bowtie](showcase/assets/phase0_board3_bowtie_cad.png) |
| **Operating Band** | `2.440 GHz` (ISM / Wi-Fi) | `868 / 915 MHz` (IoT / RFID) | `2.437 GHz` (Wi-Fi Ch 6) |
| **Antenna Geometry** | Planar Inverted-F (TI SWRA117D derived) | Single-Sided Meander ($L_{\text{eff}} = 73.5\text{ mm}$) | Radial Cavity Bowtie ($80^\circ$ sector) |
| **Board Footprint** | `45.0 × 35.0 mm` | `45.0 × 38.0 mm` | `60.0 × 55.0 mm` |
| **Simulated Gain ($G_a$)** | `+2.1 dBi` | `+0.8 dBi` | `+4.2 dBi` |
| **Return Loss ($S_{11}$)** | `−24.4 dB` | `−19.2 dB` | `−18.6 dB` (Wideband) |
| **Diff. RCS ($\Delta\sigma$)** | `−26.5 dBsm` (`0.0022 m²`) | `−21.8 dBsm` (`0.0066 m²`) | `−22.5 dBsm` (`0.0056 m²`) |

| Fabricated Single-Sided FR-4 Prototypes | Simulated $S_{11}$ Return Loss & Smith Chart | GNU Radio Vector Phase Constellation |
| :---: | :---: | :---: |
| ![Phase 0 Fabricated Antennas](showcase/assets/phase0_fabricated_antennas.png) | ![Phase 0 S11 & Smith Chart](showcase/assets/phase0_s11_smith_simulation.png) | ![GNU Radio Vector Sink](showcase/assets/phase0_gnuradio_vector_sink.png) |

---

### Phase 1: 4-Layer `ADG902` Bowtie Backscatter BoosterPack
Engineered an automated KiCad 9/10 4-layer RF BoosterPack (`60.0 × 66.0 mm`, JLCPCB `JLC04161H-7628` stackup, ENIG finish) plugging directly onto the `LAUNCHXL-CC26X2R1` 40-pin headers:

- **Controlled-Impedance RF Feed:** `50 Ω` Coplanar Waveguide with Ground (`W = 0.31 mm`, `S = 0.25 mm`, `H = 0.210 mm` 7628 prepreg, solder-mask windowed) yielding **`Z0 = 49.97 Ω`** and a via-stitching fence with substrate cavity cutoff `f_TE10 = 47.86 GHz`.
- **Wideband Planar Bowtie Dipole:** `48.0 mm` dipole length, `33.5°` flare angle, **`22.3%`** (`~544 MHz`) `−10 dB` bandwidth centered at `2.44 GHz`.
- **RF Front-End Integration:** `ADG902BRMZ` SPST switch (`|ΔΓ| = 1.013` OOK, `1.428` BPSK), `ME6211` low-noise LDO, `74LVC1G34` level translator, `74LVC1G08` high-speed gate, and edge-mount SMA (`J_SMA1`).
- **Automated Design Verification:** Passed **6/6** automated RF/impedance/antenna/DRC test suites with **0 ERC**, **0 DRC**, and **0 unconnected items**.

| Isometric 3D Raytraced Render | Top RF Layout & Planar Bowtie | RF Front-End Close-Up (`ADG902` + CPWG) |
| :---: | :---: | :---: |
| ![BoosterPack Isometric](showcase/assets/boosterpack_3d_isometric.png) | ![BoosterPack Top](showcase/assets/boosterpack_3d_top.png) | ![BoosterPack Close-Up](showcase/assets/boosterpack_rf_closeup.png) |

---

### Phase 2: CW PoC → Zero-FPGA Ambient BLE Backscatter Testbed
- **Stage 1 (1.0 kbps CW PoC on `CC2652R1`):** Verified bare-metal NoRTOS `200 kHz` PWM subcarrier + `1.0 kbps` OOK framing (`88 bits`, `CRC-8-CCITT`) on `LAUNCHXL-CC26X2R1` + `EVAL-ADG902EBZ` (`+45.58 dB` sideband SNR, `15/15` CRC-OK OTA packets, `13.614 mW` measured via XDS110 `EnergyTrace`).
- **Stage 2 (Ambient BLE Illumination):** Built standalone 7.6 KB bare-metal Cortex-M3 firmware for `LAUNCHXL-CC2650` auto-booting continuous `1 Mbps` BLE GFSK on Ch 37/38/39 (`−21` to `+5 dBm`) and upgraded the `CC2652R1` tag to a **two-gear `48 MHz` hardware timer engine** synthesizing all 15 modulations from `1 kbps` to `500 kbps` without an FPGA or external envelope detector.

---

## Empirical Modulation, Coding & Power Benchmark

An automated HIL campaign executed **2,496 live OTA RF trials** (`9` core modulations × `6` rates `5–250 kbps` × `4` codes × `6` illuminator TX powers `+5` to `−21 dBm` × `2` repeats, plus an extended `206`-trial `500 kbps` ceiling sweep across all **15** modulations) paired with **208 hardware `EnergyTrace` measurements** (`3.300 V` rail).

### Hardware-Native Modulation & Coding Space
- **5 Modulation Families (15 schemes):**
  1. *Amplitude & PPM:* `OOK`, `4-ASK`, `4-PPM`
  2. *Line Codes:* `FM0`, `Manchester`, `Miller-2`, `Miller-4`
  3. *Differential Phase:* `DBPSK` (hardware `180°` timer inversion)
  4. *FSK & GFSK:* `2-FSK`, `4-FSK`, `8-FSK`, `GFSK`
  5. *Stepped-CSS:* `5-CSS`, `8-CSS`, `4-ary CSS`
- **9 Coding Schemes (`C0`–`C8`):** `CRC-8`, `CRC-16`, `Rep(3,1)`, `Hamming(7,4)`, `Hamming(15,11) SECDED`, `BCH(31,16)`, `Ext. Golay(24,12)`, `RS(15,11)`, and `Conv(R=1/2, K=7) + Viterbi`.

### Key Empirical Findings
1. **Single-SPST Multi-Family Parity:** Without an FPGA, DAC, or multi-throw reactive network, `DBPSK`, `4-FSK`, and `8-FSK` sustain **`99.2–100.0%` PRR** across `5–250 kbps` (`133–135 kbps` goodput), with `DBPSK @ 500 kbps` reaching **`270.8 kbps`** (`99.8%` PRR). `4-FSK` matches `DBPSK` goodput at `250 kbps` in **less than half** the occupied bandwidth (`505.4 kHz` vs. `1074.2 kHz` `B_99%`).
2. **"Race-to-Sleep" Energy Collapse (`25–50×`):** Hardware `EnergyTrace` measurements (`7.06–14.96 mW`) demonstrate that pushing PHY bitrate from `5 kbps` to `250 kbps` slashes energy per delivered bit from `2,664–5,289 nJ/bit` down to **`104.2 nJ/bit`** (`4-FSK @ 250k`). Under `1 pkt/s` duty-cycled telemetry, higher-power `4-FSK @ 250k` (`14.10 mW`) lasts **`6.1 years`** on a `CR2032` coin cell vs. `< 1 year` for lower-power `OOK @ 10k` (`7.06 mW`).
3. **Negligible FEC Compute Cost (`< 0.2 mW`):** Running `Hamming(7,4)`, `RS(15,11)`, or `Conv(R=1/2, K=7)` on the tag adds `< 0.1–0.2 mW` instantaneous power; energy overhead is strictly governed by parity-bit airtime. `RS(15,11)` yields `+3.4 dB` mean sensitivity gain while retaining `75%` of uncoded goodput, and `Conv+Viterbi` rescues `DBPSK` at `−21 dBm` from `52.3%` to **`100.0%` PRR**.

| Modulation Family Champions & Goodput Trade-Off | Measured Hardware Power & Energy-per-Bit Scaling |
| :---: | :---: |
| ![Modulation Family Champions](showcase/assets/benchmark_family_tradeoff.png) | ![Power and Energy Scaling](showcase/assets/benchmark_energy_scaling.png) |

---

## Sanitized Public Architecture & Interfaces

To illustrate software engineering structure, static typing, and embedded HAL design without disclosing unpublished research code, sanitized interface definitions are included in [`showcase/interfaces/`](showcase/interfaces/):

```text
passive-rf-backscatter-tag/
├── README.md                                    # Project portfolio, DSP & empirical showcase
├── LICENSE                                      # All Rights Reserved (Pre-Publication)
├── .gitignore                                   # Strict exclusion of unpublished code & data
└── showcase/
    ├── assets/                                  # Benchtop photo, dashboard captures, 3D PCB renders & plots
    └── interfaces/
        ├── tag_phy_interface.py                 # Typed PHY, coding & EnergyTrace contracts
        ├── sdr_receiver_interface.py            # Passive SDR cancellation & demodulator protocols
        └── firmware_hal_interface.h             # C99 bare-metal CC2652R1 HAL header
```

---

## Technical Skills & Stack Demonstrated

- **RF & Microwave Engineering:** Planar antenna design (IFA, meander, cavity-backed & wideband bowtie), 4-layer controlled-impedance CPWG (`49.97 Ω`), via-stitching fences, Smith-chart load modulation (`Γ`), KiCad 9/10 automation, ERC/DRC verification.
- **Embedded Systems (Bare-Metal C):** TI `CC2652R1` (Cortex-M4F) & `CC2650` (Cortex-M3) NoRTOS firmware, `48 MHz` hardware PWM/timer synthesis, deterministic ISR/polling architectures, hardened Win32/UART telemetry, TI `EnergyTrace` (`stune.exe`) hardware power profiling.
- **SDR & Digital Signal Processing:** `NI USRP-2900` (`UHD 4.8`), GNU Radio 3.10 C++/VOLK, passive cross-band self-interference cancellation, blind frame synchronization, residual CFO estimation, 15 demodulators, 9 FEC codecs (`Hamming`, `BCH`, `Golay`, `Reed-Solomon`, `Viterbi`).
- **Systems Verification & Tooling:** Automated HIL test suites (`pytest`), Wilson 95% CIs, Welch *t*-tests, PyQt5/PyQtGraph real-time mission-control dashboards, Web Serial zero-install tooling.

---

## Contact & Collaboration

Interested in discussing this work for **RF Systems, Embedded Firmware, SDR/DSP, or Wireless Research** roles, or for academic collaboration once the manuscript is submitted? Feel free to reach out via [GitHub (`@hjafari890`)](https://github.com/hjafari890).
